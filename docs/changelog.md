# Changelog

This is a log of all changes made to the project. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!--
Types of changes

    *Added* for new features.
    *Changed* for changes in existing functionality.
    *Deprecated* for soon-to-be removed features.
    *Removed* for now removed features.
    *Fixed* for any bug fixes.
    *Security* in case of vulnerabilities.
-->

<!-- next version below this line -->

## Version 1.59.0 — 2027-01-01

Added:

- Search existing activities for duplicates from the duplicate matching settings. Dismissed pairs are not flagged again. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Plot the size history of bookmarked clusters and compare it with the largest cluster. Toggle each curve individually. ([GH-546](https://github.com/martin-ueding/geo-activity-playground/issues/546))
- Label the cluster history slider with dates and pick a start date. Show how a cluster grew since then. ([GH-546](https://github.com/martin-ueding/geo-activity-playground/issues/546))

Changed:

- Always detect duplicate activities across sources. Remove the setting to turn it off. Automatic merging stays opt-in. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Follow the dark color mode in all charts. ([GH-546](https://github.com/martin-ueding/geo-activity-playground/issues/546))

Fixed:

- Find duplicates of activities imported before version 1.42.0. Their files are re-read once on the next scan. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))

## Version 1.58.0 — 2026-12-09

Added:

- Download activities from Garmin Connect with a personal API key. Limit the sync with `--garmin-begin` and `--garmin-end`. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Publish the Docker image for `linux/arm64` in addition to `linux/amd64`, so that it runs on a Raspberry Pi. ([GH-541](https://github.com/martin-ueding/geo-activity-playground/issues/541))
- Show the recording device or app on the activity page. Read it from FIT, GPX and TCX files and the Strava API. Existing activities are re-read on the next scan. ([GH-531](https://github.com/martin-ueding/geo-activity-playground/issues/531))
- Filter activities by recording device in the activity filter. ([GH-531](https://github.com/martin-ueding/geo-activity-playground/issues/531))
- Color the heatmap and the search map by device, kind, equipment, season, speed and more. Click on a legend entry to filter for it. ([GH-531](https://github.com/martin-ueding/geo-activity-playground/issues/531))
- Save filters as smart collections. Their activities always follow the filter. Choose one to select which activities count toward explorer tiles.
- Filter activities by explorer tile, distance to a point, segment and similar route. Right-click on a map to filter near that point.
- Sort and limit the filtered activities with `sort:` and `limit:`, e.g. `sort:-distance limit:10`.

Changed:

- Exclude activities from the Hammerhead, Garmin and Strava APIs that cannot be parsed or lack location data, instead of retrying on each start. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Show all years of the week nearest to the pointer in the cumulative per year plot. Highlight years via the legend, Ctrl-click for several. ([GH-537](https://github.com/martin-ueding/geo-activity-playground/issues/537))
- Filter activities with a single text query like `kind:Ride distance:>50`, edited as chips with suggestions. Open the same filter on other pages.
- Turn favorite searches and the kinds that count toward explorer tiles into smart collections. Back up the database, this cannot be reverted.

Fixed:

- Keep the Hammerhead sync from skipping activities after an interrupted run. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Keep activities with the same ID from different services from being taken for already imported. ([GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528))
- Build the Docker image from the Git repository again without passing a `VERSION` build argument. ([GH-541](https://github.com/martin-ueding/geo-activity-playground/issues/541))
- Round the tooltip values of the yearly summary plot, the plot builder and the maintenance cost vs. usage plot to one decimal place. ([GH-538](https://github.com/martin-ueding/geo-activity-playground/issues/538))
- Allow uppercase file suffixes when uploading activities through the web interface. ([GH-540](https://github.com/martin-ueding/geo-activity-playground/pull/540))
- Keep the search page working after deleting equipment or a tag that a stored search refers to. ([GH-543](https://github.com/martin-ueding/geo-activity-playground/issues/543))
- Apply the dark theme before the first paint, so that page navigation no longer flashes white. ([GH-539](https://github.com/martin-ueding/geo-activity-playground/issues/539))
- Read heart rate and cadence from GPX files with nonstandard extension namespaces, as written by FitoTrack. Existing activities are re-read on the next scan. ([GH-535](https://github.com/martin-ueding/geo-activity-playground/issues/535))
- Take `_` and `%` literally when filtering by name, and distinguish upper and lower case in case-sensitive searches.
- Move the share picture settings to the “Display” section. List the same sections on the settings overview as in the sidebar. ([GH-534](https://github.com/martin-ueding/geo-activity-playground/issues/534))

## Version 1.57.0 — 2026-10-11

Added:

- Show elevation gain, moving time and average speed on the share picture. More than four stats wrap into a second row. ([GH-525](https://github.com/martin-ueding/geo-activity-playground/issues/525))
- Sort the similar routes of an activity by date, newest first. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))
- Add places that activities start, end or stop at. Show the legs between them as a matrix and a map, and filter activities by place. ([GH-532](https://github.com/martin-ueding/geo-activity-playground/issues/532))

Changed:

- List only activities as similar routes whose tracks both lie on each other by default. Short trips no longer match every long route nearby. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))
- Treat the Strava export and the Strava API as separate sources, each with its own duplicate matching priority. ([GH-521](https://github.com/martin-ueding/geo-activity-playground/issues/521))

Fixed:

- Keep the names and kinds from the `activities.csv` of the Strava export when re-parsing. The next scan repairs affected activities. ([GH-521](https://github.com/martin-ueding/geo-activity-playground/issues/521))
- Take the step count of FIT files from the session summary instead of the last lap. Re-parse affected activities to correct their steps. ([GH-526](https://github.com/martin-ueding/geo-activity-playground/issues/526))
- Stop zooming share pictures and similar route previews in to street level when privacy zones leave only a short piece of the track. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))
- Center the track in the previews of similar routes. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))
- Hide the steps and the activity name on the share picture when they are switched off in the settings. ([GH-525](https://github.com/martin-ueding/geo-activity-playground/issues/525))
- Count stops as not moving, also in activities that contain GPS spikes. The next scan re-parses all activities from files. ([GH-529](https://github.com/martin-ueding/geo-activity-playground/issues/529))
- Keep values of 0 for speed, cadence, power and elevation from FIT files instead of dropping them. ([GH-529](https://github.com/martin-ueding/geo-activity-playground/issues/529))
- Include the last sample in the moving time of activities without an end trim. ([GH-529](https://github.com/martin-ueding/geo-activity-playground/issues/529))

## Version 1.56.0 — 2026-09-27

Added:

- Browse clusters of activities along the same route. Each cluster shows all tracks on a map and plots speed and moving time over the date. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))

Changed:

- Update only the affected explorer tiles when you change an activity's start time or delete an activity. The tile history is no longer rebuilt from scratch.
- Show the total distance of the full previous week, month and year on the home page instead of a percentage change. ([GH-520](https://github.com/martin-ueding/geo-activity-playground/issues/520))

Fixed:

- Remove the broken markers from the segment maps. Preview maps of activities no longer show progress markers. ([GH-524](https://github.com/martin-ueding/geo-activity-playground/issues/524))

## Version 1.55.0 — 2026-08-31

Added:

- Re-import a single activity from its source data with a button on the activity page. Names, kinds, equipment and tags that you set by hand are kept. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Re-parse all activities from their source data in the maintenance settings. This replaces the re-import of time series and also refreshes the metadata. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Choose when deleting an activity whether to only hide it or to also delete its source file from disk. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Make the explorer tile grid line color and the zoom level from which it appears configurable in the tile rendering settings. ([GH-518](https://github.com/martin-ueding/geo-activity-playground/issues/518))

Changed:

- Store name, kind and equipment separately as stated by the activity file, as extracted from its path, and as set by you. Your edits now survive every re-import. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Apply improvements to the file parsers and to the computed values to activities that are already imported, on the next scan, without asking you to do anything. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Follow activity files that you move within the `Activities` directory, so that a file sorted into a folder for its kind or equipment updates the activity. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Re-import an activity whose file changed on disk instead of ignoring it. It keeps its tags, photos and edits, and its trim is reset if the length changed. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Keep the FIT file and the summary that the Hammerhead API returns, so that these activities can also be parsed again later. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Report an upload of a file that is already present instead of only calling it skipped, and import the activity again if it had been hidden before. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Crop the equipment pictures in the overview to a common height so that the cards line up. Equipment without a picture gets a gradient placeholder. ([GH-517](https://github.com/martin-ueding/geo-activity-playground/issues/517))

Fixed:

- Apply the metadata extraction regexes to existing activities again. This raised an error before and silently overwrote names that you had edited. ([GH-515](https://github.com/martin-ueding/geo-activity-playground/issues/515))
- Reload all explorer layers after marking a tile as inaccessible, so that the cluster and square coloring updates right away. ([GH-514](https://github.com/martin-ueding/geo-activity-playground/pull/514))
- List only the kinds used with an equipment in the legend of its yearly distance plot. ([GH-516](https://github.com/martin-ueding/geo-activity-playground/issues/516))
- Show the year in the tooltip of the yearly distance plot again, and give activities without a start time their own bar. ([GH-516](https://github.com/martin-ueding/geo-activity-playground/issues/516))

## Version 1.54.0 — 2026-08-30

Added:

- Allow removing a picture from equipment. ([GH-507](https://github.com/martin-ueding/geo-activity-playground/issues/507))
- Allow deleting equipment that has no activities or kind assigned to it. ([GH-506](https://github.com/martin-ueding/geo-activity-playground/issues/506))
- Set the `serve` options host, port, HTTP server, workers and threads via the `GAP_*` environment variables. ([GH-510](https://github.com/martin-ueding/geo-activity-playground/issues/510))

Changed:

- Derive the default number of worker processes from the available CPU cores and memory instead of always using 4. Small containers now start fewer workers. ([GH-510](https://github.com/martin-ueding/geo-activity-playground/issues/510))

Fixed:

- Make explorer tiles clickable again when there is no cluster to zoom to, like on a fresh installation. ([GH-512](https://github.com/martin-ueding/geo-activity-playground/pull/512))
- Honor the "Show progress markers on the activity map" setting on all maps, not just the activity page. ([GH-511](https://github.com/martin-ueding/geo-activity-playground/pull/511))
- Seed the cluster and square history plots with counted inaccessible tiles, so they no longer contradict the headline numbers. ([GH-513](https://github.com/martin-ueding/geo-activity-playground/issues/513))
- Apply the "apply privacy zones to activity tracks" setting to the "New Tiles Activity Track" map layer as well. ([GH-509](https://github.com/martin-ueding/geo-activity-playground/issues/509))
- Sum calories across all session messages in a FIT file instead of keeping only the last one, fixing chained/concatenated FIT files. ([GH-508](https://github.com/martin-ueding/geo-activity-playground/issues/508))

## Version 1.53.0 — 2026-08-29

Added:

- Add opt-in settings to apply privacy zones to activity tracks everywhere, and separately to the heatmap. Both default to off. ([GH-504](https://github.com/martin-ueding/geo-activity-playground/issues/504))

Changed:

- Split the privacy zones settings page into an overview and separate new/edit/delete pages, matching the pattern used for activity kinds and tags.

Fixed:

- Fix internal server error on the equipment overview page when an equipment has no activities yet. ([GH-503](https://github.com/martin-ueding/geo-activity-playground/issues/503))
- Fix "what's new" link on the main page pointing to a 404. ([GH-505](https://github.com/martin-ueding/geo-activity-playground/issues/505))

## Version 1.52.0 — 2026-08-29

Added:

- Show how many tiles an activity discovered in its emoji summary, with one square emoji per explorer zoom level. ([GH-497](https://github.com/martin-ueding/geo-activity-playground/issues/497))

Changed:

- Color the years in the cumulative-per-year charts on an ordinal viridis scale, so the current year stands out against the earlier ones. ([GH-496](https://github.com/martin-ueding/geo-activity-playground/issues/496))
- Group the tile downloads below the explorer map by explored, missing and inaccessible tiles, with one button per file format. ([GH-498](https://github.com/martin-ueding/geo-activity-playground/issues/498))
- Update `leaflet-relief` to 1.7.0, which scales the hillshade gradients itself, and remove the local monkey patch. ([GH-500](https://github.com/martin-ueding/geo-activity-playground/issues/500))

Fixed:

- Show the elevation Eddington number as the number of days, not as the elevation gain. ([GH-501](https://github.com/martin-ueding/geo-activity-playground/issues/501))
- Fix the yearly elevation Eddington number showing NaN when every day of the year meets its elevation threshold. ([GH-502](https://github.com/martin-ueding/geo-activity-playground/issues/502))


## Version 1.51.0 — 2026-08-23

Added:

- The date headings in the “Latest activities” list on the landing page link to the respective day overview.
- The landing page shows week, month and year totals against the previous period.
- The landing page lists recently used equipment with its maintenance progress and the best activities of the last 90 days.
- After an update, a dismissible note at the top of the page states the previously used version and links to the changelog, once per browser. ([GH-495](https://github.com/martin-ueding/geo-activity-playground/issues/495))

Changed:

- All charts now scale to the width of their container instead of using a fixed pixel width. Charts in tabs no longer render at a fallback width.
- The landing page is split into an activity feed and a sidebar with the auxiliary statistics.

Fixed:

- The map tile URL is now validated before it is stored, so a faulty one is reported in the form instead of breaking the settings page. ([GH-494](https://github.com/martin-ueding/geo-activity-playground/issues/494))
- The widespread `{z}` placeholder in map tile URLs is accepted and converted into `{zoom}`. ([GH-494](https://github.com/martin-ueding/geo-activity-playground/issues/494))
- Tile sources that serve 512 px tiles, like MapTiler, no longer produce scrambled images; such tiles are downscaled to 256 px. ([GH-494](https://github.com/martin-ueding/geo-activity-playground/issues/494))
- The Mapterhorn hillshade no longer fades out as one zooms in; the webui corrects the fixed gradient scaling of `leaflet-relief` ([upstream bug](https://github.com/glandais/leaflet-relief/issues/94)). ([GH-475](https://github.com/martin-ueding/geo-activity-playground/issues/475))


## Version 1.50.0 — 2026-08-18

Changed:

- The “New Tiles & Cluster Growth” and “New Tiles Activity Track” layers default to the last day with new tiles instead of the last activity with new tiles, so days recorded as several activities show all of them. The `activity_id` parameter still selects a single activity.

## Version 1.49.0 — 2026-08-16

Added:

- Add an "Activity track color" setting under Settings → Tile Rendering, used both for the "New Tiles Activity Track" tile layer and for the track line on the activity page. It was previously fixed to red. ([GH-476](https://github.com/martin-ueding/geo-activity-playground/issues/476))

Changed:

- The webserver now refuses to start when the bundled JavaScript and CSS assets are missing, instead of serving unstyled pages. The error message explains that npm is needed to build them. ([GH-491](https://github.com/martin-ueding/geo-activity-playground/issues/491))

## Version 1.48.0 — 2026-08-14

Added:

- Add cross-source duplicate matching that is based on starting time and distance/duration. This is an opt-in feature, see Settings → Duplicate Matching. Duplicates can be looked at and resolved manually. You can also enable auto-resolution and set priorities for the sources. ([GH-473](https://github.com/martin-ueding/geo-activity-playground/issues/473))

Changed:

- Simplify the "latest new" explorer color strategy:
  - It is now a stand-alone layer that doesn't need to be composed with other layers.
  - The tile styles expose ever possible combination instead of relying on the user to find a coloring scheme that composes. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))
  - On the settings page, the different styles are grouped by the layer that use them.
- Docker images are now built by installing the published PyPI release directly instead of from a source checkout, so they always reflect a stable, already-tested release.
- Use a bundler for all external ES resources.
- Stop recomputing tile visits and explorer tile state every 50 activities during the directory import.
- Group the "Explorer Levels" (previously "Explorer Zoom Levels"), "Counted Activities" (split out of "Explorer Tiles"), "Inaccessible Tiles" (previously "Explorer Tiles"), and "Tile Coloring" (previously "Tile Rendering") settings pages under their own "Explorer Tiles" section in the settings navigation, instead of scattering them across "Display".
- Regroup the main navigation.
- Highlight the current page in the main navigation.

Fixed:

- Discard corrupted legacy heatmap cache files during the startup import into the database instead of aborting the whole import and re-logging the same error on every startup.
- Tiles marked as inaccessible are no longer drawn in the `missing` color strategy of the explorer tile URL, matching the existing exclusion in the missing-tiles downloads. ([GH-478](https://github.com/martin-ueding/geo-activity-playground/issues/478))
- Fix race condition when creating default explorer color styles.

Security:

- Stop loading the `leaflet-relief` hillshade plugin from a jsDelivr CDN at runtime; it's now bundled locally like the rest of the webui's JavaScript dependencies.
- Routes that delete or otherwise mutate data (bookmarks, search queries, segments, maintenance actions and tasks, plot specs, kinds, explorer tile state, logout, activity re-import) now require `POST` instead of accepting plain `GET`. A `GET` route can be triggered merely by following a link — by a crawler, a browser's link prefetching, or a malicious page — without any confirmation.

## Version 1.47.0 — 2026-08-08

Added:

- Explorer tiles now respect the activity filter. ([GH-480](https://github.com/martin-ueding/geo-activity-playground/issues/480))
  - A settings page to choose which activity kinds count toward explorer tiles, replacing the per-kind “consider for achievements” switch. Changing it no longer requires re-importing anything.
- Inaccessible tiles can optionally count toward cluster and square.. ([GH-481](https://github.com/martin-ueding/geo-activity-playground/issues/481))
- The rendering of explorer tiles can now be fully customized. For each kind of special tile (e.g. visited, missing, new in this activity), you can set a fill color, border color, border style and stripe color. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))
- Expose the selection of explorer zoom levels other than 14 and 17. ([GH-483](https://github.com/martin-ueding/geo-activity-playground/issues/483))
- New map layer per explorer zoom level that draws the track of the most recent activity which discovered a tile at that zoom level as a red line. It is available as the overlay tile URL `/explorer/{zoom}/latest-new-tiles-activity/{z}/{x}/{y}.png` and as the `latest_new_activity` kind in the combined style JSON. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))

Changed:

- The cluster and square evolution plots load after the rest of the Explorer Tiles page, so the page itself is no longer held up by them.
- Enable “Mapterhorn Hillshade” overlay by default. ([GH-489](https://github.com/martin-ueding/geo-activity-playground/issues/489))

Fixed:

- The heatmap overlay on the Explorer Tiles page ignored the activity filter.
- Activities of a kind that does not count for explorer tiles could still become the recorded first or last visitor of a tile when an activity's start time changed. Car and train rides no longer leak into the tile visit metadata that way.
- The cluster size evolution plot includes the moment the first cluster tile appeared, which was previously omitted. ([GH-481](https://github.com/martin-ueding/geo-activity-playground/issues/481))
- Marking a tile as inaccessible updates the “Inaccessible Tiles” layer right away. ([GH-478](https://github.com/martin-ueding/geo-activity-playground/issues/478))
- The “Mapterhorn Hillshade” overlay is upscaled above zoom level 17 instead of vanishing. ([GH-475](https://github.com/martin-ueding/geo-activity-playground/issues/475))
- The aggregate map on “Activities Overview & Search (Map)” left out tracks. Activities recorded in several segments used up a separate line budget, so the map stopped short of the promised 100 activities, and it drew the oldest activities instead of the latest ones.

## Version 1.46.0 — 2026-08-03

Added:

- A combined style JSON endpoint `/explorer/style.json` for MapLibre GL clients that lets several explorer layers (different zoom levels, color strategies, and inaccessible tiles) be combined into a single style document. Without parameters it includes the `colorful_cluster` and `inaccessible` layers for every configured explorer zoom level; a `layers` parameter of comma-separated `zoom:kind` entries selects exactly which layers to combine and in which order. ([GH-484](https://github.com/martin-ueding/geo-activity-playground/issues/484))
- The Explorer Tiles page offers the inaccessible tiles in the visible area as a GeoJSON, GPX, or KML download, alongside the existing missing and explored tile downloads. ([GH-487](https://github.com/martin-ueding/geo-activity-playground/issues/487))

Fixed:

- The maps on an activity page show the “New Tiles & Cluster Growth” layer even when saved layer preferences from an earlier version selected something else. Layers introduced after the user last saved their preferences are switched on once and added to the saved selection, so that turning them off afterwards keeps them off. ([GH-486](https://github.com/martin-ueding/geo-activity-playground/issues/486))
- The Equipment page no longer appears in the Settings sidebar. It is a usage overview with pictures and charts rather than a settings dialog, and it already has its own entry in the main navigation. ([GH-482](https://github.com/martin-ueding/geo-activity-playground/issues/482))

## Version 1.45.0 — 2026-08-03

Changed:

- The explorer tile layer for new tiles now shows what an activity changed rather than only which tiles it discovered. Newly discovered tiles get an orange border, tiles that joined a cluster get a blue one, and tiles that did both get two nested borders. The borders are drawn inside the tile, so the outlines of neighboring tiles no longer overlap. The layer is called “New Tiles & Cluster Growth” and accepts an `activity_id` parameter to pick an activity other than the latest one. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366), [GH-476](https://github.com/martin-ueding/geo-activity-playground/issues/476))
  - The maps on an activity page use that layer on top of the colorful cluster layer instead of drawing their own outlines, and list how many tiles fall into each category. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))
  - The two new border colors can be adjusted under Settings → Display → Color Strategy.
- Tiles marked as inaccessible are drawn in a separate “Inaccessible Tiles” map layer instead of being hatched into every explorer tile layer. That way the marks can be toggled independently of the explorer layer, and they are available as their own overlay tile URL `/explorer/{zoom}/inaccessible-tile/{z}/{x}/{y}.png`.
- Improve database performance by compressing the heatmap cache, adding more indices and regularly vacuuming the database.

Fixed:

- Tiles marked as inaccessible are left out of the downloads of missing tiles in the explorer tile map, the square planner and the `export-kml` command. ([GH-479](https://github.com/martin-ueding/geo-activity-playground/issues/479))
- Map previews that load their geometry over the network, like the ones on the home page, no longer stay blank at random. Their scripts ran while the page was still parsing, whereas the script defining `add_map` only ran afterwards, so every preview whose data arrived early failed. They are module scripts now and therefore run in order.
- Metadata extraction regexes now match on Windows as well. The relative path was handed to the regex with the platform's separator, so patterns written with `/` never matched and every activity ended up with kind and equipment “Unknown”. The path is now always normalized to forward slashes.

## Version 1.44.0 — 2026-08-02

Added:

- Add an explorer tile layer that shows only the newly discovered tiles of the latest activity. It is selectable as “Latest New Tiles” in the map layer switcher and available as an overlay tile URL for external services. ([GH-476](https://github.com/martin-ueding/geo-activity-playground/issues/476))
- Uploading activity files now leads to a bulk edit page that lists every imported activity with a map preview and editable name, description, kind, equipment and tags. Two buttons fill in the name and kind of all activities at once, either from the activity file or from the file name, which helps when devices are inconsistent about where they store the activity name. ([GH-473](https://github.com/martin-ueding/geo-activity-playground/issues/473))
- Import the `<desc>` element of a GPX track as the activity description.
- Make the Mapterhorn hillshade overlay's opacity and blend mode configurable under Settings → Display → Map Tile Source. The overlay was hard to see over some base maps; `multiply` darkens and suits bright maps, whereas `screen` lightens and suits dark maps. ([GH-475](https://github.com/martin-ueding/geo-activity-playground/issues/475))

Changed:

- Uploading a file whose name is already taken no longer aborts the upload. The file is stored under the SHA-256 checksum of its content instead, and skipped entirely if that content is already present. ([GH-473](https://github.com/martin-ueding/geo-activity-playground/issues/473))

Fixed:

- Honor the `X-Forwarded-Proto`, `X-Forwarded-Host`, and related headers set by a reverse proxy. Login redirects behind an HTTPS reverse proxy no longer downgrade to `http://`. ([GH-477](https://github.com/martin-ueding/geo-activity-playground/issues/477))
- Uploading several files at once no longer leaves the ones after a name collision to be imported silently at the next start.

## Version 1.43.0 — 2026-08-01

Added:

- Add a currency setting under Settings → Display → Currency. Maintenance costs were previously shown as bare numbers with no indication of their unit. Setting an ISO 4217 code formats all amounts in your locale's convention and labels the cost axes and tooltips in the maintenance and equipment plots. There is a single currency for all entries and no conversion; leaving the setting empty keeps the previous bare numbers.

Changed:

- Update the German and Dutch translations, adding the 172 and 174 strings that were still untranslated after the recent maintenance tracker, excluded activities, Hammerhead and technical maintenance features.

Fixed:

- Treat an interval of zero on a recurring maintenance task as “no interval” instead of “due immediately”. Tasks that only have a kilometer interval no longer stay overdue right after being marked as done.
- Draw maintenance actions without a cost with a symbolic minimum thickness in the maintenance cost flow chart. They were previously invisible, and an equipment whose actions were all free produced an empty chart. Tooltips still show the actual cost.

## Version 1.42.0 — 2026-08-01

Added:

- New equipment maintenance tracker:
  - Add a per-equipment detail page with its usage plots and an edit form for the name and usage offset, linked from the equipment overview. Creating equipment also moved here from the settings page.
  - Add pictures per equipment.
  - Add a maintenance cost flow chart to each equipment's detail page, showing the cost of that equipment's maintenance actions broken down by title.
  - Show a "Due maintenance tasks" box on the landing page listing overdue recurring tasks across all equipment.
- Add the ability to mark missing explorer tiles as inaccessible; marked tiles are shown with diagonal gray stripes on every explorer overlay.
- Record activities that fail to import (parse errors, no geospatial data, empty time series) in a new "Excluded Activities" settings page instead of just logging a warning on every import scan. Files are only retried once their content changes, or after being retried manually from that page. ([GH-472](https://github.com/martin-ueding/geo-activity-playground/issues/472))
- Add a `source` column to `Activity` that records which importer created the record.
- Consolidate all tests in the `tests/` directory with shared fixtures, add a smoke test that fetches every `GET` route against a database seeded from real activity files, render templates with `jinja2.StrictUndefined` in tests, and check the Alembic migrations against the models. The test suite runs as a pre-push hook; see the new [Run the Tests](run-the-tests.md) documentation.

Changed:

- Move all application settings from the `config.json` file into the database, split across domain-grouped tables (heart rate, Strava, activity import, UI, and map). Settings are seeded once from an existing `config.json` on the next start, after which the database is authoritative and the file can be deleted. Privacy zones now live in their own database table instead of the config file.
- Unify the Strava API and checkout importers into a single `features/strava/` package, a single settings page, and a compound `StravaActivitySource` that runs the checkout import before the API import.
- Replace the equipment overview table with Bootstrap cards showing each equipment's usage, first use and last use, linking to its new detail page.
- Record Hammerhead activities without geographic data as excluded instead of silently skipping them, so their FIT files are no longer downloaded again on every scan.
- Require a POST request to delete an activity, so the delete action cannot be triggered by following a link.

Removed:

- Remove the `/settings/manage-equipments` bulk-edit page; editing and creating equipment now happens on the equipment pages instead.

Fixed:

- Deleting an activity now sticks: it is recorded as excluded from import, so the next scan does not add it back. This works for every source, keyed by the file content hash for directory imports and by the remote activity ID for Strava and Hammerhead. Source data is never deleted, so the file in `Activities/` stays where it is and the activity can be brought back from Settings → Excluded Activities. ([GH-474](https://github.com/martin-ueding/geo-activity-playground/issues/474))
- Fix deleting an activity leaving its time series file behind in `Time Series/`. The wrong file name was used, so the parquet file was never removed.
- Fix the Strava API importer's duplicate check, which compared a number against the text `upstream_id` column and therefore never matched. The Strava checkout importer now stores `upstream_id` as text as well, matching every other importer.
- Fix a crash when recomputing segments after changing the time-gap threshold. The reprocessing now uses the raw time series (matching the re-enrich and repair actions) instead of the trimmed series, which caused an out-of-bounds index for trimmed activities.
- Use a root-relative tile URL in the explorer's `style.json` instead of one built from `request.url_root`, which produced `http://` URLs behind an SSL-terminating reverse proxy and made browsers block the tiles as mixed content. ([GH-470](https://github.com/martin-ueding/geo-activity-playground/issues/470))
- Fix downloading the heatmap as a PNG image, which failed with an error because the image was allocated without an alpha channel.

Removed:

- Drop the unused `num_processes` setting and the redundant `equipment_offsets` config seed (equipment offsets are edited directly on the equipment).

## Version 1.41.0 — 2026-07-15

Changed:

- Rework the Docker Compose documentation to focus on the pre-built GHCR image. ([GH-466](https://github.com/martin-ueding/geo-activity-playground/issues/466))
- Rework the Docker run documentation to focus on the pre-built GHCR image. ([GH-465](https://github.com/martin-ueding/geo-activity-playground/issues/465))
- Document the OsmAnd online overlay map. ([GH-467](https://github.com/martin-ueding/geo-activity-playground/issues/467))
- Offer the explorer overlays (cluster, visits, missing, …) for every enabled explorer zoom level in the map layer control, named `Explorer {zoom} {strategy}` so they cluster by zoom level, instead of only a single fixed zoom. On the explorer tile pages the overlay for the page's own zoom level stays selected by default, and the chosen overlay strategy is remembered across pages while following each page's zoom.


## Version 1.40.0 — 2026-07-14

Added:

- Add a "Disconnect" button to the Strava and Hammerhead settings pages. Disconnecting clears the stored authorization code and access/refresh tokens (Strava's cached token file, respectively the Hammerhead auth row's token fields), while keeping the client ID/secret so reconnecting doesn't require re-entering the developer app credentials. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/issues/440))

Changed:

- Align all maps (home, day, activity name, activity lines, photo, search, segments, hall of fame, privacy zones) with the explorer and heatmap views so they offer the same selectable base and overlay layers instead of a single hardcoded background. ([GH-464](https://github.com/martin-ueding/geo-activity-playground/issues/464))

Fixed:

- Reload the configuration from `config.json` when the file changes on disk, based on its modification time. This fixes config changes that are seemingly not applied.
- Return a proper response from the shutdown endpoint when running with multiple worker processes, instead of falling off the end of the view function and raising a `TypeError`. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))

## Version 1.39.4 — 2026-07-13

Fixed:

- Fix timezone mismatch when checking whether the Hammerhead access token has expired: SQLite strips timezone info from stored datetimes, so comparing a naive `expires_at` read from the database with a timezone-aware `datetime.now(UTC)` raised a `TypeError`. Both the stored value and the comparison now use naive UTC. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))

## Version 1.39.3 — 2026-07-11

Fixed:

- Exchange the Hammerhead OAuth authorization code for an access token immediately after the callback, instead of waiting for the next activity scan; the code expires quickly, so deferring the exchange caused a persistent `invalid_auth_request` error. Also add the `state` parameter to the authorization request for CSRF protection, as required by the Hammerhead API. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))

## Version 1.39.2 — 2026-07-11

Fixed:

- Pass `--transparent` to `mkgmap` so the explorer tile overlay in the generated Garmin map no longer hides the underlying base map on the device. ([GH-461](https://github.com/martin-ueding/geo-activity-playground/issues/461))

## Version 1.39.1 — 2026-07-11

Fixed:

- Send `redirect_uri` in the Hammerhead OAuth token exchange, matching the value used in the authorization request; the Hammerhead API rejected the exchange without it. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))

## Version 1.39.0 — 2026-07-10

Added:

- Add a Markdown `description` field to activities, editable on the edit activity page and rendered on the activity detail page. ([GH-463](https://github.com/martin-ueding/geo-activity-playground/discussions/463))
- Allow coloring the activity map line by heart rate, cadence or power (when available), plus a "None" option for a single solid color. ([GH-462](https://github.com/martin-ueding/geo-activity-playground/issues/462))
- Add a "Map Display" setting to hide the progress marker pie charts on the activity map. ([GH-462](https://github.com/martin-ueding/geo-activity-playground/issues/462))

Changed:

- Document the `/explorer/{zoom}/style.json` endpoint on the explorer server-side page and in "Using Maps as Overlays". ([GH-459](https://github.com/martin-ueding/geo-activity-playground/issues/459))
- Offer the same background map layer choices (Grayscale, Pastel, Color, Inverse Grayscale, Blank, hillshade, …) on the activity detail map as on the explorer and heatmap views. ([GH-462](https://github.com/martin-ueding/geo-activity-playground/issues/462))

Fixed:

- Require `vl-convert-python>=1.9.0`. ([GH-460](https://github.com/martin-ueding/geo-activity-playground/issues/460))
- Fix `mkgmap` invocation for the Garmin IMG download so `--description` is passed as `--description=…` instead of a separate argument, which `mkgmap` was misinterpreting as an input file. ([GH-461](https://github.com/martin-ueding/geo-activity-playground/issues/461))

## Version 1.38.0 — 2026-07-06

Added:

- Add a `/explorer/{zoom}/style.json?color_strategy={strategy}` endpoint that returns a MapLibre GL-compatible style document with the GAP explorer tiles injected as a raster source and layer. If `map_style_url` is set in `config.json`, the referenced style is fetched and extended; otherwise a minimal raster style using the configured `map_tile_url` is generated. The explorer tile and style endpoints now include `Access-Control-Allow-Origin: *` headers so that browser-based external map applications (e.g. Wanderer) can consume them directly. ([GH-459](https://github.com/martin-ueding/geo-activity-playground/issues/459))

Fixed:

- Fix Hammerhead client ID and secret being silently lost when the OAuth callback was handled by a different gunicorn worker than the settings form POST. Credentials are now stored in the database (shared across all workers) instead of `config.json`. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))

## Version 1.37.0 — 2026-07-05

Added:

- Add an `annotate-photos` CLI command that reads the capture time from JPEG EXIF, matches it against recorded activity time series, and writes the interpolated GPS coordinates back into the image file.
- Add an `export-kml` CLI command that exports explorer tiles as a KML file without starting the web server. Supports three formats: `squadrats` (Garmin/Squadrats-compatible KML for zoom 14 and 17, the default), `missing` (unvisited tiles in the bounding box around explored tiles), and `explored` (all visited tiles). ([GH-455](https://github.com/martin-ueding/geo-activity-playground/issues/455))
- Add documentation article on syncing activity data between multiple computers using a cloud sync service.

Fixed:

- Remove the `simplekml` dependency, which only ships as a source distribution and fails to install on Python 3.14. KML generation now uses the stdlib `xml.etree.ElementTree` module instead. ([GH-456](https://github.com/martin-ueding/geo-activity-playground/issues/456))

## Version 1.36.0 — 2026-06-30

Added:

- Add KML export for explored and missing explorer tiles, and a one-click Garmin map (`.img`) download that is offered when `mkgmap` is installed on the host. This makes it easier to show missing tiles as a map overlay on a Garmin device. ([GH-455](https://github.com/martin-ueding/geo-activity-playground/issues/455))
- Add a Squadrats-compatible KML export of all explored tiles (zoom 14 and 17, plus the largest square at each zoom level) so explored tiles can be imported into the Explorer Tile Helper app.
- Add a contributors page to the documentation that credits everyone who has contributed code, documentation, and fixes.
- Add a ready-to-use `docker-compose.yml` so the app can be started with `docker compose up` (image, port 5000, a `/data` volume, and auto-restart) instead of crafting a `docker run` command by hand. ([GH-452](https://github.com/martin-ueding/geo-activity-playground/issues/452))

Changed:

- Split the explorer tile documentation along Diátaxis lines: the _Explorer Tiles_ page now only explains the concept, while the new _Explorer Tiles on the Go_ guide covers getting tiles into navigation apps and onto a Garmin device, and the new _Cluster History_ guide covers the history overlay and video export.
- Updated the screenshots in the screenshot tour and refreshed the heatmap hero image on the landing page to reflect the current interface.
- Reorder the documentation navigation by themes and topics, not by Diataxis types.

Fixed:

- The admin shutdown route now stops all Gunicorn workers, not just the one handling the request.
- Fix `num_new_tiles_14` in plot builder. ([GH-453](https://github.com/martin-ueding/geo-activity-playground/issues/453))

## Version 1.35.0 — 2026-06-26

Security:

- Activity action buttons (Edit, Trim, Re-enrich, Delete) are now hidden unless the user is logged in. This reduces unnecessary attack surface for public instances ([GH-450](https://github.com/martin-ueding/geo-activity-playground/issues/450)).

## Version 1.34.0 — 2026-06-23

Added:

- Eighth-progress markers (1/8, 3/8, 5/8, 7/8) on activity tracks that exceed the configured thresholds. They are rendered smaller than the quarter markers to visually distinguish them. Thresholds are `eighth_marker_min_distance_km` (default 30) and `eighth_marker_min_duration_hours` (default 3) in `config.json`.
- Distance / Time toggle in the activity map view. Switching to Time repositions the progress markers at equal fractions of elapsed duration.

Changed:

- Gunicorn now starts with `preload_app = True`, so the application is fully loaded before workers are forked. Worker processes share read-only code pages copy-on-write, reducing total physical RAM usage.

Fixed:

- Viewing activities failing with HTTP 500 due to `make_geojson_from_time_series` not passing the configured eighth-marker distance threshold to the progress marker renderer.
- Vega console warning about v6 specs being loaded with a v5 runtime. Updated vendored JS from Vega 5 / Vega-Lite 4 / vega-embed 6 to Vega 6.2.0 / Vega-Lite 6.4.3 / vega-embed 7.1.0, matching what vegafusion 2.x generates.

## Version 1.33.0 — 2026-06-20

Added:

- The metadata-extraction settings page now has an "Apply to existing activities" button. Clicking it re-runs the configured path regexes against all already-imported activities and updates `kind`, `equipment`, and `name` for every activity whose path matches. Activities that do not match any regex are left untouched. This avoids a full re-import when regexes are added after the initial import. ([GH-447](https://github.com/martin-ueding/geo-activity-playground/issues/447))

Changed:

- The documentation navbar now has a "Docs" entry that leads directly into the documentation, replacing the redundant "Home" link that duplicated the logo.
- Explorer and square-planner tiles now read tile visits scoped to the visible area from the database on each request, instead of caching the full per-zoom set in process memory. Zoomed-out tiles render faster because only the tiles in view are read, and the explored-tile layer stays correct across multiple worker processes. ([GH-444](https://github.com/martin-ueding/geo-activity-playground/issues/444))
- The `Cache/tile-state` pickle and its work-tracker file are gone. Activity-per-tile membership, the explorer square, and the cluster/square evolution plots are now stored in the database, so all tile state is consistent across worker processes and survives without a separate cache file. On the first launch after upgrading, the explorer tiles are recomputed once to populate the new tables. ([GH-444](https://github.com/martin-ueding/geo-activity-playground/issues/444))

Fixed:

- Fixed overlapping right-side axis labels in the "Monthly Distance and New Tiles" and "Daily Distance and New Tiles" plots by merging the two tile series into a single layer with color encoding. Refs: [GH-445](https://github.com/martin-ueding/geo-activity-playground/issues/445)
- Photo thumbnails now render correctly even when the photo cache directory does not exist yet. ([GH-446](https://github.com/martin-ueding/geo-activity-playground/issues/446))
- The explorer cluster coloring, the cluster tile counter, and the map centering now read the current cluster state directly from the database instead of a per-process in-memory structure. They update immediately after a new activity is imported, even when the web server runs multiple worker processes (Gunicorn) and regardless of which worker handled the import. ([GH-444](https://github.com/martin-ueding/geo-activity-playground/issues/444))

## Version 1.32.0 — 2026-06-10

Added:

- Photos can now be imported automatically from the `Photos/` directory, mirroring how `Activities/` works. Drop photo files there (and sync that directory via OneDrive or similar) and they will be picked up on the next scan. Each machine builds its own database independently from the shared files.
- The `serve` command now opens the web interface in the default browser shortly after startup. On headless systems where no browser is available this fails silently.

Changed:

- Thumbnail caches for photos moved from `Photos/size-*/` to `Cache/Photos/size-*/`, keeping `Photos/` a clean inbox for source files only. Existing installations are migrated automatically on startup.
- Photo files uploaded via the web form are now stored under their original filename instead of a UUID.

Fixed:

- Store Hammerhead code in config between requests. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/issues/440))

## Version 1.31.1 — 2026-06-09

Added:

- Add a "hero" style home page to the docs to make this project look more polished and attractive.
- Announce new releases on Mastodon.

Fixed:

- Explorer tile view (zoom level 17 map and tile counter) now updates immediately after a new activity is imported, without requiring a server restart. ([GH-444](https://github.com/martin-ueding/geo-activity-playground/issues/444))

Changed:

- Explain the Strava API changes in the documentation.
- Make tile visit retrieval faster. ([GH-436](https://github.com/martin-ueding/geo-activity-playground/issues/436))

Removed:

- Remove the client ID and secret of the Strava API app that was shipped so far. Due to the changes to the Strava API, my API app in my free Strava account won't be able to be used from 2026-07-01 onward.

## Version 1.31.0 — 2026-06-01

Changed:

- The share picture now uses a proper sans-serif font (Open Sans), displays the activity name in a header overlay at the top, and arranges stats (distance, duration, calories, steps) as labeled columns in the footer. The route line has a white halo for better visibility against light and dark map tiles.
- Move the **Time Zone Fixer** into Settings → Technical Maintenance; its dedicated navigation entry and standalone page have been removed.
- The Hammerhead settings page now shows step-by-step instructions for registering a developer account at `dashboard.hammerhead.io/create` to obtain OAuth credentials, replacing the previous vague wording. ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))
- The VitePress documentation now shows h2 and h3 headings in the right-side outline (table of contents).
- Localhost URLs in the Docker how-to pages are now rendered as inline code instead of links, removing the need for VitePress dead-link suppression.
- Move license file into documentation.

Fixed:

- Backward segment matches now correctly compute average power. Previously the time-series slice used `[i_entry : i_exit + 1]`, which is empty when `i_entry > i_exit` (backward traversal), causing power to show as 0. ([GH-438](https://github.com/martin-ueding/geo-activity-playground/issues/438))
- Heatmap tiles no longer fail with a 500 error when multiple tiles are loaded concurrently and SQLite write lock contention occurs. Cache writes are now serialized via a threading lock, and any remaining transient lock errors degrade gracefully (tile is still rendered, just not cached). ([GH-436](https://github.com/martin-ueding/geo-activity-playground/issues/436))

Removed:

- Remove the **Kalman filter playground** as the filter doesn't seem to improve the data situation. ([GH-345](https://github.com/martin-ueding/geo-activity-playground/issues/345))

## Version 1.30.0 — 2026-05-31

Added:

- **Filter Playground**: a new page reachable via the "Filter Playground" button on any GPS activity. It lets you experiment with a Kalman filter (constant-velocity model with innovation gating) on the raw GPS track without writing anything back to the database. Three parameters can be tuned interactively — GPS noise σ, process noise σ, and chi-squared gate threshold — and the page updates a Leaflet map (original track, filtered track, excluded points) and a speed comparison plot in real time. ([GH-345](https://github.com/martin-ueding/geo-activity-playground/issues/345))
- Power time-series plot on the activity view page, shown when the activity contains power data. ([GH-438](https://github.com/martin-ueding/geo-activity-playground/issues/438))
- Power data is now extracted from FIT (standard `power` field), GPX (bare `<power>` element and Garmin TrackPointExtension v2 `PowerInWatts`), and TCX (Garmin Activity Extensions `Watts`) files. ([GH-438](https://github.com/martin-ueding/geo-activity-playground/issues/438))
- New maintenance action **Re-import time series from files** that re-reads the raw time series from the original activity files (GPX, FIT, TCX, …) for all file-based activities and re-runs enrichment. Existing metadata (name, equipment, kind, tags) is preserved, so this lets users pick up parser improvements without losing their edits.

Fixed:

- On Windows, Gunicorn is not supported (it depends on Unix-only modules). The default HTTP server is now **Waitress** on Windows, and Gunicorn is no longer installed as a dependency there. If `--http-server gunicorn` is passed explicitly on Windows, it falls back to Waitress with a warning. ([GH-442](https://github.com/martin-ueding/geo-activity-playground/issues/442))

Changed:

- Migrate the documentation from [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) to [VitePress](https://vitepress.dev/) as I didn't want to watch the [collapse of MkDocs](https://fpgmaas.com/blog/collapse-of-mkdocs/) any more.

## Version 1.29.0 — 2026-05-31

Added:

- Switch to **Gunicorn as the default HTTP server**. Gunicorn uses pre-fork multiprocessing with `gthread` workers, giving true parallelism across CPU cores. Control the process count with `--workers` (default: 4) and the thread count per process with `--threads` (default: 8). Waitress and Werkzeug remain available via `--http-server waitress/werkzeug`. The activity importer now also runs synchronously before the server starts, which is a prerequisite for multi-process servers.
- Add **Hammerhead Karoo API integration** analogous to the Strava integration: register a Hammerhead OAuth app, paste the client ID/secret on the new Hammerhead settings page, and rides recorded on a Karoo head unit are downloaded automatically (FIT file per activity). ([GH-440](https://github.com/martin-ueding/geo-activity-playground/discussions/440))
- Allow editing the **start time** of an activity from the edit page.
- Add a **Table Columns** settings page that toggles which columns appear in summary tables. The segment matches table now supports optional **average speed** and **average power** columns; power is populated from the activity's power channel during matching, so re-match an existing segment to backfill values. ([GH-438](https://github.com/martin-ueding/geo-activity-playground/issues/438))

Fixed:

- Remove **duplicate default markers** on the activity map: the track GeoJSON embeds progress-marker points that were being rendered twice — once as default Leaflet beach-flag pins and once as the intended quarter-progress icons. The track layer now filters out Point features so only the styled LineStrings are drawn.
- Improve **GPS spike filter** to use acceleration (km/h per second) instead of raw speed change per sample, so short-duration spikes (e.g. 15 → 75 km/h in 1 second) are now caught regardless of the GPS sampling interval. The bilateral rise-and-fall check still prevents legitimate sustained high speeds from being removed. Also fixed a silent pandas Copy-on-Write bug that prevented the spike interpolation from taking effect. ([GH-345](https://github.com/martin-ueding/geo-activity-playground/issues/345))
- Fix **day overview crash** when a route without time information has a manually set start time: the missing moving speed previously caused a `TypeError` in the template. ([GH-435](https://github.com/martin-ueding/geo-activity-playground/issues/435))
- Truncate long **upstream IDs** on the activity detail page with a CSS ellipsis so they no longer overflow; the full ID is still selectable and shown in a tooltip on hover.
- Show **start time with calendar link** on the activity overview for routes with a manually set start datetime (previously only shown when GPS timestamps were present).
- Avoid a **full tile-visit recomputation** (~30 minutes on a large database) after editing the start time of an activity that was imported without time information. The affected tile visits are now repaired incrementally and only the cluster history for zoom levels whose first-visit ordering shifted is rebuilt.
- Fix **`database is locked` crash when editing an activity** while another request (e.g. an in-flight import) was writing to the database. The SQLite engine now uses WAL journaling and a 30 s busy timeout so concurrent writers wait briefly instead of failing. ([GH-439](https://github.com/martin-ueding/geo-activity-playground/issues/439))
- Fix **`ValueError: max() iterable argument is empty` crash** when rendering explorer tiles at a zoom level that has no clusters yet. `MaxClusterColorStrategy` now treats the empty-clusters case as having no max-cluster members, and the dead `max()` call in `ColorfulClusterColorStrategy` (whose result was never used) has been removed. ([GH-436](https://github.com/martin-ueding/geo-activity-playground/issues/436))
- Fix **activity start time and elapsed time ignoring the trim**: trimming the first or last points of an activity (and re-enriching) now updates `start` and `elapsed_time` from the trimmed slice, matching how distance, moving time, and start/end coordinates already behave. ([GH-434](https://github.com/martin-ueding/geo-activity-playground/issues/434))
- Fix **explorer tiles and heatmap not reflecting newly imported activities** until the web server was restarted. The heatmap blueprint snapshotted `tile_state` sub-dicts at startup, which became stale whenever the tile state was reset (e.g. after a consistency-check failure during import). Tile and heatmap responses now also set `Cache-Control: no-cache` so browsers no longer serve stale PNG tiles after an import. ([GH-436](https://github.com/martin-ueding/geo-activity-playground/issues/436))

## Version 1.28.0 — 2026-04-28

Added:

- Add **re-enrich button** per activity and for all activities in Technical Maintenance: clicking it re-runs enrichment from the raw time series with `force=True`, applying updated processing logic such as the GPS spike filter to existing activities. ([GH-345](https://github.com/martin-ueding/geo-activity-playground/issues/345))

## Version 1.27.3 — 2026-04-27

Fixed:

- Fix **GPS speed spike filtering**: the previous outlier filter had two bugs — the threshold (`speed > 40 km/h AND diff > 10`) incorrectly flagged legitimate fast cycling and was far too low for car/train/airplane activities, and the `DataFrame.replace()` call was semantically wrong so no outliers were ever actually removed. The new filter uses a bilateral diff check: a point is a GPS spike only if the speed rose sharply (>100 km/h) coming in AND dropped sharply going out, catching isolated GPS errors while leaving sustained high speeds intact. ([GH-345](https://github.com/martin-ueding/geo-activity-playground/issues/345))
- Catch **Strava API authentication failure** (expired or invalid authorization code) gracefully: instead of crashing the importer thread, the error is now logged and the import continues to post-import phases. ([GH-414](https://github.com/martin-ueding/geo-activity-playground/issues/414))
- Fix **Year & Month Wrap internal server error** that persisted after 1.27.2: the earlier timezone fix left a datetime resolution mismatch (`datetime64[ns]` vs `datetime64[us]`) between the square evolution history and the checkpoint timestamps; align dtypes before the `merge_asof` call. ([GH-433](https://github.com/martin-ueding/geo-activity-playground/issues/433))

## Version 1.27.2 — 2026-04-26

Fixed:

- Fix **time travel in activity graphs around DST transitions**: activity time-series charts (speed, distance, elevation, heart rate, etc.) now display timestamps in the activity's local timezone rather than relying on the browser to convert UTC, preventing backward jumps when the browser timezone has a DST fall-back within the activity's UTC time window. ([GH-358](https://github.com/martin-ueding/geo-activity-playground/issues/358))
- Fix **Year & Month Wrap internal server error** caused by a dtype mismatch when merging square evolution history: normalize timestamps to tz-naive UTC so `merge_asof` keys are consistent. ([GH-433](https://github.com/martin-ueding/geo-activity-playground/issues/433))
- Fix **missing Leaflet marker icons** (empty squares on maps) by adding the marker PNG files to the correct `leaflet/images/` directory where Leaflet resolves them relative to its CSS. ([GH-432](https://github.com/martin-ueding/geo-activity-playground/issues/432))

## Version 1.27.1 — 2026-04-22

Fixed:

- Read Strava column mapping as UTF-8 to prevent encoding/umlaut errors on Windows. ([GH-414](https://github.com/martin-ueding/geo-activity-playground/issues/414))

## Version 1.27.0 — 2026-04-20

Added:

- Add **Waitress** as a faster HTTP server. Werkzeug can still be used with `--http-server werkzeug` on the command line for `serve`. ([GH-422](https://github.com/martin-ueding/geo-activity-playground/issues/422))
- Revive **explorer video export** as MP4: the `explorer-video` CLI now renders from SQLite tile history, and the Explorer page offers a direct “Generate explorer MP4” action.
- **Show default values** in the CLI `--help` message.

Changed:

- Make the Explorer **cluster history overlay opt-in**: the page now waits for an explicit "Load Cluster History" click, then fetches history metadata/snapshots via dedicated API routes before showing the overlay. ([GH-430](https://github.com/martin-ueding/geo-activity-playground/issues/430))
- Replace the **Month Wrap month picker** button wall with a compact dropdown selector to keep long activity histories navigable. ([GH-431](https://github.com/martin-ueding/geo-activity-playground/issues/431))
- Recompute **Explorer tiles** once after a Strava API sync batch finishes, instead of recalculating tile history after every imported backfill activity. ([GH-349](https://github.com/martin-ueding/geo-activity-playground/issues/349))

Fixed:

- Align **Month Wrap tile timelines** to each activity's local date so daily/monthly wrap charts no longer mix UTC tile events with local activity stats near day/month boundaries. ([GH-421](https://github.com/martin-ueding/geo-activity-playground/issues/421))
- Round **sharepic elapsed time** to whole seconds so generated share images no longer show microsecond precision. ([GH-429](https://github.com/martin-ueding/geo-activity-playground/issues/429))
- Remove duplicate **Date** response headers when running behind Waitress so reverse proxies like nginx no longer log "upstream sent duplicate header line" warnings for static assets. ([GH-424](https://github.com/martin-ueding/geo-activity-playground/issues/424))
- Respect EXIF GPS hemisphere refs (`GPSLatitudeRef`, `GPSLongitudeRef`) when importing photos so coordinates west of Greenwich or south of the equator keep the correct negative sign. ([GH-427](https://github.com/martin-ueding/geo-activity-playground/issues/427))
- Fix **Explorer First Visit coloring** for activities with missing timestamps: tiles now use the earliest available activity time, so untimed track points no longer make a later activity appear as the first visit. ([GH-428](https://github.com/martin-ueding/geo-activity-playground/issues/428))
- Skip **segment matching** for activities without a start timestamp so untimed routes are no longer checked against user-defined segments. ([GH-426](https://github.com/martin-ueding/geo-activity-playground/issues/426))
- Fix **Explorer Square Planner link crash** when no square could be computed yet by falling back to the Square Planner landing route and defaulting missing square coordinates there.
- Keep **day view tables and share pictures** usable on narrow screens by hiding low-priority table columns on small breakpoints and forcing share picture previews to stay within the viewport width. ([GH-226](https://github.com/martin-ueding/geo-activity-playground/issues/226))

## Version 1.26.0 — 2026-04-05

Added:

- Add **favorite-search heatmap cache**: heatmap tiles can now be cached per stored search query when that query is marked as favorite, in addition to the existing global (no-search) cache. ([GH-420](https://github.com/martin-ueding/geo-activity-playground/issues/420))
- Add configurable **heatmap cache size threshold** via `heatmap_cache_min_activities` (default: `5`): tiles are only cached when enough activities are present, and startup drops existing cache entries below the configured threshold.
- Add detailed **Strava checkout header debug logging** during import: log the raw parsed header as JSON, log whether EN/DE/unknown header handling was selected, and log the effective header JSON after normalization to help diagnose locale/header-mapping mismatches. ([GH-414](https://github.com/martin-ueding/geo-activity-playground/issues/414))
- Add per-day variants of the **bubble charts** (distance and elevation gain), where each bubble aggregates one day and links to the activity day overview page. ([GH-418](https://github.com/martin-ueding/geo-activity-playground/issues/418))

Changed:

- Move **heatmap tile cache storage** from filesystem (`Cache/Heatmap`) into the database, including automatic startup import of legacy filesystem cache and cleanup of imported files after successful migration.
- Organize the **bubble chart page** into nested Bootstrap tabs with two layers: Activities vs Daily, and Distance vs Elevation Gain.

Security:

- Require login for **data export** routes when an admin password is configured, preventing anonymous metadata/activity bulk exports. ([GH-419](https://github.com/martin-ueding/geo-activity-playground/issues/419))

## Version 1.25.0 — 2026-04-04

Added:

- Add **Strava archive ZIP upload** in Settings → Strava as an alternative onboarding path: upload a Strava export archive, extract it into `Strava Export`, and replace any existing checkout there. ([GH-249](https://github.com/martin-ueding/geo-activity-playground/issues/249))
- Add **distance-based clock-style progress markers** (start, quarter, half, three-quarter, end) on both the landing page map cards and activity detail map. These replace the old start and end markers.
- Add **aggregate map + totals** to Search as Map: filtered activities now show total distance, total elevation gain, total elapsed time, and a combined overview map (capped to 100 lines). ([GH-408](https://github.com/martin-ueding/geo-activity-playground/issues/408))
- Add **aggregate totals** to Search table view, mirroring Search as Map with filtered totals for activity count, distance, elevation gain, and elapsed time. ([GH-408](https://github.com/martin-ueding/geo-activity-playground/issues/408))
- Add Diataxis **explanation page** for the incremental explorer cluster algorithm, including hand-drawn step-by-step visuals.

Changed:

- Switch **activity map line coloring** (speed/elevation) to client-side rendering by shipping both metrics in the activity GeoJSON and recoloring in the browser without a page reload.
- Modernize **Linux/macOS installation docs** from `pipx` to `uv tool`, including `uv tool update-shell` for PATH setup, `uv` package-manager install commands where available, and Astral's official installer for Ubuntu/Debian.

Fixed:

- Count **new cluster tiles** by activation time in Year/Month Wrap (when a tile becomes a cluster tile), fixing edge cases where bridge activities merged clusters but the wrap still showed zero. ([GH-417](https://github.com/martin-ueding/geo-activity-playground/issues/417))
- Fix **Month Wrap crash** caused by shadowing the gettext translation function `_` with `calendar.monthrange`, which raised `TypeError: 'Day' object is not callable` on monthly wrap pages. ([GH-416](https://github.com/martin-ueding/geo-activity-playground/issues/416))
- Clarify **bubble chart semantics** by labeling it per-activity and adding helper text that each bubble is one activity. ([GH-418](https://github.com/martin-ueding/geo-activity-playground/issues/418))
- Keep **navbar menus above map preview controls** by adding app-level stacking rules so Firefox no longer renders Leaflet controls over dropdown menus. ([GH-415](https://github.com/martin-ueding/geo-activity-playground/issues/415))
- Improve **Strava checkout import diagnostics** by explicitly checking for the required `Activity ID` column and printing the full parsed header as JSON when it is missing, so users can paste actionable data into issue reports. ([GH-414](https://github.com/martin-ueding/geo-activity-playground/issues/414))
- Prevent activities from ending up with **NULL kind/equipment** by mapping edit-form “none” values to explicit `Unknown` entries and automatically migrating existing `NULL` values to `Unknown` during startup. ([GH-354](https://github.com/martin-ueding/geo-activity-playground/issues/354))
- Fix **search view toggle** so users can switch back from table view to Search as Map via a dedicated Map view link. ([GH-408](https://github.com/martin-ueding/geo-activity-playground/issues/408))

## Version 1.24.0 — 2026-04-03

Added:

- Add **historical explorer cluster views** with checkpointed cluster-history replay in SQLite, activity-level cluster delta overlays, and a time cutoff slider on the explorer page. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))
- Add per-tag **activity-name regex extraction** with optional destructive name cleanup, and a settings action to scan existing activities with tag extraction rules. ([GH-412](https://github.com/martin-ueding/geo-activity-playground/issues/412))
- Add **activity data repair** action into Settings → Technical Maintenance to reprocess all activities from raw time series data. ([GH-398](https://github.com/martin-ueding/geo-activity-playground/issues/398))
- Add flashy **Year & Month Wrap** pages with yearly/monthly activity summaries and progress highlights. ([GH-374](https://github.com/martin-ueding/geo-activity-playground/issues/374))
- Extract **activity name and kind from GPX track metadata** (`trk/name`, `trk/type`) during import. ([GH-339](https://github.com/martin-ueding/geo-activity-playground/issues/339))
- Add **local activity state wipe** action into Settings → Technical Maintenance to truncate activity-related data, clear local caches/time series/photos, and reset Strava sync progress while preserving equipment, kinds, and Strava API credentials. ([GH-355](https://github.com/martin-ueding/geo-activity-playground/issues/355))
- Add UI option to **re-match existing segments to activities**. This is useful when there is an update to the segment matching algorithm and one wants to try that. ([GH-413](https://github.com/martin-ueding/geo-activity-playground/issues/413))
- Add maintenance action to **refresh activity names from Strava** via paginated API calls and upstream ID matching, without a full re-import. ([GH-369](https://github.com/martin-ueding/geo-activity-playground/issues/369))
- Add **breadcrumbs to segment view**.

Fixed:

- Fix **explorer tile inconsistency** that came from inconsistent parallel data structures. ([GH-411](https://github.com/martin-ueding/geo-activity-playground/issues/411))
- Fix **segment matching** for cases where the activity is sparse. This might happen when the GPS tracker uses only a few samples or the speed is very high. ([GH-413](https://github.com/martin-ueding/geo-activity-playground/issues/413))
- Render **Mapterhorn hillshade** correctly in Leaflet by decoding Terrarium DEM tiles via `leaflet-relief` instead of showing raw Terrain RGB colors. ([GH-389](https://github.com/martin-ueding/geo-activity-playground/issues/389))
- Make the **square planner** always show the actual square planner tiles to fix it. ([GH-396](https://github.com/martin-ueding/geo-activity-playground/issues/396))
- Make **activity trimming and share picture rendering** robust against broken/empty tile coordinates to prevent crashes and recover from corrupted activity state. ([GH-398](https://github.com/martin-ueding/geo-activity-playground/issues/398))
- Mark **Strava GPX activities without latitude/longitude** as done so they are skipped on future imports instead of repeatedly failing and spamming logs. ([GH-380](https://github.com/martin-ueding/geo-activity-playground/issues/380))
- Fix **segment detail page crash** when a segment has no matches by handling empty segment match tables robustly. ([GH-394](https://github.com/martin-ueding/geo-activity-playground/issues/394))
- Fix **segment length computation**.
- Fix **heatmap tile rendering after activity deletion** by removing deleted activity IDs from tile state and skipping stale IDs during heatmap count generation. ([GH-392](https://github.com/martin-ueding/geo-activity-playground/issues/392))
- Skip activities with **fewer than two track points** during enrichment/import to avoid crashes on malformed single-point tracks. ([GH-406](https://github.com/martin-ueding/geo-activity-playground/issues/406))

## Version 1.23.0 — 2026-03-01

Added:

- Add **tag exclusion** as a filter criterion. ([GH-410](https://github.com/martin-ueding/geo-activity-playground/issues/410))
- Add search function with maps like on the start page. ([GH-408](https://github.com/martin-ueding/geo-activity-playground/issues/408))

Fixed:

- Fix time zone conversion for activities where this happens to be `NULL`. ([GH-405](https://github.com/martin-ueding/geo-activity-playground/issues/405))

## Version 1.22.1 — 2026-02-15

Fixed:

- Make **Strava checkout import** more robust by allowing different lengths headers. In the past, this has to breaking changes whenever Strava added a new column to their export. Some people had older checkouts around, these became broken as well. Instead of expecting a fixed number of columns, we just map the known German ones to English names. We don't need the additional columns, hence we don't need a translation for these either. ([GH-393](https://github.com/martin-ueding/geo-activity-playground/issues/393), [GH-403](https://github.com/martin-ueding/geo-activity-playground/issues/403))

## Version 1.22.0 — 2026-02-14

Added:

- Add **tile state reset** into Settings → Technical Maintenance.
- Add **heatmap reset** into Settings → Technical Maintenance.

## Version 1.21.1 — 2026-02-01

Fixed:

- Remove stray "1" when trying to trim the activity end. This would lead to further errors after an activity is trimmed.
- Compute metrics from trimmed time series. Also recompute after trim. ([GH-402](https://github.com/martin-ueding/geo-activity-playground/issues/402))
- When the trim bound field is empty, actually remove the trim bound.

## Version 1.21.0 — 2026-02-01

Added:

- Add **start and end markers** to each track in landing page view.
- Add **Mapterhorn** tiles. ([GH-389](https://github.com/martin-ueding/geo-activity-playground/issues/389))
- Add references to the similar projects **MyTourbook**, **Endurain** and **FitPub** to the documentation.
- Add reference to **CoMaps** to the documentation. ([GH-390](https://github.com/martin-ueding/geo-activity-playground/issues/390))

Changed:

- For some reason, there are errors in Pandas when the import happens in a separate thread. For the time being, I need to import new activities before you can interact with the server.

Fixed:

- Change **unit of heart rate** from Hz to 1/min. ([GH-399](https://github.com/martin-ueding/geo-activity-playground/issues/399))
- Recover from `AttributeError` that could happen during startup when the tile visits are corrupted.
- Unify Pandas datetime instances to nanosecond resolution if needed.([GH-400](https://github.com/martin-ueding/geo-activity-playground/issues/400))
- Do not crash when a historic search query references a now deleted activity kind.
- Fix **rotated text in Eddington plot** and custom plots. ([GH-388](https://github.com/martin-ueding/geo-activity-playground/issues/388))
- Separate segments in share picture.

Developers:

- ⚠️ Switch project management from Poetry to **uv**. If you are a user that install this package via `pip install`, `pipx install`, `uv tool install`, you don't need to change anything. If you are a developer, you will now need to use `uv run` instead of `poetry run`.
- Replace Black and Reorder-Python-Imports with **Ruff**, apply it to the codebase.
- Add instructions for Google **Gemini** such that a few things become easier.

## Version 1.20.0 — 2025-12-14

Added:

- Add Dutch localization. ([GH-383](https://github.com/martin-ueding/geo-activity-playground/discussions/383))
- Add language settings where you can override your browser preference. ([GH-386](https://github.com/martin-ueding/geo-activity-playground/issues/386))
- Mention tile hunting apps in documentation.
- Allow activity kinds to be replaced by other ones. This is useful when you have a bunch of activities with an older name or the Strava API gives you activity names that you don't like. ([GH-355](https://github.com/martin-ueding/geo-activity-playground/issues/355))

Fixed:

- Fix default overlay map for square planner.
- Ignore comment lines from CSV file to suppress import errors from these `#error#` activities. ([GH-380](https://github.com/martin-ueding/geo-activity-playground/issues/380))
- Less error messages for GPX files that don't have latitude/longitude data in them. ([GH-380](https://github.com/martin-ueding/geo-activity-playground/issues/380))

## Version 1.19.0 — 2025-12-06

Added:

- Add internationalization to prepare project for translation into different languages. ([GH-386](https://github.com/martin-ueding/geo-activity-playground/issues/386))
- Translate the project into German using Claude Opus with minor manual fixes. ([GH-386](https://github.com/martin-ueding/geo-activity-playground/issues/386))

Fixed:

- Fix typing import. ([GH-384](https://github.com/martin-ueding/geo-activity-playground/issues/384))

## Version 1.18.0 — 2025-12-05

Added:

- Delete button for segments. ([GH-236](https://github.com/martin-ueding/geo-activity-playground/issues/236))
- Boxplot to compare forward vs. backward on segments.

Fixed:

- Multiple passes through a segment will now be separated. This works if the distance is at least 100 m in between the passes. This distance is adjustable via the config option `segment_split_distance`. ([GH-236](https://github.com/martin-ueding/geo-activity-playground/issues/236))
- Fix name of “Bikerouter”. ([GH-381](https://github.com/martin-ueding/geo-activity-playground/issues/381))
- Fix a bad interaction between incremental explorer cluster and square computation and reordering of activities. ([GH-382](https://github.com/martin-ueding/geo-activity-playground/issues/382))

## Version 1.17.0 — 2025-11-30

Added:

- Add segments and a little statistics. Unfortunately they don't work yet when a single track contains the segment multiple times (on the way back, multiple laps). That needs to be extended in a future version.

## Version 1.16.0 — 2025-11-29

This is a release where I have tried out Cursor with Anthropic Claude Opus 4.5 for coding. It was primarily to get experience with it and see how useful the AI coding tools actually are.

Added:

- Persist layer selection in maps. ([GH-375](https://github.com/martin-ueding/geo-activity-playground/issues/375))
- Show all routes through a tile in a table. ([GH-241](https://github.com/martin-ueding/geo-activity-playground/issues/241))
- Add the cluster size to the cluster bookmark buttons. ([GH-365](https://github.com/martin-ueding/geo-activity-playground/issues/365))
- Show cluster bookmark buttons as active when selected until the user pans or zooms the map.

Changed:

- Make it more clear how the different Strava import mechanisms are to be used and differentiate the different guides from each other. ([GH-297](https://github.com/martin-ueding/geo-activity-playground/issues/297))
- Move the tile history data frame into the database. Migration is automatic.
- Refactor JavaScript code into ES Modules.
- Restructure the settings page.
- Adjust the explorer tile map to the vertical screen space. ([GH-365](https://github.com/martin-ueding/geo-activity-playground/issues/365))
- Explorer bookmark buttons now have an outline.

Fixed:

- The search query history is persisted in the database now (previously in the configuration file). It was broken, now it is fixed again.
- The Copernicus elevation data feature had been removed a while ago; there was some selector in the UI that still offered it. That is now removed as well. ([GH-377](https://github.com/martin-ueding/geo-activity-playground/issues/377))
- Improve speed of max cluster color strategy. Previously that used a list and O(n) lookup, now it uses a set with O(1) lookup that makes this as fast as any other color strategy. ([GH-376](https://github.com/martin-ueding/geo-activity-playground/issues/376))
- Clean up database connections on shutdown to fix the warning message.
- Detect `http://` or `https://` from reverse proxies when computing the explorer tile URLs to use with external services. ([GH-379](https://github.com/martin-ueding/geo-activity-playground/issues/379))

## Version 1.15.0 — 2025-11-22

Added:

- Group pictures also on activity view.

Changed:

- Scan for new Strava activities when using the "scan for new activities" option in the web UI. ([GH-350](https://github.com/martin-ueding/geo-activity-playground/issues/350))
- Update versions of dependencies.

## Version 1.14.0 — 2025-11-16

Added:

- Add reset buttons for the color strategy value settings page. ([GH-359](https://github.com/martin-ueding/geo-activity-playground/issues/359))
- Add blank tile style for sharing screenshots without giving away the actual location. ([GH-371](https://github.com/martin-ueding/geo-activity-playground/issues/371))
- Add explorer tile tooltip action to open square planner at selected tile. ([GH-373](https://github.com/martin-ueding/geo-activity-playground/issues/373))

Changed:

- Modify the colors in the map view of new explorer tiles per activity to make it more readable. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))
- Let square planner use server side rendering for improved performance.
- Render explorer map tooltip on server side.
- Display explorer map tooltip also on tiles that have not been explored yet.
- Load activity lines on main page as separate requests.

Fixed:

- Modification of color strategy values now has separate color and alpha value selectors in order to make it actually work. ([GH-359](https://github.com/martin-ueding/geo-activity-playground/issues/359))
- Check for NaN value in `Activity.average_speed_moving_kmh`. ([GH-363](https://github.com/martin-ueding/geo-activity-playground/issues/363)), ([GH-372](https://github.com/martin-ueding/geo-activity-playground/issues/372))

## Version 1.13.0 — 2025-11-03

Added:

- Add different tile layers also to square planner. ([GH-370](https://github.com/martin-ueding/geo-activity-playground/issues/370))
- Add activity line and other explorer tile layers to the map with newly explored tiles on the activity page. ([GH-366](https://github.com/martin-ueding/geo-activity-playground/issues/366))

Changed:

- When showing the explorer tiles, leave a little padding around the cluster. ([GH-368](https://github.com/martin-ueding/geo-activity-playground/issues/368))

## Version 1.12.2 — 2025-10-26

Fixed:

- Add alpha channel to color picker values that lack it to fix custom explorer tile schemes. ([GH-359](https://github.com/martin-ueding/geo-activity-playground/issues/359))

Changed:

- Move tile color link further down. ([GH-365](https://github.com/martin-ueding/geo-activity-playground/issues/365))

## Version 1.12.1 — 2025-10-25

Added:

- Support for Python 3.14.
- Added GitHub Action to build Docker image and publish it as `ghcr.io/martin-ueding/geo-activity-playground:latest`. ([GH-364](https://github.com/martin-ueding/geo-activity-playground/issues/364))

Removed:

- Support for Python 3.10 and 3.11. You will need at least Python 3.12 now.

Fixed:

- Fix division by zero issue for activities with only two points. ([GH-363](https://github.com/martin-ueding/geo-activity-playground/issues/363))
- Fix download of binary activity files. ([GH-356](https://github.com/martin-ueding/geo-activity-playground/issues/356))

## Version 1.12.0 — 2025-10-20

Added:

- Add delete feature for cluster bookmarks. ([GH-362](https://github.com/martin-ueding/geo-activity-playground/issues/362))
- Add max cluster as a row in the cluster bookmark table. ([GH-357](https://github.com/martin-ueding/geo-activity-playground/issues/357))
- Add settings page to change cluster colors. ([GH-359](https://github.com/martin-ueding/geo-activity-playground/issues/359))

Fixed:

- Only show bookmark URL when it is defined, give an error message otherwise. ([GH-361](https://github.com/martin-ueding/geo-activity-playground/issues/361))
- Fix layer name. ([GH-352](https://github.com/martin-ueding/geo-activity-playground/issues/000)), ([GH-360](https://github.com/martin-ueding/geo-activity-playground/issues/360))

## Version 1.11.0 — 2025-10-13

Added:

- Show table with relative cluster sizes for all bookmarked clusters. ([GH-357](https://github.com/martin-ueding/geo-activity-playground/issues/357))

## Version 1.10.0 — 2025-10-12

Added:

- Clusters can be bookmarked in order to allow explorer tile fun on vacation or after a move. ([GH-357](https://github.com/martin-ueding/geo-activity-playground/issues/357))

## Version 1.9.4 — 2025-09-13

Changed:

- File hashes (SHA-256) of activity files will be stored in the database. Activity files with a different path but the same hash will not be imported again. This serves as a deduplication mechanism and also allows for moving activity files after import. This does not deduplicate existing activities. ([GH-330](https://github.com/martin-ueding/geo-activity-playground/issues/330))

Fixed:

- Make parsing of German Strava CSV header more robust against the addition of new fields. ([GH-348](https://github.com/martin-ueding/geo-activity-playground/issues/348))
- Cope with renames of the custom plot builder fields. ([GH-346](https://github.com/martin-ueding/geo-activity-playground/issues/346))

## Version 1.9.3 — 2025-08-24

Changed:

- Filename of export ZIP archive has a more meaningful name. ([GH-344](https://github.com/martin-ueding/geo-activity-playground/issues/344))
- Make time series column titles all title case.

Fixed:

- Accept floating point numbers as heart rate in GPX files. ([GH-342](https://github.com/martin-ueding/geo-activity-playground/issues/342))
- Fix documentation about `--strava-begin` parameter. ([GH-343](https://github.com/martin-ueding/geo-activity-playground/issues/343))
- Specify UTC timezone as uppercase. ([GH-340](https://github.com/martin-ueding/geo-activity-playground/issues/340))

## Version 1.9.2 — 2025-08-11

Fixed:

- Also filter out zero speed values, which can only come from errors. ([GH-333](https://github.com/martin-ueding/geo-activity-playground/issues/333))
- Cope with GPX files that have points but none with latitude/longitude information. ([GH-334](https://github.com/martin-ueding/geo-activity-playground/issues/334))

## Version 1.9.1 — 2025-08-05

Fixed:

- Compute Eddington number using local time zone. ([GH-336](https://github.com/martin-ueding/geo-activity-playground/issues/336))
- Show local time in search table.
- Use local time for statistics and plots. ([GH-323](https://github.com/martin-ueding/geo-activity-playground/issues/323))
- Accept negative latitude or longitude, fixes explorer tile pop-up for southern and western hemispheres. ([GH-335](https://github.com/martin-ueding/geo-activity-playground/issues/335))

## Version 1.9.0 — 2025-07-21

Added:

- Add a bit more logging for Strava API import. ([GH-329](https://github.com/martin-ueding/geo-activity-playground/issues/329))
- Extract heart rate and cadence from Garmin GPX files. ([GH-327](https://github.com/martin-ueding/geo-activity-playground/issues/327))
- Allow to upload multiple activities at the same time. ([GH-332](https://github.com/martin-ueding/geo-activity-playground/issues/332))

Fixed:

- Add another time zone localization. ([GH-331](https://github.com/martin-ueding/geo-activity-playground/issues/331))
- Remove speed spikes that stem from data points with the same time stamp. ([GH-328](https://github.com/martin-ueding/geo-activity-playground/issues/328)), ([GH-333](https://github.com/martin-ueding/geo-activity-playground/issues/333))

## Version 1.8.3 — 2025-07-15

Fixed:

- Use database to see whether Strava activities were already imported. ([GH-321](https://github.com/martin-ueding/geo-activity-playground/issues/321))

## Version 1.8.2 — 2025-07-15

Fixed:

- Rename `Activity.start_local` to `Activity.start_utc` like it should have been named from the beginning. ([GH-325](https://github.com/martin-ueding/geo-activity-playground/issues/325))

## Version 1.8.1 — 2025-07-15

Fixed:

- Check whether `first_visit` and `last_visit` are `None` before checking the time zone. ([GH-309](https://github.com/martin-ueding/geo-activity-playground/issues/309))

## Version 1.8.0 — 2025-07-13

This release should have been a patch release (1.7.2), unfortunately I realized this too late. Removing or yanking a release causes more trouble than it is worth.

Changed:

- Update documentation for Strava to include the `--strava-begin` and `--strava-end` command line options. ([GH-296](https://github.com/martin-ueding/geo-activity-playground/issues/296))

Fixed:

- Convert tile visit times to UTC if needed. ([GH-309](https://github.com/martin-ueding/geo-activity-playground/issues/309))

## Version 1.7.1 — 2025-07-13

Fixed:

- Before importing activities via the Strava API, make sure that they don't already exist. ([GH-296](https://github.com/martin-ueding/geo-activity-playground/issues/296))

## Version 1.7.0 — 2025-07-13

Added:

- Add `--strava-begin` and `--strava-end` command line options. ([GH-296](https://github.com/martin-ueding/geo-activity-playground/issues/296))
- Add more debug output for timezone handling in tile history. ([GH-309](https://github.com/martin-ueding/geo-activity-playground/issues/309))

Changed:

- Remove duplicate queries to all activities, should speed up summary statistics, search and hall of fame.

Fixed:

- Rotate photos according to their EXIF rotation tag. ([GH-322](https://github.com/martin-ueding/geo-activity-playground/issues/322))
- Use local time zone for statistics. ([GH-323](https://github.com/martin-ueding/geo-activity-playground/issues/323))
- Make tile history consistency check more robust against routes.
- Attempt to unpack FIT tuples to handle enhanced speed and elevation. ([GH-299](https://github.com/martin-ueding/geo-activity-playground/issues/299))
- Work around bytes in calories field. ([GH-307](https://github.com/martin-ueding/geo-activity-playground/issues/307))
- Make tile visit consistency robust against deleted activities.

## Version 1.6.0 — 2025-07-13

Added:

- Bring back the progress bar for activity import.
- Print the path of the imported activity in the Strava checkout importer.
- Add some buttons to the trim feature overlay to make it easier to use. ([GH-234](https://github.com/martin-ueding/geo-activity-playground/issues/234))
- Add [Wanderer](https://wanderer.to/) to the list of related projects.
- Add documentation about digital elevation models and their problems.

Fixed:

- Fix photo date extraction by using `strptime` again. ([GH-304](https://github.com/martin-ueding/geo-activity-playground/issues/304))
- Replace `api.geotimezone.com` with the `timezonefinder` such that finding the time zone from coordinates doesn't need an external service. That service was unavailable due to a TLS certificate expiry and caused disruption. ([GH-319](https://github.com/martin-ueding/geo-activity-playground/issues/319))
- Ensure that time series are localized to UTC before extracting tile visits. ([GH-309](https://github.com/martin-ueding/geo-activity-playground/issues/309))
- If the FIT field `enhanced_speed` is a tuple, it is just ignored now. ([GH-299](https://github.com/martin-ueding/geo-activity-playground/issues/299))

## Version 1.5.2 — 2025-07-12

Fixed:

- Fixed broken explorer tiles when zooming in a lot. That was broken again.

## Version 1.5.1 — 2025-07-12

Fixed:

- Catch `TypeError` as well as `ValueError`. ([GH-307](https://github.com/martin-ueding/geo-activity-playground/issues/307))

## Version 1.5.0 — 2025-07-12

Added:

- Add explorer tile color strategy for missing tiles.
- List tile URLs on explorer page. ([GH-245](https://github.com/martin-ueding/geo-activity-playground/issues/245))

Changed:

- Use 255 instead of 256 as a denominator for colors. Shouldn't make any noticeable difference, though.

Fixed:

- Use UTC time for photo upload. ([GH-304](https://github.com/martin-ueding/geo-activity-playground/issues/304))
- Catch more exceptions during GPX import. ([GH-301](https://github.com/martin-ueding/geo-activity-playground/issues/301))

## Version 1.4.1 — 2025-07-11

Fixed:

- Fixed broken explorer tiles when zooming in a lot.

## Version 1.4.0 — 2025-07-11

Added:

- Show Python version in the footer.
- Add message about importer thread being done.
- Add `inspect-photo` entrypoint for debugging.
- Add some debug output when `idxmax` cannot be taken. ([GH-307](https://github.com/martin-ueding/geo-activity-playground/issues/307))

Changed:

- Explorer tiles are rendered as overlay, this makes the tiles use as overlays elsewhere. ([GH-245](https://github.com/martin-ueding/geo-activity-playground/issues/245))
- Heatmap is rendered as overlay, can be used externally as well.

Fixed:

- Fix enabling new zoom level for explorer.
- Recompute cluster and square evolution if chronological order gets broken. ([GH-313](https://github.com/martin-ueding/geo-activity-playground/issues/313))
- Ignore activities with errors in the Strava checkout importer. ([GH-301](https://github.com/martin-ueding/geo-activity-playground/issues/301))
- Automatically reset tile history when it doesn't have time zones yet. ([GH-309](https://github.com/martin-ueding/geo-activity-playground/issues/309))
- Take EXIF time zone into account when importing images. ([GH-304](https://github.com/martin-ueding/geo-activity-playground/issues/304))
- Fix "first visit" explorer tile color strategy in presence of routes.

## Version 1.3.2 — 2025-07-11

Added:

- Support Python 3.10 again.

Removed:

- Disable Copernicus DEM because the dependencies have caused conflicts, restrict to Python ≥ 3.11 and the value proposition is questionable.

## Version 1.3.1 — 2025-07-10

Added:

- Add debug output in case of weird FIT file import issues. ([GH-301](https://github.com/martin-ueding/geo-activity-playground/issues/301))

Changed:

- Run explorer tile evolution directly when importing such that one can use all features right after importing the first activity.
- Use URL encode to safely encode the activity names to file paths in the Strava checkout converter. ([GH-298](https://github.com/martin-ueding/geo-activity-playground/issues/298))

Fixed:

- New activities get a UUID assigned and saved. ([GH-310](https://github.com/martin-ueding/geo-activity-playground/issues/310))
- Fix module import on Strava import. ([GH-306](https://github.com/martin-ueding/geo-activity-playground/issues/306))
- Make date optional in activity show such that routes can be displayed. ([GH-311](https://github.com/martin-ueding/geo-activity-playground/issues/311))
- Pin `tifffile` version to exactly 2025.5.10. ([GH-308](https://github.com/martin-ueding/geo-activity-playground/issues/308))
- Skip files without suffixes such that stray files don't halt the process. ([GH-301](https://github.com/martin-ueding/geo-activity-playground/issues/301))

## Version 1.3.0 — 2025-07-07

Added:

- Obtain elevation data from [Copernicus Digital Elevation Model](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) (DEM). This will be used as a fall-back in case there is no recorded data. The DEM model files are downloaded anonymously from Amazon AWS in tiles of 1° latitude/longitude (covering an area with roughly 100 km side length). Unfortunately the data has its own accuracy problem, hence it is not used instead of measured data yet.
- Query external API for time zone at given coordinates such that times can be shown in the local time zone of the activity. ([GH-303](https://github.com/martin-ueding/geo-activity-playground/issues/303))
- Added a time zone fixer tool which allows to reinterpret the times of already imported activities. ([GH-158](https://github.com/martin-ueding/geo-activity-playground/issues/158))

Changed:

- Move importing into separate thread to speed-up startup. Importing then runs in the background.
- Import new activities with less steps, get rid of intermediate parsed representations.
- After every imported activity, run the whole processing. This means that one can directly use heatmap and cluster while more activities are importing. ([GH-300](https://github.com/martin-ueding/geo-activity-playground/issues/300))
- Store times as UTC again. They are displayed in the local time zone of the activity in most places. In plots they are shown in the browser time zone for the time being. The search table has them in UTC.
- Store activity time series with a UUID filename. This makes importing activities robust against crashes or shutdowns of the webserver.

Fixed:

- During a development version, there was an issue with the Strava API. That's fixed. ([GH-305](https://github.com/martin-ueding/geo-activity-playground/issues/305))

Removed:

- ⚠️ Support for Python 3.10 is now dropped, you need at least Python 3.11.

## Version 1.2.0 — 2025-06-20

Added:

- Support to upload multiple photos at once. ([GH-293](https://github.com/martin-ueding/geo-activity-playground/issues/293))
- Add config UI to change map tile source. ([GH-194](https://github.com/martin-ueding/geo-activity-playground/issues/194))

Changed:

- Use consistent emoji string to describe activities on landing page and hall of fame.

Fixed:

- Fix error when search results are empty.
- Fix calls to `vega_direct` on equipment page.
- Fix rounding issue on hall of fame. ([GH-292](https://github.com/martin-ueding/geo-activity-playground/issues/292))

## Version 1.1.0 — 2025-06-17

Added:

- The plot builder now supports grouping on top of the previous features.
- Add an edit button to custom plots on the summary statistics page.
- Bring back the colorful cluster coloring mode and make that the default.
- Expose default cluster coloring mode via `config.json` option `cluster_color_strategy`, web UI settings menu might follow later.

Changed:

- The plots on the summary page have been re-done. They are now all available not only for distance and elevation gain, but also for elapsed and moving time, energy (calories) and steps.
- Move "Hall of Fame" into separate page.
- The files in `/static` are organized a little better, no change for the user.
- Use tabs on the entry page to organize plots for distance and elevation gain.
- Add breadcrumbs to plot builder edit page.

Fixed:

- Fix summary page when routes are present. ([GH-282](https://github.com/martin-ueding/geo-activity-playground/issues/282))
- Fix opacity in parametric plots.
- Fix download of explored or missing tiles from the explorer tile view.

## Version 1.0.0 — 2025-06-14

Added:

- Add export feature for activities and metadata. ([GH-246](https://github.com/martin-ueding/geo-activity-playground/issues/246))
- Add tooltip to server-side explorer tiles. ([GH-243](https://github.com/martin-ueding/geo-activity-playground/issues/243))
- Add developer documentation about Alembic migrations.
- Write a bit more about the acknowledgments.

Changed:

- Make “fast explorer tile mode” much prettier, mark cluster and square.
- Update quad tree picture with a less intrusive watermark.

Removed:

- Old explorer mode with client-side rendering is now deprecated as the server-side mode has the same features. ([GH-243](https://github.com/martin-ueding/geo-activity-playground/issues/243))

Fixed:

- Uploading an activity with a filename that already exists gives an error message. Before it would overwrite the source activity file but not scan it again. ([GH-289](https://github.com/martin-ueding/geo-activity-playground/issues/289))
- Fix search in cases that only routes (and no tracks) could be found.
- Fix “date before” filter. This was broken due to a mixed-up comparison and effectively acted as a second “date after” filter. ([GH-290](https://github.com/martin-ueding/geo-activity-playground/issues/290))
- Add a proper redirect on login such that one directly gets back to the page that one wanted to access.

## Version 0.45.0 — 2025-06-08

Added:

- Add config option `reliable_elevation_measurements` (defaulting to true) that allows hiding the elevation gain data if the user knows that their measurement of elevation data is unreliable.

Fixed:

- Saving privacy zones now works again. ([GH-287](https://github.com/martin-ueding/geo-activity-playground/issues/287))
- Fix redirect after uploading a new activity. ([GH-286](https://github.com/martin-ueding/geo-activity-playground/issues/286))
- Fix filter application to heatmap. ([GH-285](https://github.com/martin-ueding/geo-activity-playground/issues/285))
- Attempt to fix equipment and summary page when activities without date are present. ([GH-282](https://github.com/martin-ueding/geo-activity-playground/issues/282))
- Set unknown equipment in Strava Checkout import to “Unknown”. ([GH-275](https://github.com/martin-ueding/geo-activity-playground/issues/275))
- Fix Eddington number computation. ([GH-279](https://github.com/martin-ueding/geo-activity-playground/issues/279))

## Version 0.44.0 — 2025-05-24

Added:

- Add delete button for activities (with an “Are you sure?” confirmation). ([GH-278](https://github.com/martin-ueding/geo-activity-playground/issues/278))
- Add user defined colors for activity tags. ([GH-276](https://github.com/martin-ueding/geo-activity-playground/issues/276))
- Add download of original file (after login). ([GH-271](https://github.com/martin-ueding/geo-activity-playground/issues/271))

Fixed:

- Fix change of track segmentation threshold. ([GH-273](https://github.com/martin-ueding/geo-activity-playground/issues/273))

## Version 0.43.3 — 2025-05-15

Fixed:

- Fix adding of new equipment. ([GH-272](https://github.com/martin-ueding/geo-activity-playground/issues/272))
- Fix adding of new activity kind. ([GH-270](https://github.com/martin-ueding/geo-activity-playground/issues/270))
- Gracefully handle case when no activity kinds are considered for achievements but no prior tiles have been extracted. ([GH-274](https://github.com/martin-ueding/geo-activity-playground/issues/274))

## Version 0.43.2 — 2025-05-06

Fixed:

- Allow POST request to `/settings/admin-password`. ([GH-269](https://github.com/martin-ueding/geo-activity-playground/issues/269))

## Version 0.43.1 — 2025-05-06

Fixed:

- Handle NaT (not a time) values gracefully. ([GH-268](https://github.com/martin-ueding/geo-activity-playground/issues/268))
- Make entry page robust against routes without a start.
- Make search page robust against routes without time information.
- Make activity page robust against missing tiles. ([GH-261](https://github.com/martin-ueding/geo-activity-playground/issues/261))
- Make activity page robust against routes. ([GH-266](https://github.com/martin-ueding/geo-activity-playground/issues/266))
- Enforce that at least one activity kind is considered for achievements. ([GH-261](https://github.com/martin-ueding/geo-activity-playground/issues/261))

## Version 0.43.0 — 2025-04-27

Added:

- Add photo upload that matches photos automatically to activities. Photos are shown on the activity page and also on the map for each activity. There is a global map with all photos. ([GH-247](https://github.com/martin-ueding/geo-activity-playground/issues/247))
- Add tag filter to search form. ([GH-242](https://github.com/martin-ueding/geo-activity-playground/issues/242))
- Mention CubeTrek on page with similar projects.

Changed:

- The search queries work directly against the database.
- Remove some redundant metadata from the activity overview.

Fixed:

- Filter not-a-time dates when importing into the database. ([GH-266](https://github.com/martin-ueding/geo-activity-playground/issues/266))

Removed:

- Search history is broken for now.

## Version 0.42.0 — 2025-04-26

Added:

- Add page to documentation about similar projects.
- Add more detailed error message when activity import failed. ([GH-266](https://github.com/martin-ueding/geo-activity-playground/issues/266))
- Allow setting tags for activities. There is a separate tag manager in the settings panel. Search is still missing. ([GH-242](https://github.com/martin-ueding/geo-activity-playground/issues/242))
- Add search filter for activity distance. ([GH-267](https://github.com/martin-ueding/geo-activity-playground/issues/267))

Fixed:

- Iterate over activities in temporal order. This could have lead to screwed up explorer tile history. Delete `Cache/tile-state-2.pickle` and `Cache/work-tracker-tile-state.pickle` to regenerate that part as needed.
- Try to be more robust with NaN values when importing activities. ([GH-266](https://github.com/martin-ueding/geo-activity-playground/issues/266))
- Fix database directory when using a relative basedir. ([GH-256](https://github.com/martin-ueding/geo-activity-playground/issues/256))

Removed:

- Remove dict based access to `Activity` class.

## Version 0.41.0 — 2025-04-20

Added:

- Add "elevation Eddington number" page, which shows an Eddington number but with elevation instead of distance. ([GH-254](https://github.com/martin-ueding/geo-activity-playground/issues/254))
- In the activity view, there is a map with a colored track line. The coloring was based only on speed, now it can also show elevation. ([GH-254](https://github.com/martin-ueding/geo-activity-playground/issues/254))
- On the landing page there is a plot with the elevation gain in the past weeks. ([GH-254](https://github.com/martin-ueding/geo-activity-playground/issues/254))
- Add a fast server-side rendering mode for explorer tiles. This is much faster with arbitrary many explored tiles, it just doesn't show nice metadata yet. This can also be used as a tile source for external planning tools. ([GH-243](https://github.com/martin-ueding/geo-activity-playground/issues/243))
- Add data model for tags, though no user interface yet.

Changed:

- Use database to populate entry page.
- Make explorer tile page load much faster.

Fixed:

- Fix startup without activities. ([GH-263](https://github.com/martin-ueding/geo-activity-playground/issues/263))

## Version 0.40.1 — 2025-04-18

Fixed:

- Fix moving time for activities with zero elapsed time or moving time. ([GH-260](https://github.com/martin-ueding/geo-activity-playground/issues/260))
- Handle `/` in activity name when converting from Strava. ([GH-259](https://github.com/martin-ueding/geo-activity-playground/issues/259))

Removed:

- Remove “commute” concept from Strava converter. ([GH-259](https://github.com/martin-ueding/geo-activity-playground/issues/259))

## Version 0.40.0 — 2025-04-18

Added:

- Add a plot builder. ([GH-258](https://github.com/martin-ueding/geo-activity-playground/issues/258))

Changed:

- Rename “altitude” to “elevation”. _Altitude_ describes the height between ground and something in the sky, _elevation_ describes the hight of a point of earth with respect to sea level. Hence for our outdoor activities, “elevation” is more fitting. ([GH-253](https://github.com/martin-ueding/geo-activity-playground/issues/253))

Fixed:

- Use `pathlib` to construct database path correctly on Windows. ([GH-256](https://github.com/martin-ueding/geo-activity-playground/issues/256))
- Try to support German localization in Strava conversion. ([GH-259](https://github.com/martin-ueding/geo-activity-playground/issues/259))
- Fix moving time for activities without duration. ([GH-260](https://github.com/martin-ueding/geo-activity-playground/issues/260))

## Version 0.39.1 — 2025-04-17

Fixed:

- Fix import of activities into database. ([GH-257](https://github.com/martin-ueding/geo-activity-playground/issues/257))

## Version 0.39.0 — 2025-04-15

Added:

- Add trim feature for activities, although the user interface is quite basic at the moment. ([GH-234](https://github.com/martin-ueding/geo-activity-playground/issues/234))
- Add a plot for monthly equipment usage. ([GH-251](https://github.com/martin-ueding/geo-activity-playground/issues/251))
- Add bubble chart with activities. ([GH-252](https://github.com/martin-ueding/geo-activity-playground/issues/252))
- Add installation instructions for macOS. ([GH-235](https://github.com/martin-ueding/geo-activity-playground/issues/235))
- Add link to changelog from the version string. ([GH-244](https://github.com/martin-ueding/geo-activity-playground/issues/244))
- Add documentation for noisy elevation gain.
- README file now contains much more content. ([GH-250](https://github.com/martin-ueding/geo-activity-playground/issues/250))
- Add bookmark function for the square planner. ([GH-210](https://github.com/martin-ueding/geo-activity-playground/issues/210))

Changed:

- ⚠️ The program now stores actual state in the directory and not merely caches the parsed data. This means that one can make changes to the data within the web interface and that will be stored in the database and not in the original files. This is a change in scope of the program so far, which has been only a mere viewer. Data is now stored in a database (SQLite) instead of a Parquet file. Deleting the `Cache` directory will not result in data loss, but deleting `database.sqlite` will.
- Make all tables responsive. ([GH-233](https://github.com/martin-ueding/geo-activity-playground/issues/233))
- Suggest to upgrade with `--pip-args "--upgrade-strategy eager"` to get the latest versions of dependencies as well.
- Display activities from the past 30 days on the landing page, grouped by day.
- Only show relevant data on the activity page.
- The split between controllers and blueprints is removed, making the code less complex at the cost of not separating code from the web framework. ([GH-214](https://github.com/martin-ueding/geo-activity-playground/issues/214))
- Settings pages for equipment offsets and activity kinds to consider for achievements have been converted into management pages for equipments and activity kinds.

Removed:

- Deleting an activity file from the `Activities` directory will not remove them from the database any more.
- Remove “commute” property as it is unclear what that even means and what to do with that.
- Remove current activity kind renaming functionality. Will be replaced by something acting on the database later.

Fixed:

- Make arrows in square planner look consistent on Windows. ([GH-237](https://github.com/martin-ueding/geo-activity-playground/issues/237))

## Version 0.38.2 — 2025-03-29

Added:

- Add tooltips to all charts and add a sensible amount of decimal places. ([GH-231](https://github.com/martin-ueding/geo-activity-playground/issues/231))

Changed:

- ⚠️ `master` is renamed to `main`.
- Format changelog according to [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
- Restructure the documentation such that it hopefully is more inviting for new users.
- Share picture now scales with viewport. ([GH-232](https://github.com/martin-ueding/geo-activity-playground/issues/232))
- Activity details and map go below each other on small viewports. ([GH-232](https://github.com/martin-ueding/geo-activity-playground/issues/232))

Removed:

- Remove documentation of individual features as it is hard to maintain and doesn't seem to bring much value. With the web interface it is better to invest into usability or inline explanation instead.

## Version 0.38.1 — 2025-03-16

Fixed:

- Do not fail if elevation gain is missing. ([GH-227](https://github.com/martin-ueding/geo-activity-playground/issues/227))
- Update pyarrow dependency from 18 to 19 to help with dependency issues.

## Version 0.38.0 — 2025-01-26

Added:

- Show history of recent filters.
- Allow saving filters as favorites.
- Add average speed to various views. ([GH-192](https://github.com/martin-ueding/geo-activity-playground/issues/192))
- Add elevation gain extraction. Be aware that this is very noisy for most GPS devices as they lack a barometer. ([GH-199](https://github.com/martin-ueding/geo-activity-playground/issues/199))
- "Hall of Fame" includes additional nominations per equipment used.
- Add Eddington number with activities from just single years. ([GH-195](https://github.com/martin-ueding/geo-activity-playground/issues/195))
- Add time evolution of Eddington number. ([GH-195](https://github.com/martin-ueding/geo-activity-playground/issues/195))
- Add Eddington number but grouped by weeks instead of days. ([GH-195](https://github.com/martin-ueding/geo-activity-playground/issues/195))

Fixed:

- Sort activities by date descending in the search view. ([GH-225](https://github.com/martin-ueding/geo-activity-playground/issues/225))
- Replace empty strings in kind and equipment with literal "Unknown". ([GH-224](https://github.com/martin-ueding/geo-activity-playground/issues/224))
- Remove duplicate legend for day overview. ([GH-223](https://github.com/martin-ueding/geo-activity-playground/issues/223))
- Add authentication to enablement of additional zoom levels. ([GH-222](https://github.com/martin-ueding/geo-activity-playground/issues/222))
- Sort equipment details by last use.
- Make Eddington plots only zoomable in one axis.
- Add uniform kind scale to equipment usage plots.

## Version 0.37.0 — 2025-01-18

Added:

- Add unified activity filter for activity overview, heatmap, Eddington number, summary statistics. ([GH-215](https://github.com/martin-ueding/geo-activity-playground/issues/215))

Fixed:

- Fix Docker build with Poetry 2.0. ([GH-218](https://github.com/martin-ueding/geo-activity-playground/issues/218))
- Fix equipment summary when routes are present. ([GH-219](https://github.com/martin-ueding/geo-activity-playground/issues/219))

## Version 0.36.2 — 2025-01-10

Fixed:

- Try to fix search view for routes without time information. ([GH-217](https://github.com/martin-ueding/geo-activity-playground/issues/217))

## Version 0.36.1 — 2025-01-06

Fixed:

- Remove integrity from assets. ([GH-216](https://github.com/martin-ueding/geo-activity-playground/issues/216))

## Version 0.36.0 — 2025-01-04

Added:

- Add date filter to heatmap. ([GH-212](https://github.com/martin-ueding/geo-activity-playground/issues/212))
- Add square planner to navigation. ([GH-209](https://github.com/martin-ueding/geo-activity-playground/issues/209))

Changed:

- Clip speed coloring with IQR to remove outliers. ([GH-211](https://github.com/martin-ueding/geo-activity-playground/issues/211))
- Remove multiprocessing for parsing activities due to warnings about multithreading. This unfortunately slows down initial processing. ([GH-206](https://github.com/martin-ueding/geo-activity-playground/issues/206))
- Start to simplify the controller structure. ([GH-214](https://github.com/martin-ueding/geo-activity-playground/issues/214))
- Encode kinds via integers in heatmap to protect it against weird kind names containing control symbols. ([GH-213](https://github.com/martin-ueding/geo-activity-playground/issues/213))

## Version 0.35.1 — 2025-01-03

Changed:

- Do some internal changes to the map background generation for share pictures.
- Do some refactoring in the web code.

Fixed:

- Support activity files with uppercase suffix. ([GH-208](https://github.com/martin-ueding/geo-activity-playground/issues/208))

## Version 0.35.0 — 2025-01-01

Added:

- Add button to explorer tile map to remove map background.

## Version 0.34.2 — 2024-12-31

Changed:

- Host another JavaScript asset locally.

## Version 0.34.1 — 2024-12-30

Changed:

- Host all assets locally to avoid using CDNs.

## Version 0.34.0 — 2024-12-21

Added:

- Add a share picture per day. ([GH-157](https://github.com/martin-ueding/geo-activity-playground/issues/157))

Fixed:

- Enforce UTF-8 encoding when reading the `activities.csv` from the Strava export. ([GH-197](https://github.com/martin-ueding/geo-activity-playground/issues/197))
- Make CSV header parsing a bit more robust. ([GH-197](https://github.com/martin-ueding/geo-activity-playground/issues/197))
- Correct label for equipment "kinds" plot. ([GH-201](https://github.com/martin-ueding/geo-activity-playground/issues/201))
- Fix documentation, remove `--skip-strava` and replace it with `--skip-reload`. ([GH-203](https://github.com/martin-ueding/geo-activity-playground/issues/203))
- Fix mismatch between ISO week and regular year. ([GH-205](https://github.com/martin-ueding/geo-activity-playground/issues/205))

## Version 0.33.4 — 2024-12-07

Added:

- Add compatibility for Python 3.13.

## Version 0.33.3 — 2024-11-24

Fixed:

- Fix startup without any activities. ([GH-200](https://github.com/martin-ueding/geo-activity-playground/issues/200))
- Fix upload when there is no `Activities` directory.

## Version 0.33.2 — 2024-11-17

Fixed:

- Fix explorer map. The problem was that VS Code auto-formatted the embedded JavaScript and created syntax errors. ([GH-198](https://github.com/martin-ueding/geo-activity-playground/issues/198))

## Version 0.33.1 — 2024-11-16

Fixed:

- Fix little bug with `_meta`. ([GH-156](https://github.com/martin-ueding/geo-activity-playground/issues/156))

## Version 0.33.0 — 2024-11-14

Added:

- Make heatmap colormap configurable via web UI.
- Make tile map URL configurable via configuration file. ([GH-196](https://github.com/martin-ueding/geo-activity-playground/issues/196))

Changed:

- Make daily pulse plot per year in tabs.

## Version 0.32.0 — 2024-11-12

Added:

- Add config option `ignore_suffixes` which can be set to something like `[".kml"]` to ignore certain file types. ([GH-173](https://github.com/martin-ueding/geo-activity-playground/issues/173))

Changed:

- Include all activities in the summary, even those which are not to be considered for achievements.
- Make share picture always the same size independent of the content.

Removed:

- Remove debug print.

## Version 0.31.0 — 2024-11-01

Added:

- Add metadata editing functionality with override files. ([GH-156](https://github.com/martin-ueding/geo-activity-playground/issues/156))

Changed:

- Make date and time formats better to read.

Fixed:

- Fix heatmap tile cache expiry in cases where the activity kind has changed. ([GH-189](https://github.com/martin-ueding/geo-activity-playground/issues/189))

## Version 0.30.0 — 2024-10-25

Added:

- Add new search functionality that also serves as an overview over all activities. ([GH-174](https://github.com/martin-ueding/geo-activity-playground/issues/174))
- Make track segmentation configurable with a configuration setting. ([GH-162](https://github.com/martin-ueding/geo-activity-playground/issues/162))
- Remove `root=` prefix in activity kind when importing from Strava. ([GH-188](https://github.com/martin-ueding/geo-activity-playground/issues/188))
- Visualize cadence on the activity page.
- Add option to rename activity kinds. ([GH-188](https://github.com/martin-ueding/geo-activity-playground/issues/188))

Changed:

- Update favicon to new logo. ([GH-187](https://github.com/martin-ueding/geo-activity-playground/issues/187))
- Clicking on table headers will sort the tables now. ([GH-168](https://github.com/martin-ueding/geo-activity-playground/issues/168))

## Version 0.29.2 — 2024-10-14

Added:

- Mention Organic Maps. ([GH-175](https://github.com/martin-ueding/geo-activity-playground/issues/175))

Changed:

- Documentation improvements by [beautiful-orca](https://github.com/beautiful-orca): [GH-180](https://github.com/martin-ueding/geo-activity-playground/pull/180), [GH-181](https://github.com/martin-ueding/geo-activity-playground/pull/181), [GH-182](https://github.com/martin-ueding/geo-activity-playground/pull/182), [GH-183](https://github.com/martin-ueding/geo-activity-playground/pull/183), [GH-185](https://github.com/martin-ueding/geo-activity-playground/pull/185)
- Use Python 3.12 in Docker. ([GH-184](https://github.com/martin-ueding/geo-activity-playground/issues/184))

Fixed:

- Fix display of number of new tiles in activity view. ([GH-178](https://github.com/martin-ueding/geo-activity-playground/issues/178))
- Fix distance from new `stravalib` version. ([GH-177](https://github.com/martin-ueding/geo-activity-playground/issues/177))
- Work around Pandas deprecation message. ([GH-179](https://github.com/martin-ueding/geo-activity-playground/issues/179))
- Do not modify filename on upload any more. ([GH-176](https://github.com/martin-ueding/geo-activity-playground/issues/176))

## Version 0.29.1 — 2024-10-03

Fixed:

- Fix explorer tile export. ([GH-167](https://github.com/martin-ueding/geo-activity-playground/issues/167))
- Fix import of KML files with waypoints. ([GH-169](https://github.com/martin-ueding/geo-activity-playground/issues/169))

## Version 0.29.0 — 2024-09-30

Added:

- Add map with new explorer tiles to activity view. ([GH-166](https://github.com/martin-ueding/geo-activity-playground/issues/166))

Changed:

- Use dropdown menus to make navigation a bit smaller.
- Use the same scale for all plots with kind, make this configurable in the settings menu. ([GH-155](https://github.com/martin-ueding/geo-activity-playground/issues/155))
- Rewrite the documentation start page to make it more appealing and reflect the work in the web interface.

Fixed:

- Recompute explorer tiles when there are deleted activities. Previously this would lead to `KeyError` when trying to use the heatmap or the explorer tile maps. ([GH-163](https://github.com/martin-ueding/geo-activity-playground/issues/163))
- Fix explorer tile clusters and square if one has activities that are not to be considered for achievements. ([GH-161](https://github.com/martin-ueding/geo-activity-playground/issues/161))
- Create new function to handle write-and-replace on Windows. ([GH-164](https://github.com/martin-ueding/geo-activity-playground/issues/164))
- Update version of `stravalib` and with that also `pydantic`. That fixes a bug with `recursive_guard`. ([GH-160](https://github.com/martin-ueding/geo-activity-playground/issues/160))

## Version 0.28.0 — 2024-09-07

Added:

- Add settings menu to suppress fields from share pictures.
- Document the use of Open Street Map uMap for missing explorer tiles on the go.

Changed:

- Accelerate the tile visit computation.

Fixed:

- Fix spelling mistake in navigation bar.
- Ignore equipment offsets of equipments that don't exist.
- Reset corrupt heatmap cache files.

Security:

- Improve password mechanism to protect both upload and settings. ([GH-159](https://github.com/martin-ueding/geo-activity-playground/issues/159))

## Version 0.27.1 — 2024-08-14

Fixed:

- Fix `num_processes` option.

## Version 0.27.0 — 2024-08-11

Added:

- Add another safeguard against activities that don't have latitude/longitude data. ([GH-147](https://github.com/martin-ueding/geo-activity-playground/issues/147))
- Make multiprocessing optional with `num_processes = 1` in the configuration. ([GH-146](https://github.com/martin-ueding/geo-activity-playground/issues/146))
- Add settings menu where one can configure various things:
  - Equipment offsets
  - Maximum heart rate for heart rate zones
  - Metadata extractions from paths
  - Privacy zones
  - Strava connection

Changed:

- Let the Strava Checkout importer set the file `strava-last-activity-date.json` which is needed such that the Strava API importer can pick up after all the activities that have been imported via the checkout. ([GH-128](https://github.com/martin-ueding/geo-activity-playground/issues/128))
- Use custom CSV parser to read activities that have newlines in their descriptions. ([GH-143](https://github.com/martin-ueding/geo-activity-playground/issues/143))
- Only pre-compute explorer maps for zoom 14 and 17 by default. Other ones just have to be enabled once. This saves a bit of computing time for most people that don't need to go down to zoom 19. ([GH-149](https://github.com/martin-ueding/geo-activity-playground/issues/149))
- The `config.json` replaces the `config.toml` and will automatically be generated.

Fixed:

- Do not fail if version cannot be determined. ([GH-151](https://github.com/martin-ueding/geo-activity-playground/issues/151))
- Fix bug in explorer tile interpolation that likely doesn't have an effect in practice.

## Version 0.26.3 — 2024-08-08

Fixed:

- Require `pandas >= 2.2.0` to make sure that it knows about `include_groups`. ([GH-142](https://github.com/martin-ueding/geo-activity-playground/issues/142))
- Ignore activities without time series when using the Strava Checkout import. ([GH-144](https://github.com/martin-ueding/geo-activity-playground/issues/144))

## Version 0.26.2 — 2024-08-06

Added:

- Start with a test suite for the web server that also tests importing.
  - Already fixed a few little bugs with that.

Fixed:

- Fix summary page if there are no activities with steps. ([GH-141](https://github.com/martin-ueding/geo-activity-playground/issues/141))

## Version 0.26.1 — 2024-08-06

Fixed:

- More fixes for Strava archive importer. ([GH-139](https://github.com/martin-ueding/geo-activity-playground/issues/139), [GH-140](https://github.com/martin-ueding/geo-activity-playground/issues/140))

## Version 0.26.0 — 2024-08-06

Added:

- Add automatic dark mode.
- Add some more explanation for the Strava connection.

Changed:

- Style the settings page a bit.

Fixed:

- Fix import from Strava archive that was broken in 0.25.0. ([GH-138](https://github.com/martin-ueding/geo-activity-playground/issues/138))

## Version 0.25.0 — 2024-08-05

Added:

- Add an web interface to connect to Strava API using a shared application such that it becomes much simpler to set up.
- Compute moving time. ([GH-41](https://github.com/martin-ueding/geo-activity-playground/issues/41))
- Make calories and steps optional for the share picture. ([GH-127](https://github.com/martin-ueding/geo-activity-playground/issues/127))

Changed:

- Restructure the way that activities are imported to realize a couple of benefits:
  - Deleting activities is detected now, they are removed from the heatmap.
  - If the code is changed, not everything has to be parsed again. This is especially helpful with regard to the rate-limited Strava API.
  - Some code is deduplicated that had accumulated between activity file parsing and the Strava API.
  - Unfortunately it means that everything needs to parsed again into the new format. I'm sorry about that, especially to you Strava users that need to deal with the rate limiting!
- Update to the column names in the Strava export. ([GH-131](https://github.com/martin-ueding/geo-activity-playground/issues/131))

Fixed:

- Cope with manually recorded activities in Strava export. ([GH-133](https://github.com/martin-ueding/geo-activity-playground/issues/133))
- Cope with broken FIT files. ([GH-134](https://github.com/martin-ueding/geo-activity-playground/issues/134))

## Version 0.24.2 — 2024-07-29

Fixed:

- Make calories and steps optional for the summary statistics. ([GH-127](https://github.com/martin-ueding/geo-activity-playground/issues/127))

## Version 0.24.1 — 2024-07-27

Fixed:

- Add more timezone handling for Strava API. ([GH-124](https://github.com/martin-ueding/geo-activity-playground/issues/124))
- Fix building of Docker container. ([GH-125](https://github.com/martin-ueding/geo-activity-playground/issues/125))
- Fix heatmap download. ([GH-126](https://github.com/martin-ueding/geo-activity-playground/issues/126))

## Version 0.24.0 — 2024-07-26

Added:

- Added nicer share pictures and privacy zones. ([GH-43](https://github.com/martin-ueding/geo-activity-playground/issues/43))
- Display the number of new explorer tiles and squadratinhos per activity. ([GH-95](https://github.com/martin-ueding/geo-activity-playground/issues/05))
- Show total distance and duration in day overview. ([GH-114](https://github.com/martin-ueding/geo-activity-playground/issues/114))
- Add more summary statistics and add a "hall of fame" as well. ([GH-115](https://github.com/martin-ueding/geo-activity-playground/issues/115))
- Show table for Eddington number, also update the plot to make it a bit easier to read. Add some more explanatory text. ([GH-161](https://github.com/martin-ueding/geo-activity-playground/issues/161))
- Allow filtering the heatmap by activity kinds.

Changed:

- Open footer links in a new tab. ([GH-113](https://github.com/martin-ueding/geo-activity-playground/pull/113))
- Fix links in search results. ([GH-118](https://github.com/martin-ueding/geo-activity-playground/issues/118))
- Fix link to share picture. ([GH-121](https://github.com/martin-ueding/geo-activity-playground/issues/121))
- Convert everything to "timezone naive" dates in order to get rid of inconsistencies. ([GH-122](https://github.com/martin-ueding/geo-activity-playground/issues/122))
- Use Flask Blueprints to organize code.

Removed:

- Remove half-finished "locations" feature from the navigation.
- Remove duplicate link to landing page from navigation.

Fixed:

- Fix startup from empty cache. A cache migration assumed that `activities.parquet` exists. I've added a check. ([GH-123](https://github.com/martin-ueding/geo-activity-playground/issues/123))

## Version 0.23.0 — 2024-06-22

Added:

- Use Flask “flash” messages.
- Support routes that don't have time information attached them. That might be useful if you haven't recorded some particular track but still want it to count towards your heatmap and explorer tiles. ([GH-110](https://github.com/martin-ueding/geo-activity-playground/issues/110))

Security:

- Add password protection for upload. ([GH-111](https://github.com/martin-ueding/geo-activity-playground/issues/111))

## Version 0.22.0 — 2024-06-16

Added:

- Allow uploading files from within the web UI and parse them directly after uploading. ([GH-111](https://github.com/martin-ueding/geo-activity-playground/issues/111))

Fixed:

- Fix bug that lead to re-parsing of activity files during startup.

## Version 0.21.2 — 2024-06-09

Fixed:

- Fix crash in search due to missing `distance/km`.

## Version 0.21.1 — 2024-06-09

Added:

- Add support for Python 3.12.

## Version 0.21.0 — 2024-06-09

Added:

- Calories and steps are now extracted from FIT files. ([GH-108](https://github.com/martin-ueding/geo-activity-playground/issues/108))
- Parsing of activity files is now parallelized over all CPU cores and faster than before.

Changed:

- ⚠️ New way to extract metadata from paths and filenames. This uses regular expressions and is more versatile than the heuristic before. If you have used `prefer_metadata_from_file` before, see the documentation on activity files for the new way.
- Ignore similar activities that have vanished. ([GH-105](https://github.com/martin-ueding/geo-activity-playground/issues/105))
- Be more strict when identifying jumps in activities. Take 30 s and 100 m distance as criterion now. ([GH-106](https://github.com/martin-ueding/geo-activity-playground/issues/106))
- Better error message when trying to start up without any activity files. ([GH-109](https://github.com/martin-ueding/geo-activity-playground/issues/109))
- Single day overview is now linked from each activity.
- The coloring of the speed along the activity line doesn't remove outliers any more.

Fixed:

- Remove warning by fixing a Pandas slice assignment. ([GH-107](https://github.com/martin-ueding/geo-activity-playground/issues/107))

Removed:

- Removed `imagehash` from the dependencies.

## Version 0.20.0 — 2024-03-02

Added:

- Import altitude information from GPX files if available. ([GH-91](https://github.com/martin-ueding/geo-activity-playground/pull/91))
- Also accept boolean values in commute column of Strava's `activities.csv`. ([GH-98](https://github.com/martin-ueding/geo-activity-playground/issues/98))

Changed:

- Take time jumps into account in activity distance computation and the various plots of the activities. ([GH-90](https://github.com/martin-ueding/geo-activity-playground/issues/90))
- Keep identity of activities based on hash of the file content, not the path. This allows to rename activities and just update their metadata, without having duplicates. ([GH-92](https://github.com/martin-ueding/geo-activity-playground/issues/92))
- Skip Strava export activities that don't have a file. ([GH-99](https://github.com/martin-ueding/geo-activity-playground/issues/99))
- Protect fingerprint computation from bogus values ([GH-100](https://github.com/martin-ueding/geo-activity-playground/issues/100))
- Make dependency on `vegafusion[embed]` explicit in the dependencies. ([GH-102](https://github.com/martin-ueding/geo-activity-playground/issues/102))

Fixed:

- Fix failure to import Strava distance stream due to `unsupported operand type(s) for /: 'list' and 'int'`. ([GH-88](https://github.com/martin-ueding/geo-activity-playground/issues/88))
- Delete old pickle file before moving the new one onto it to get it working on Windows. ([GH-103](https://github.com/martin-ueding/geo-activity-playground/issues/103))

## Version 0.19.1 — 2024-02-03

Fixed:

- Fix broken import of CSV files due to missing argument `opener`.

## Version 0.19.0 — 2024-02-03

Added:

- Add more tooltip information in the plot on the landing page.
- Add `prefer_metadata_from_file` configuration option. ([GH-87](https://github.com/martin-ueding/geo-activity-playground/issues/87))
- Download calories from Strava via the detailed API. ([GH-17](https://github.com/martin-ueding/geo-activity-playground/issues/17))
- Add option `--skip-strava` to the `serve` command in order to start the webserver without reaching out to Strava first. This might be useful if the rate limit has been exceeded.
- Attempt to also read Strava exports that are localized to German, though untested. ([GH-86](https://github.com/martin-ueding/geo-activity-playground/issues/86))
- Add a square planner. ([GH-36](https://github.com/martin-ueding/geo-activity-playground/issues/36))

Changed:

- Refactor some paths into a module such that there are not so many redundant definitions around. ([GH-89](https://github.com/martin-ueding/geo-activity-playground/issues/89))

Fixed:

- Fix confusion about the internal data type for distance. Most of the time it was in meter, but the display was always in kilometer. In order to make it more clear now, the internal data now only contains the field `distance_km` and everything is represented as kilometer internally now. ([GH-88](https://github.com/martin-ueding/geo-activity-playground/issues/88))

## Version 0.18.0 — 2024-01-26

Added:

- Display activity source path in detail view.
- Allow to have both Strava API and activity files.
- In the calender, give the yearly total.

Changed:

- Use an existing Strava Export to load activities, retrieve only the remainder from the Strava API.
- Ignore files which start with a period. This should also avoid Apple Quarantine files. [GH-83](https://github.com/martin-ueding/geo-activity-playground/issues/83)

Fixed:

- Fix _internal server error 500_ when there are not-a-number entries in the speed. [GH-85](https://github.com/martin-ueding/geo-activity-playground/issues/85)

## Version 0.17.5 — 2024-01-14

Fixed:

- Convert FIT sport type enum to strings. [GH-84](https://github.com/martin-ueding/geo-activity-playground/issues/84)

## Version 0.17.4 — 2024-01-14

Changed:

- Try to use charset-normalizer to figure out the strange encoding. [GH-83](https://github.com/martin-ueding/geo-activity-playground/issues/83)

## Version 0.17.3 — 2024-01-14

Fixed:

- Fix error handler for GPX encoding issues. [GH-83](https://github.com/martin-ueding/geo-activity-playground/issues/83)

## Version 0.17.2 — 2024-01-14

Fixed:

- Fix FIT import failure when the sub-sport is none. [GH-84](https://github.com/martin-ueding/geo-activity-playground/issues/84)

## Version 0.17.1 — 2024-01-13

Added:

- From FIT files we also extract the _grade_, _temperature_ and _GPS accuracy_ fields if they are present. There is no analysis for them yet, though. Also extract the workout name, sport and sub-sport fields from FIT files. [GH-81](https://github.com/martin-ueding/geo-activity-playground/pull/81)
- Add more logging to diagnose Unicode issue on macOS. [GH-83](https://github.com/martin-ueding/geo-activity-playground/issues/83)

Changed:

- Use locally downloaded tiles for all maps, this way we do not need to download them twice for activities and explorer/heatmap.
- Localize SimRa files to local time zone. [GH-80](https://github.com/martin-ueding/geo-activity-playground/pull/80)
- Parse speed unit from FIT file. There are many devices which record in m/s and not in km/h, yielding too low speeds in the analysis. This is now fixed. [GH-82](https://github.com/martin-ueding/geo-activity-playground/pull/82)
- Skip `.DS_Store` files in the activity directory. [GH-81](https://github.com/martin-ueding/geo-activity-playground/pull/81)

## Version 0.17.0 — 2024-01-03

Added:

- Add `Dockerfile` such that one can easily use this with Docker. [GH-78](https://github.com/martin-ueding/geo-activity-playground/pull/78)
- Add support for the CSV files of the [SimRa Project](https://simra-project.github.io/). [GH-79](https://github.com/martin-ueding/geo-activity-playground/pull/79)

Fixed:

- Fix bug which broke the import of `.tcx.gz` files.

## Version 0.16.4 — 2023-12-23

Fixed:

- Fix syntax error.

## Version 0.16.3 — 2023-12-23

Changed:

- Ignore Strava activities without a time series.

## Version 0.16.2 — 2023-12-22

Changed:

- Make heatmap images that are downloaded look the same as the interactive one.
- Always emit the path when there is something wrong while parsing an activity file.

## Version 0.16.1 — 2023-12-22

Fixed:

- Fix handling of TCX files on Windows. On that platform one cannot open the same file twice, therefore my approach failed. Now I close the file properly such that this should work on Windows as well.

## Version 0.16.0 — 2023-12-22

Added:

- Add feature to render heatmap from visible area. [GH-73](https://github.com/martin-ueding/geo-activity-playground/issues/73)
- Add offsets for equipment. [GH-71](https://github.com/martin-ueding/geo-activity-playground/issues/71)
- Add action to convert Strava checkout to our format. [GH-65](https://github.com/martin-ueding/geo-activity-playground/issues/65)
- Add simple search function. [GH-70](https://github.com/martin-ueding/geo-activity-playground/issues/70)

Fixed:

- Fix number of tile visits in explorer view. [GH-69](https://github.com/martin-ueding/geo-activity-playground/issues/69)
- Filter out some GPS jumps. [GH-54](https://github.com/martin-ueding/geo-activity-playground/issues/54)

Removed:

- Remove heatmap image generation from clusters, remove Scikit-Learn dependency.

## Version 0.15.3 — 2023-12-20

Fixed:

- Create temporary file for TCX parsing in the same directory. There was a problem on Windows where the program didn't have access permissions to the temporary files directory.

## Version 0.15.2 — 2023-12-20

Fixed:

- Try to open GPX files in binary mode to avoid encoding issues. [GH-74](https://github.com/martin-ueding/geo-activity-playground/issues/74)

## Version 0.15.1 — 2023-12-16

Fixed:

- Add `if __name__ == "__main__"` clause such that one can use `python -m geo_activity_playground` on Windows.

## Version 0.15.0 — 2023-12-13

Changed:

- Export all missing tiles in the viewport, not just the neighbors.
- Automatically retry Strava API when the rate limit is exhausted. [GH-67](https://github.com/martin-ueding/geo-activity-playground/pull/67)

Fixed:

- Give more helpful error messages when the are no activity files present.

## Version 0.14.2 — 2023-12-12

Fixed:

- Fix broken Strava import (bug introduced in 0.14.0).

## Version 0.14.1 — 2023-12-12

Fixed:

- Fix hard-coded part in KML import (bug introduced in 0.14.0).

## Version 0.14.0 — 2023-12-12

Added:

- Allow setting host and port via the command line. [GH-61](https://github.com/martin-ueding/geo-activity-playground/pull/61)
- Re-add download of explored tiles in area. [GH-63](https://github.com/martin-ueding/geo-activity-playground/issues/63)
- Add some sort of KML support that at least works for KML exported by Viking. [GH-62](https://github.com/martin-ueding/geo-activity-playground/issues/62)

Changed:

- Do more calculations eagerly at startup such that the webserver is more responsive. [GH-58](https://github.com/martin-ueding/geo-activity-playground/issues/58)
- Unify time handling, use UTC for all internal representations. [GH-52](https://github.com/martin-ueding/geo-activity-playground/issues/52)

## Version 0.13.0 — 2023-12-10

Added:

- Add cache migration functionality.
  - Make sure that cache directory is created beforehand. [GH-55](https://github.com/martin-ueding/geo-activity-playground/issues/55)
- Split tracks into segments based on gaps of 30 seconds in the time data. That helps with interpolation across long distances when one has paused the recording. [GH-47](https://github.com/martin-ueding/geo-activity-playground/issues/47)
  - Fix introduced bug. [GH-56](https://github.com/martin-ueding/geo-activity-playground/issues/56)
- Add cache to heatmap such that it doesn't need to render all activities and only add new activities as needed.
- Add a footer. [GH-49](https://github.com/martin-ueding/geo-activity-playground/issues/49)

Changed:

- Revamp heatmap, use interpolated lines to provide a good experience even at high zoom levels.
  - This also fixes the gaps that were present before. [GH-34](https://github.com/martin-ueding/geo-activity-playground/issues/34)
- Only export missing tiles in the active viewport. [GH-53](https://github.com/martin-ueding/geo-activity-playground/issues/53)

Fixed:

- Add missing dependency to SciKit Learn again; I was too eager to remove that. [GH-59](https://github.com/martin-ueding/geo-activity-playground/issues/59)

## Version 0.12.0 — 2023-12-07

Changed:

- Change coloring of clusters, have a color per cluster. Also mark the square just as an overlay.

Fixed:

- Fix bug with explorer tile page when the maximum cluster or square is just 1. [GH-51](https://github.com/martin-ueding/geo-activity-playground/issues/51)
- Speed up the computation of the latest tiles.

## Version 0.11.0 — 2023-12-03

Added:

- Add last activity in tile to the tooltip. [GH-35](https://github.com/martin-ueding/geo-activity-playground/issues/35)
- Add explorer coloring mode by last activity. [GH-45](https://github.com/martin-ueding/geo-activity-playground/issues/45)
- Actually implement `Activity/{Kind}/{Equipment}/{Name}.{Format}` directory structure.
- Document configuration file.
- Show time evolution of the number of explorer tiles, the largest cluster and the square size. [GH-33](https://github.com/martin-ueding/geo-activity-playground/issues/33)
- Show speed distribution. [GH-42](https://github.com/martin-ueding/geo-activity-playground/issues/42)

Changed:

- Interpolate tracks to find more explorer tiles. [GH-27](https://github.com/martin-ueding/geo-activity-playground/issues/27)
- Center map view on biggest explorer cluster.

Fixed:

- Fix bug that occurs when activities have no distance information.

## Version 0.10.0 — 2023-11-27

Changed:

- Use a grayscale map for the explorer tile maps. [GH-38](https://github.com/martin-ueding/geo-activity-playground/issues/38)
- Explicitly write “0 km” in calendar cells where there are no activities. [GH-39](https://github.com/martin-ueding/geo-activity-playground/issues/39), [GH-40](https://github.com/martin-ueding/geo-activity-playground/pull/40)

## Version 0.9.0 — 2023-11-26

Added:

- Support TCX files. [GH-8](https://github.com/martin-ueding/geo-activity-playground/issues/8)

Changed:

- Certain exceptions are not skipped when parsing files. This way one can gather all errors at the end. [GH-29](https://github.com/martin-ueding/geo-activity-playground/issues/29)

Fixed:

- Fix equipment view when using the directory source. [GH-25](https://github.com/martin-ueding/geo-activity-playground/issues/25)
- Fix links from the explorer tiles to the first activity that explored them. [GH-30](https://github.com/martin-ueding/geo-activity-playground/issues/30)
- Fix how the API response from Strava is handled during the initial token exchange. [GH-37](https://github.com/martin-ueding/geo-activity-playground/issues/37)

## Version 0.8.3 — 2023-11-26

Changed:

- Only compute the explorer tile cluster size if there are cluster tiles. Otherwise the DBSCAN algorithm doesn't work anyway. [GH-24](https://github.com/martin-ueding/geo-activity-playground/issues/24)
- Remove allocation of huge array. [GH-23](https://github.com/martin-ueding/geo-activity-playground/issues/23)

## Version 0.8.2 — 2023-11-26

Fixed:

- Some FIT files apparently have entries with explicit latitude/longitude values, but those are null. I've added a check which skips those points.

## Version 0.8.1 — 2023-11-26

Fixed:

- Fix reading of FIT files from Wahoo hardware by reading them in binary mode. [GH-20](https://github.com/martin-ueding/geo-activity-playground/issues/20).
- Fix divide-by-zero error in speed calculation. [GH-21](https://github.com/martin-ueding/geo-activity-playground/issues/21)

## Version 0.8.0 — 2023-11-26

Added:

- Compute explorer cluster and square size, print that. [GH-2](https://github.com/martin-ueding/geo-activity-playground/issues/2)

Changed:

- Make heart rate zone computation a bit more flexibly by offering a lower bound for the resting heart rate.
- Open explorer map centered around median tile.
- Make it compatible with Python versions from 3.9 to 3.11 such that more people can use it. [GH-22](https://github.com/martin-ueding/geo-activity-playground/issues/22)

## Version 0.7.0 — 2023-11-24

Added:

- Add _Squadratinhos_, which are explorer tiles at zoom 17 instead of zoom 14.

Changed:

- Reduce memory footprint for explorer tile computation.

## Version 0.6.0 — 2023-11-24

Added:

- Interactive map for each activity.
- Color explorer tiles in red, green and blue. [GH-2](https://github.com/martin-ueding/geo-activity-playground/issues/2)
- Add mini maps to the landing page. [GH-9](https://github.com/martin-ueding/geo-activity-playground/issues/9)
- Add fullscreen button to the maps. [GH-4](https://github.com/martin-ueding/geo-activity-playground/issues/4)
- Add favicon. [GH-19](https://github.com/martin-ueding/geo-activity-playground/issues/19)
- Added some more clever caching to the explorer tiles such that loading the page with explorer tiles comes up in just a few seconds.
- Add a triplet of time series plots (distance, altitude, heart rate) for each activity.
- Show plot for heart rate zones per activity. [GH-12](https://github.com/martin-ueding/geo-activity-playground/issues/12)
- Handle activities without any location points. [GH-10](https://github.com/martin-ueding/geo-activity-playground/issues/10)
- Resolve Strava Gear name. [GH-18](https://github.com/martin-ueding/geo-activity-playground/issues/18)
- Add page for equipment. [GH-3](https://github.com/martin-ueding/geo-activity-playground/issues/3)
- Add a pop-up with some metadata about the first visit to the explorer tiles. [GH-14](https://github.com/martin-ueding/geo-activity-playground/issues/14)
- Integrate missing explorer tiles into the web interface. [GH-7](https://github.com/martin-ueding/geo-activity-playground/issues/7).
- Color activity line with speed. [GH-13](https://github.com/martin-ueding/geo-activity-playground/issues/13)
- Add interactive heatmap.
- Add margin to generated heatmaps. [GH-1](https://github.com/martin-ueding/geo-activity-playground/issues/1)

Changed:

- Directly serve GeoJSON and Vega JSON embedded in the document.
- Automatically detect which source is to be used. [GH-16](https://github.com/martin-ueding/geo-activity-playground/issues/16)
- Fix the name of the script to be `geo-activity-playground` and not just `geo-playground`. [GH-11](https://github.com/martin-ueding/geo-activity-playground/issues/11)

## Version 0.5.0 — 2023-11-15

Added:

- Add some plots for the Eddington number. [GH-3](https://github.com/martin-ueding/geo-activity-playground/issues/3)

## Version 0.4.0 — 2023-11-10

Added:

- Add some more plots.

## Version 0.3.0 — 2023-11-10

Added:

- Start to build web interface with Flask.
- Add interactive explorer tile map.

Removed:

- Remove tqdm progress bars and use colorful logging instead.

## Version 0.2.0 — 2023-11-05

Added:

- Export missing tiles as GeoJSON.
- Add Strava API.
- Add directory source.

Changed:

- Unify command line entrypoint.
- Crop heatmaps to fit.

## Version 0.1.3 — 2023-07-28

Added:

- Generate some heatmap images.
- Generate an explorer tile video.
