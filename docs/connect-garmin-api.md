# Connect Garmin API

If you record with a Garmin device and your activities land in Garmin Connect, the app can download them from there automatically. It uses the official [Garmin Connect Personal API](https://connect.garmin.com/app/settings/personalApiToken), which Garmin offers for access to your own account.

## Create a personal API key

1. Sign in to Garmin Connect and open the [personal API token page](https://connect.garmin.com/app/settings/personalApiToken).
2. Create a new key. Garmin lets you choose how long it stays valid: 30, 90, or 180 days, or one year.
3. Copy the key. Garmin shows it only once.

The key is meant for personal use with your own account. Don't share it, and don't use it to access someone else's data.

## Enter the key in the app

Open the webserver of this program and go to **Settings → Garmin Connect API**. Paste the key and click on "Connect to Garmin Connect". The app immediately exchanges the key for an access token, so you see right away whether the key works.

The next time the webserver starts, it downloads your activities. For each activity it fetches the original file that your device recorded, usually a FIT file, and keeps it under `Cache/Garmin/Original` so that the app can import it again later without asking Garmin.

## When the key expires

Once the key has expired, the download fails and the log says that the Garmin authentication failed. Create a new key in Garmin Connect and enter it on the settings page again. Activities that were already downloaded stay where they are, and the download resumes where it stopped.

To stop the download, click on "Disconnect from Garmin Connect". This removes the key and the cached access token from the app. It doesn't revoke the key at Garmin, so delete it in Garmin Connect as well if you don't need it anymore.

## Rescan a time range

The app resumes the download after the last activity that it has seen. To scan a specific time range again, add `--garmin-begin YYYY-MM-DD` and/or `--garmin-end YYYY-MM-DD` at the end of the command line (after `serve`). Activities that are already imported are skipped.

## Garmin and other sources

If you also import the same activities from files or another service, the app recognizes them as duplicates. See the duplicate matching settings to choose which source wins.
