import L from "leaflet";
import { add_layers_to_map } from "./map-layers.js";

/**
 * Initialize the explorer map.
 *
 * @param {Object} config - Configuration object
 * @param {string} config.elementId - ID of the map container element
 * @param {number} config.centerLatitude - Initial center latitude
 * @param {number} config.centerLongitude - Initial center longitude
 * @param {number} config.zoom - Explorer tile zoom level of this page
 * @param {number[]} [config.zoomLevels] - All enabled explorer zoom levels to offer in the layer control
 * @param {string} config.attribution - Map tile attribution
 * @param {Object} [config.bbox] - Initial bounding box as GeoJSON (optional)
 * @param {Object} [config.squarePlanner] - Square planner config (optional)
 * @param {string} [config.searchQuery] - Active search as a query string (optional)
 */
export function initExplorerMap(config) {
    const {
        elementId = 'explorer-map',
        centerLatitude,
        centerLongitude,
        zoom,
        zoomLevels = [zoom],
        attribution,
        bbox = null,
        squarePlanner = null,
        searchQuery = null
    } = config;

    const map = L.map(elementId, {
        fullscreenControl: true,
        center: [centerLatitude, centerLongitude],
        zoom: 12
    });

    add_layers_to_map(map, {
        zoom,
        zoomLevels,
        attribution,
        squarePlanner,
        searchQuery
    });

    const infoUrl = ({ lat, lng }) =>
        `/explorer/${zoom}/info/${lat}/${lng}` + (searchQuery ? `?${searchQuery}` : '');

    // The cluster history describes the unfiltered activities only.
    if (!searchQuery) {
        initClusterHistoryLayer(map, zoom);
    }
    setupInaccessibleLinks(map, infoUrl);

    // Fit to bounding box if provided
    if (bbox) {
        map.fitBounds(L.geoJSON(bbox).getBounds(), { padding: [30, 30] });
    }

    // Click handler to show tile info popup
    map.on('click', e => {
        if (e.originalEvent?.target?.closest('a[data-inaccessible-action]')) {
            return;
        }
        fetch(infoUrl(e.latlng))
            .then(response => response.text())
            .then(text => {
                L.popup()
                    .setLatLng(e.latlng)
                    .setContent(text)
                    .openOn(map);
            });
    });

    // Set up event listeners for elements with data attributes
    setupCenterOnButtons(map);
    setupDownloadLinks(map, zoom);

    return map;
}

function initClusterHistoryLayer(map, zoom) {
    const byId = id => document.getElementById(id);
    const loadButton = byId('load-cluster-history');
    const controls = byId('cluster-history-controls');
    if (!loadButton || !controls) return;

    const slider = byId('cluster-history-slider');
    const label = byId('cluster-history-value');
    const maxLabel = byId('cluster-history-max');
    const dateLabel = byId('cluster-history-date-label');
    const date = byId('cluster-history-date');
    const mode = byId('cluster-history-mode');
    const bookmark = byId('cluster-history-bookmark');
    const bookmarkGroup = byId('cluster-history-bookmark-group');
    const legend = byId('cluster-history-legend');
    const exploredToggle = byId('cluster-history-explored');
    const exploredGroup = byId('cluster-history-explored-group');
    const status = byId('cluster-history-status');
    const close = byId('close-cluster-history');
    let dates = [];
    let request = null;
    let timer = null;
    let active = false;
    let loading = false;
    let max = 0;
    let preferredBookmark = '';

    const colors = {old: '#71baff', new: '#ffa64b', merged: '#e4da6a'};
    const renderer = L.canvas({padding: 0.5});
    const clusterLayer = L.geoJSON(null, {
        interactive: false,
        renderer,
        style: feature => {
            const color = colors[feature?.properties?.delta] || '#0057e7';
            return {color, weight: 1.1, fillColor: color,
                fillOpacity: feature?.properties?.delta === 'old' ? 0.34 : 0.6};
        }
    });

    const contextPane = map.createPane('cluster-history-context');
    contextPane.style.zIndex = '390';
    contextPane.style.pointerEvents = 'none';
    const exploredBackground = L.tileLayer(
        '/explorer/' + zoom + '/tile/{z}/{x}/{y}.png?color_strategy=history_context',
        {pane: 'cluster-history-context', maxZoom: 19}
    );
    function syncExploredBackground() {
        const comparing = active && mode.value === 'growth';
        exploredGroup.classList.toggle('d-none', !comparing);
        if (comparing && exploredToggle.checked) {
            if (!map.hasLayer(exploredBackground)) exploredBackground.addTo(map);
        } else if (map.hasLayer(exploredBackground)) {
            exploredBackground.remove();
        }
    }
    exploredToggle.addEventListener('change', syncExploredBackground);

    // Suppress live explorer/heatmap overlays while showing a historic
    // snapshot. Do not remove layers (that would change persisted preferences).
    const muted = new Map();
    function mute(layer) {
        if (!active || layer === exploredBackground || typeof layer._url !== 'string' || !layer.setOpacity
            || !/^\/(explorer|heatmap)\//.test(layer._url)) return;
        if (!muted.has(layer)) muted.set(layer, layer.options.opacity ?? 1);
        layer.setOpacity(0);
    }
    function restore() {
        for (const [layer, opacity] of muted) layer.setOpacity(opacity);
        muted.clear();
    }
    map.on('layeradd', e => mute(e.layer));

    function dateAt(index) {
        if (index === 0) return controls.dataset.beforeFirst;
        // A date range covers actual stored event timestamps only.
        let lo = 0, hi = dates.length;
        while (lo < hi) {
            const mid = (lo + hi) >> 1;
            if (dates[mid].last_event_index < index) lo = mid + 1;
            else hi = mid;
        }
        const row = dates[lo];
        return row && row.first_event_index <= index && row.date
            ? row.date : controls.dataset.unknownDate;
    }
    function showDate() {
        const index = Number(slider.value);
        label.textContent = index.toLocaleString();
        dateLabel.textContent = dateAt(index);
    }
    function setCounts(counts) {
        const old = counts?.old ?? 0;
        const added = counts?.new ?? 0;
        const merged = counts?.merged ?? 0;
        const total = old + added + merged;
        for (const [key, count] of Object.entries({old, new: added, merged, total})) {
            byId('cluster-history-' + key).textContent = count.toLocaleString();
        }
        byId('cluster-history-growth').textContent = '+' + (added + merged).toLocaleString()
            + (old ? ' / +' + Math.round(100 * (added + merged) / old).toLocaleString() + '%' : '');
    }
    function clearCounts() {
        for (const key of ['old', 'new', 'merged', 'total', 'growth']) {
            byId('cluster-history-' + key).textContent = '–';
        }
    }
    function scheduleLoad(immediate = false) {
        if (!active) return;
        clearTimeout(timer);
        request?.abort();
        // Never show geometry or counts belonging to the previous cutoff
        // while the new timestamp is already visible.
        clusterLayer.clearLayers();
        clearCounts();
        const comparing = mode.value === 'growth';
        legend.classList.toggle('d-none', !comparing);
        bookmarkGroup.classList.toggle('d-none', !comparing);
        syncExploredBackground();
        status.textContent = controls.dataset.loading;
        timer = setTimeout(loadData, immediate ? 0 : 150);
    }
    async function loadData() {
        if (!active) return;
        const controller = new AbortController();
        request = controller;
        const comparing = mode.value === 'growth';
        const params = new URLSearchParams({event_index: slider.value});
        if (comparing && bookmark.value) params.set('bookmark_id', bookmark.value);
        try {
            const response = await fetch('/explorer/' + zoom + '/cluster-history/'
                + (comparing ? 'growth' : 'snapshot') + '.geojson?' + params,
                {signal: controller.signal, cache: 'no-store'});
            if (!response.ok) throw new Error('HTTP ' + response.status);
            const data = await response.json();
            if (controller.signal.aborted || !active) return;
            clusterLayer.addData(data);
            if (comparing) setCounts(data.counts);
            status.textContent = '';
        } catch (error) {
            if (controller.signal.aborted) return;
            console.error('Failed to update cluster history:', error);
            status.textContent = controls.dataset.error;
        }
    }
    function centerBookmark() {
        const button = [...document.querySelectorAll('[data-cluster-bookmark]')]
            .find(b => b.dataset.clusterBookmark === bookmark.value);
        if (button) map.fitBounds(L.geoJSON(JSON.parse(button.dataset.centerBbox)).getBounds(),
            {padding: [30, 30]});
    }

    slider.disabled = true;
    loadButton.addEventListener('click', async () => {
        if (loading || active) return;
        loading = true;
        loadButton.disabled = true;
        status.textContent = controls.dataset.loading;
        try {
            const response = await fetch('/explorer/' + zoom + '/cluster-history/metadata.json',
                {cache: 'no-store'});
            if (!response.ok) throw new Error('HTTP ' + response.status);
            const metadata = await response.json();
            dates = metadata.dates ?? [];
            max = metadata.latest_event_index ?? 0;
            slider.max = String(max);
            slider.value = String(max);
            maxLabel.textContent = max.toLocaleString();
            date.value = '';
            bookmark.value = preferredBookmark;
            slider.disabled = false;
            controls.classList.remove('d-none');
            loadButton.classList.add('d-none');
            active = true;
            map.eachLayer(mute);
            clusterLayer.addTo(map);
            showDate();
            scheduleLoad(true);
        } catch (error) {
            console.error('Failed to load cluster history:', error);
            status.textContent = controls.dataset.error;
        } finally {
            loading = false;
            loadButton.disabled = false;
        }
    });
    slider.addEventListener('input', () => {
        date.value = '';
        showDate();
        scheduleLoad();
    });
    date.addEventListener('change', () => {
        if (!date.value) return;
        // Start-of-day cutoff, so selecting Jan 1 means before Jan 1
        // activities. Unknown-date events at the origin are retained.
        let cutoff = 0;
        for (const row of dates) {
            if (!row.date || row.date < date.value) cutoff = row.last_event_index;
            else break;
        }
        slider.value = String(cutoff);
        showDate();
        scheduleLoad(true);
    });
    mode.addEventListener('change', () => {
        if (mode.value === 'growth') centerBookmark();
        scheduleLoad(true);
    });
    bookmark.addEventListener('change', () => {
        preferredBookmark = bookmark.value;
        if (mode.value === 'growth') {
            centerBookmark();
            scheduleLoad(true);
        }
    });
    for (const button of document.querySelectorAll('[data-cluster-bookmark]')) {
        button.addEventListener('click', () => {
            preferredBookmark = button.dataset.clusterBookmark;
            bookmark.value = preferredBookmark;
            if (active && mode.value === 'growth') scheduleLoad(true);
        });
    }
    close.addEventListener('click', () => {
        active = false;
        clearTimeout(timer);
        request?.abort();
        clusterLayer.clearLayers();
        clusterLayer.remove();
        syncExploredBackground();
        restore();
        controls.classList.add('d-none');
        loadButton.classList.remove('d-none');
        status.textContent = '';
    });
}

/**
 * Set up click handlers for buttons with data-bbox attribute.
 * These buttons center the map on a specific bounding box.
 */
function setupCenterOnButtons(map) {
    const buttons = document.querySelectorAll('[data-center-bbox]');
    let ignoreNextMove = false;

    buttons.forEach(button => {
        button.addEventListener('click', () => {
            // Remove active class from all buttons
            buttons.forEach(b => b.classList.remove('active'));
            // Add active class to clicked button
            button.classList.add('active');
            // Ignore the map move triggered by fitBounds
            ignoreNextMove = true;

            const bbox = JSON.parse(button.dataset.centerBbox);
            map.fitBounds(L.geoJSON(bbox).getBounds(), { padding: [30, 30] });
        });
    });

    // Remove active state when user manually pans or zooms
    map.on('movestart', () => {
        if (ignoreNextMove) {
            ignoreNextMove = false;
            return;
        }
        buttons.forEach(b => b.classList.remove('active'));
    });
}

/**
 * Set up click handlers for links with data-download-suffix attribute.
 * These links download tiles in the visible area.
 */
function setupDownloadLinks(map, zoom) {
    document.querySelectorAll('[data-download-suffix]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const suffix = link.dataset.downloadSuffix;
            const bounds = map.getBounds();
            window.location.href = `/explorer/${zoom}/${bounds.getNorth()}/${bounds.getEast()}/${bounds.getSouth()}/${bounds.getWest()}/${suffix}`;
        });
    });
}

/**
 * Handle clicks on the mark/unmark inaccessible links inside the tile popup.
 *
 * The request is sent in the background, the popup is refreshed, and the
 * explorer layers are reloaded so the new stripes and the recomputed cluster
 * and square appear.
 */
function setupInaccessibleLinks(map, infoUrl) {
    map.getContainer().addEventListener('click', async (e) => {
        const link = e.target.closest('a[data-inaccessible-action]');
        if (!link) {
            return;
        }
        e.preventDefault();

        try {
            await fetch(link.href, { method: 'POST' });

            const popup = map._popup;
            if (popup) {
                const text = await fetch(infoUrl(popup.getLatLng()))
                    .then(response => response.text());
                popup.setContent(text);
            }

            // Marking a tile also changes the cluster and square state on the
            // server, so every explorer layer can render differently now. A
            // plain redraw() re-requests the same URLs, which the browser may
            // serve from its memory cache; a fresh version parameter forces it
            // to actually fetch the changed tiles. The color strategy and the
            // search filter live in the query string and have to survive that.
            const version = Date.now();
            map.eachLayer(layer => {
                if (!layer._url?.includes('/explorer/')) {
                    return;
                }
                const [base, query] = layer._url.split('?');
                const params = new URLSearchParams(query);
                params.set('v', version);
                layer.setUrl(`${base}?${params}`);
            });
        } catch (error) {
            console.error('Failed to toggle inaccessible mark:', error);
        }
    });
}
