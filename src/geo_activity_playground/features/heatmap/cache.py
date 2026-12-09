import datetime
import io
import json
import logging
import pathlib
import shutil
import threading
import zlib

import numpy as np
import sqlalchemy
from tqdm import tqdm

from ...core.datamodel import DB
from .model import HeatmapTileCache

logger = logging.getLogger(__name__)

_write_lock = threading.Lock()

_NPY_MAGIC = b"\x93NUMPY"


def counts_to_blob(counts: np.ndarray) -> bytes:
    payload = io.BytesIO()
    np.save(payload, counts, allow_pickle=False)
    return zlib.compress(payload.getvalue())


def blob_to_counts(payload: bytes) -> np.ndarray:
    if not payload.startswith(_NPY_MAGIC):
        payload = zlib.decompress(payload)
    return np.load(io.BytesIO(payload), allow_pickle=False)


def get_tile_cache(
    zoom: int,
    tile_x: int,
    tile_y: int,
    collection_id: int | None,
    dimension: str | None = None,
) -> HeatmapTileCache | None:
    query = sqlalchemy.select(HeatmapTileCache).where(
        HeatmapTileCache.zoom == zoom,
        HeatmapTileCache.tile_x == tile_x,
        HeatmapTileCache.tile_y == tile_y,
        HeatmapTileCache.collection_id.is_not_distinct_from(collection_id),
        HeatmapTileCache.dimension.is_not_distinct_from(dimension),
    )
    return DB.session.scalars(query).first()


def write_tile_cache(
    zoom: int,
    tile_x: int,
    tile_y: int,
    collection_id: int | None,
    counts: np.ndarray,
    included_activity_ids: set[int],
    min_activities: int,
    dimension: str | None = None,
    weights: dict[int, dict[str, float]] | None = None,
) -> None:
    with _write_lock:
        num_activities = len(included_activity_ids)
        cache_entry = get_tile_cache(zoom, tile_x, tile_y, collection_id, dimension)
        if num_activities < min_activities:
            if cache_entry is not None:
                DB.session.delete(cache_entry)
                DB.session.commit()
            return

        if cache_entry is None:
            cache_entry = HeatmapTileCache()
            cache_entry.zoom = zoom
            cache_entry.tile_x = tile_x
            cache_entry.tile_y = tile_y
            cache_entry.collection_id = collection_id
            cache_entry.dimension = dimension
            cache_entry.counts = b""
            cache_entry.included_activity_ids = []
            cache_entry.num_activities = 0
            DB.session.add(cache_entry)
        cache_entry.counts = counts_to_blob(counts)
        cache_entry.included_activity_ids = sorted(included_activity_ids)
        cache_entry.num_activities = num_activities
        cache_entry.weights = (
            None
            if weights is None
            else {str(id): weights[id] for id in sorted(included_activity_ids)}
        )
        cache_entry.last_used = datetime.datetime.now()
        DB.session.commit()


def touch_tile_cache(cache_entry: HeatmapTileCache) -> None:
    cache_entry.last_used = datetime.datetime.now()
    DB.session.commit()


def delete_heatmap_cache_for_collection(collection_id: int) -> int:
    result = DB.session.execute(
        sqlalchemy.delete(HeatmapTileCache).where(
            HeatmapTileCache.collection_id == collection_id
        )
    )
    DB.session.commit()
    return int(getattr(result, "rowcount", 0) or 0)


def delete_all_heatmap_cache() -> int:
    result = DB.session.execute(sqlalchemy.delete(HeatmapTileCache))
    DB.session.commit()
    return int(getattr(result, "rowcount", 0) or 0)


def delete_stale_heatmap_cache(older_than: datetime.datetime) -> int:
    result = DB.session.execute(
        sqlalchemy.delete(HeatmapTileCache).where(
            sqlalchemy.or_(
                HeatmapTileCache.last_used.is_(None),
                HeatmapTileCache.last_used < older_than,
            )
        )
    )
    DB.session.commit()
    return int(getattr(result, "rowcount", 0) or 0)


def import_legacy_heatmap_cache_from_filesystem() -> int:
    heatmap_cache_dir = pathlib.Path("Cache/Heatmap")
    if not heatmap_cache_dir.exists():
        return 0

    npy_paths = sorted(heatmap_cache_dir.glob("*/*/*.npy"))
    if not npy_paths:
        return 0

    imported = 0
    corrupted = 0
    staged_entries: list[HeatmapTileCache] = []
    for npy_path in tqdm(npy_paths, desc="Import heatmap cache", delay=1, leave=False):
        zoom = int(npy_path.parent.parent.name)
        tile_x = int(npy_path.parent.name)
        tile_y = int(npy_path.stem)

        existing = get_tile_cache(
            zoom=zoom, tile_x=tile_x, tile_y=tile_y, collection_id=None
        )
        if existing is not None:
            npy_path.unlink(missing_ok=True)
            npy_path.with_suffix(".json").unlink(missing_ok=True)
            continue

        try:
            counts = np.load(npy_path, allow_pickle=False)
            parsed_activities = _load_legacy_included_activity_ids(
                npy_path.with_suffix(".json")
            )
        except Exception:
            logger.warning(
                "Legacy heatmap cache file %s is corrupted; deleting it. "
                "It will be regenerated on demand.",
                npy_path,
            )
            npy_path.unlink(missing_ok=True)
            npy_path.with_suffix(".json").unlink(missing_ok=True)
            corrupted += 1
            continue

        staged_entries.append(
            _build_heatmap_cache_entry(
                zoom=zoom,
                tile_x=tile_x,
                tile_y=tile_y,
                counts=counts_to_blob(counts.astype(np.int32, copy=False)),
                included_activity_ids=parsed_activities,
            )
        )

    try:
        if staged_entries:
            DB.session.add_all(staged_entries)
        DB.session.commit()
        imported = len(staged_entries)
    except Exception:
        DB.session.rollback()
        logger.exception(
            "Failed importing legacy heatmap cache from filesystem; keeping remaining files in place."
        )
        return 0

    for npy_path in npy_paths:
        npy_path.unlink(missing_ok=True)
        npy_path.with_suffix(".json").unlink(missing_ok=True)
    shutil.rmtree(heatmap_cache_dir, ignore_errors=True)
    logger.info(
        "Imported %d legacy heatmap tiles into DB (%d corrupted files discarded) and removed %s.",
        imported,
        corrupted,
        heatmap_cache_dir,
    )
    return imported


def delete_small_heatmap_cache_entries(min_activities: int) -> int:
    has_candidates = DB.session.scalar(
        sqlalchemy.select(
            sqlalchemy.exists().where(HeatmapTileCache.num_activities < min_activities)
        )
    )
    if not has_candidates:
        return 0

    result = DB.session.execute(
        sqlalchemy.delete(HeatmapTileCache).where(
            HeatmapTileCache.num_activities < min_activities
        )
    )
    DB.session.commit()
    dropped = int(getattr(result, "rowcount", 0) or 0)
    if dropped:
        logger.info(
            "Dropped %d heatmap cache entries with less than %d activities.",
            dropped,
            min_activities,
        )
    return dropped


def compress_uncompressed_heatmap_cache_blobs(batch_size: int = 100) -> int:
    """Rewrite tiles that still hold a raw `npy` payload with a compressed one."""
    uncompressed = sqlalchemy.select(HeatmapTileCache).where(
        sqlalchemy.func.substr(HeatmapTileCache.counts, 1, len(_NPY_MAGIC))
        == _NPY_MAGIC
    )
    compressed = 0
    while batch := DB.session.scalars(uncompressed.limit(batch_size)).all():
        for cache_entry in batch:
            cache_entry.counts = zlib.compress(cache_entry.counts)
        DB.session.commit()
        compressed += len(batch)

    if compressed:
        logger.info("Compressed %d heatmap cache tiles.", compressed)
    return compressed


def _load_legacy_included_activity_ids(path: pathlib.Path) -> list[int]:
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    return sorted(int(v) for v in payload)


def _build_heatmap_cache_entry(
    *,
    zoom: int,
    tile_x: int,
    tile_y: int,
    counts: bytes,
    included_activity_ids: list[int],
) -> HeatmapTileCache:
    entry = HeatmapTileCache()
    entry.zoom = zoom
    entry.tile_x = tile_x
    entry.tile_y = tile_y
    entry.collection_id = None
    entry.counts = counts
    entry.included_activity_ids = included_activity_ids
    entry.num_activities = len(included_activity_ids)
    entry.last_used = None
    return entry
