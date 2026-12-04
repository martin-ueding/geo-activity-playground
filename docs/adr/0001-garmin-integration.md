---
status: proposed
---

# Garmin Integration

## Context and problem statement

People are using Garmin hardware to record.
Previously, they would use the integration from Garmin to Strava and then from Strava to GAP.
Now there is interest in a direct Garmin integration.

This has also been discussed on [GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528).

## Decision drivers

- Strava offers API onto to paying customers, making it a less attractive data hub.
- People use Garmin hardware and Garmin Connect, uploading their data into the Garmin offering.

## Considered options

- Garmin's personal API
- [garminconnect](https://pypi.org/project/garminconnect/)
- `intervals.icu` as hub
- Import Garmin data export

## Decision outcome

We use Garmin's personal API.

### Consequences

Users need to create a personal API key on the Garmin Connect website.
GAP needs to anticipate that the API key has expired.
GAP needs to request a new bearer token from Garmin Connect after 24 hours.
Incremental updates will work.
It should be rather stable because that is an official API.

### Confirmation

I have set up an account with Garmin Connect and uploaded an activity.
I have created an API key.
In a new GAP directory, it needs to be able to accept the API key and then download the activity.

## Pros and cons of the options

### Garmin's personal API

This is only for personal use, which would be in scope for this application, as long as it stays single user.

- Good, because the reference client is Apache-2.0 licensed.
- Good, because one can download activity data as ZIP.
- Bad, because the main token expires after at most 365 days.
- Bad, because the OAuth bearer token expires after 24 hours and cannot be refreshed programmatically.

### garminconnect library

This mimics the API between the _Garmin Connect_ Android app and their server.

- Bad, because it's against the Garmin EULA.
- Bad, because it's likely brittle.

### intervals.icu

[Intervals](https://www.intervals.icu/) is a platform which connects to a lot of vendors and apparently has a free API.

- Good, because it would cover Garmin, COROS, Suunto, Polar, Wahoo at once.
- Bad, because certain data fields that GAP doesn't use are dropped.
- Bad, because it is another service where data is synced to. This is against the idea of this service where we want to keep user data local.

### Garmin export

One could use the _takeout_ from Garmin and get a ZIP file. We have the same mechanism with Strava.

- Good, because it is fully official.
- Bad, because it doesn't support incremental updates.