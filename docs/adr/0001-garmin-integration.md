---
status: accepted
---

# Garmin Integration

## Context and problem statement

People are using Garmin hardware to record.
Previously, they would use the integration from Garmin to Strava and then from Strava to GAP.
Now there is interest in a direct Garmin integration.

This has also been discussed on [GH-528](https://github.com/martin-ueding/geo-activity-playground/issues/528).

## Decision drivers

- Strava offers API only to paying customers, making it a less attractive data hub.
- People use Garmin hardware and Garmin Connect, uploading their data into the Garmin offering.
- We need incremental downloads of new activities.
- We must adhere to Garmin's EULA.
- We don't want to involve a third-party service unless necessary.

## Considered options

- Garmin's personal API
- `garminconnect`
- `intervals.icu` as hub
- Import Garmin data export
- Just keep Strava

## Decision outcome

We use Garmin's personal API.

It is an official way to interact with the service for personal projects. It solves the incremental downloads within the EULA. We don't need external services like Intervals.icu or Strava.

### Consequences

Users need to create a personal API key on the Garmin Connect website.
When the API key expires, after at most one year, the import fails with an authentication error and the user has to enter a new key in GAP.
GAP exchanges the API key for a bearer token that is valid for 24 hours, caches it, and renews it from the API key without user interaction.
Incremental updates will work.
It should be rather stable because that is an official API.
The Garmin API key is stored in plain text in the GAP database.

### Confirmation

Verified manually by setting up an account with Garmin Connect, uploading an activity and creating an API key.
In a new GAP directory, it needs to be able to accept the API key and then download the activity.

## Pros and cons of the options

### Garmin's personal API

This is only for personal use, which would be in scope for this application, as long as it stays single user.

- Good, because the reference client is Apache-2.0 licensed and we can use it in this project.
- Good, because we get the raw activity data from the client.
- Bad, because the API token expires after at most 365 days.
- Neutral, because the bearer token expires after 24 hours, but it can be renewed from the API key without user interaction.

### garminconnect library

The [`garminconnect` library](https://pypi.org/project/garminconnect/) mimics the API between the _Garmin Connect_ Android app and their server.

- Bad, because it's against the Garmin EULA.
- Bad, because it's likely brittle.

### intervals.icu

[Intervals.icu](https://www.intervals.icu/) is a platform which connects to a lot of vendors and apparently has a free API.

- Good, because it would cover Garmin, COROS, Suunto, Polar, Wahoo at once.
- Bad, because certain data fields that GAP doesn't use are dropped.
- Bad, because it is another service where data is synced to. This is against the idea of this service where we want to keep user data local.

### Import Garmin data export

One could use the _takeout_ from Garmin and get a ZIP file. We have the same mechanism with Strava.

- Good, because it is fully official.
- Bad, because it doesn't support incremental updates.

### Just keep Strava

We could also not change anything and only keep Strava as a supported way to import from Garmin via the Garmin-Strava integration.

- Good, because it is less work.
- Bad, because it requires Garmin users to get a paid Strava subscription.