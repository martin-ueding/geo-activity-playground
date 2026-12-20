import { withMermaid } from 'vitepress-plugin-mermaid'

export default withMermaid({
  title: 'Geo Activity Playground',
  description: 'View recorded outdoor activities and derive insights from your data.',
  base: '/geo-activity-playground/',
  themeConfig: {
    logo: '/logo-2.png',
    nav: [
      { text: 'Docs', link: '/getting-started' },
      { text: 'Changelog', link: '/changelog' },
      { text: 'Get help', link: '/get-help' },
      { text: "Martin Ueding", link: "https://martin-ueding.de/" },
    ],
    sidebar: [
      { text: 'Home', link: '/' },
      {
        text: 'Overview',
        items: [
          { text: 'Getting started', link: '/getting-started' },
          { text: 'Screenshot tour', link: '/screenshot-tour' },
          { text: 'Similar projects', link: '/similar-projects' },
        ],
      },
      {
        text: 'Installation',
        items: [
          { text: 'Install on Linux', link: '/install-on-linux' },
          { text: 'Install on Windows', link: '/install-on-windows' },
          { text: 'Install on macOS', link: '/install-on-macos' },
          { text: 'Add local bin to PATH', link: '/add-local-bin-to-path' },
          { text: 'Create a base directory', link: '/create-a-base-directory' },
          { text: 'Starting the program', link: '/starting-the-webserver' },
        ],
      },
      {
        text: 'Docker installation',
        items: [
          { text: 'Start with Docker Run', link: '/docker-run' },
          { text: 'Using Docker Compose', link: '/using-docker-compose' },
          { text: 'Docker Compose + Tailscale VPN', link: '/using-docker-compose-and-tailscale-vpn' },
        ],
      },
      {
        text: 'Importing activities',
        items: [
          { text: 'Choosing an activity source', link: '/activity-sources' },
          { text: 'Import activity files', link: '/import-activity-files' },
          { text: 'Upload activity files', link: '/upload-activity-files' },
          { text: 'Connect Strava API', link: '/connect-strava-api' },
          { text: 'Connect Garmin API', link: '/connect-garmin-api' },
          { text: 'Moving from Strava', link: '/moving-from-strava' },
          { text: 'Record activities', link: '/record-activities' },
          { text: 'Rename activity kinds', link: '/rename-activity-kinds' },
          { text: 'Advanced metadata extraction', link: '/advanced-metadata-extraction' },
          { text: 'Sync between computers', link: '/sync-between-computers' },
        ],
      },
      {
        text: 'Explorer tiles',
        items: [
          { text: 'Explorer tiles', link: '/explorer-tiles' },
          { text: 'Plan missing tile rides', link: '/plan-missing-tile-rides' },
          { text: 'Explorer tiles on the go', link: '/explorer-tiles-on-the-go' },
          { text: 'Cluster history', link: '/cluster-history' },
          { text: 'Incremental cluster algorithm', link: '/incremental-cluster-algorithm' },
        ],
      },
      {
        text: 'Maps & plots',
        items: [
          { text: 'Change the map tile source', link: '/change-the-map-tile-source' },
          { text: 'Using maps as overlays', link: '/using-maps-as-overlays' },
          { text: 'Build custom plots', link: '/build-custom-plots' },
          { text: 'Create a privacy zone', link: '/create-a-privacy-zone' },
        ],
      },
      {
        text: 'Metrics',
        items: [
          { text: 'Eddington number', link: '/eddington-number' },
          { text: 'Heart rate zones', link: '/heart-rate-zones' },
          { text: 'Elevation gain from noisy data', link: '/elevation-gain-from-noisy-data' },
          { text: "Satellite elevation isn't helpful", link: '/satellite-elevation-isnt-helpful' },
          { text: 'Segment matching', link: '/segment-matching' },
          { text: 'Time zone handling sucks', link: '/time-zone-handling-sucks' },
        ],
      },
      { text: 'Bike maintenance tracker', link: '/bike-maintenance-tracker' },
      {
        text: 'Contributing',
        items: [
          { text: 'Set up a development environment', link: '/set-up-a-development-environment' },
          { text: 'Run the tests', link: '/run-the-tests' },
          { text: 'Change database schema', link: '/change-database-schema' },
          { text: 'Update and extend translations', link: '/update-and-extend-translations' },
        ],
      },
      {
        text: 'Architecture decision records',
        items: [
          { text: 'Garmin integration', link: '/adr/0001-garmin-integration' },
        ],
      },
      {
        text: 'About',
        items: [
          { text: 'Contributors', link: '/contributors' },
          { text: 'Acknowledgments', link: '/acknowledgments' },
          { text: 'License', link: '/license' },
          { text: 'Get help', link: '/get-help' },
          { text: 'Changelog', link: '/changelog' },
        ],
      },
    ],
    socialLinks: [
      { icon: 'github', link: 'https://github.com/martin-ueding/geo-activity-playground' },
      { icon: 'python', link: 'https://pypi.org/project/geo-activity-playground/' },
      { icon: 'mastodon', link: 'https://bonn.social/tags/GeoActivityPlayground' },
      { icon: 'email', link: 'mailto:mu@martin-ueding.de' },
    ],
    outline: {
      level: [2, 3],
    },
    search: {
      provider: 'local',
    },
  },
})
