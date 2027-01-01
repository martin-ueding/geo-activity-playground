# Cluster history

Beyond the current state of your [explorer tiles](/explorer-tiles), the Explorer page can replay how your cluster grew over time. This how-to guide covers the interactive history overlay and the time-lapse video export.

## Cluster history overlay

Click **Load Cluster History** on the explorer zoom-level page to fetch the history. A time-cutoff slider then lets you scrub backwards and forwards to replay cluster growth activity by activity. Each activity also shows its own cluster delta: which tiles became cluster tiles for the first time because of it.

The history is loaded on demand (not on page load) to keep the initial map fast for large histories.

## Bookmarked cluster size history

The **Bookmarked cluster history** section below the Tile history graphs shows a separate interactive curve for each cluster bookmark at the current zoom level. This also works for a smaller regional cluster even when the global maximum is somewhere else.

Each curve follows the largest historical connected component within the bookmark's current cluster. If earlier disconnected parts join, the curve jumps to the combined size; it does not count unrelated clusters elsewhere. Hover to inspect the date and size, and scroll to zoom in on a year. January 1 values are included explicitly. The curves are based on the configured explorer activities, not a temporary activity filter.

## Explorer video export

You can export a time-lapse MP4 of your explorer tile history directly from the Explorer page. Open a zoom-level view and use the **Generate explorer MP4** form to configure width, height, FPS, interpolation, and fade, then start rendering. Once done the file is available for download.

The same export is also available via the CLI:

```bash
geo-activity-playground --basedir YOUR_BASEDIR explorer-video --zoom 14 --video-width 1920 --video-height 1080 --fps 30
```

## Map comparison

Load Cluster History, then use the dated slider or pick a start-of-day date (January 1 shows the state before any visits on that day). Select **Cluster growth to latest visit** and choose a current cluster, including bookmarked regional clusters. Blue shows its largest connected predecessor at the cutoff, orange tiles that became cluster tiles since the cutoff, and yellow pre-existing cluster tiles that were connected to it later. The compact legend reports the current total and net growth; expand **Details** for the three counts. Enable **Show explored tiles** to display all currently visited tiles in gray beneath the selected cluster's growth colors, independently of the cutoff. The historical overlays do not affect your saved basemap/layer preferences; close history to return to the ordinary view. Dates follow the source timestamps; event zero is before the first visit and undated events are shown as unknown.

## Ranked cluster comparison

Choose one region using the radio buttons in **Bookmarked cluster history**. **Cluster size history** compares the global largest cluster with every bookmarked region on shared axes. All curves start enabled; checkboxes toggle them independently. A bookmarked curve follows the largest historical predecessor of its current geographic cluster, whereas the primary curve follows whichever component was largest at each date. The same region can therefore overlap the primary curve.
