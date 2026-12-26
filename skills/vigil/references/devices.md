# Devices

A device is a company-owned Vigil handset. Guards share devices: a device stays at a site and whoever is on shift signs in on it. There is no direct link between a guard and a site. You find who is at a site by finding the devices near it.

## Permissions

- `device:read` lets the user see devices and who is signed in on them.
- `device:locate` lets them see where devices are, their battery and their signal, and search for the devices near a point.

Without `device:locate`, `location` and `state` come back `null`. Say so instead of reporting the device as lost.

## List devices

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { devices { items { id name serialNumber linkedAt user { userId name signedInAt } location { latitude longitude accuracyMeters fixedAt } state { sampledAt battery { percent } signal { level networkType } } } } } } }' '{"org": "ORGANIZATION_ID"}'
```

- `user` is `null` when nobody is signed in. Otherwise it names the user and when they signed in, as the device last reported it.
- `state.sampledAt` is when the device last reported. Devices report every ten minutes. A sample more than about half an hour old means the device is off, flat or out of signal.
- `signal.level` runs from 0 to 4.
- `user.userId` is the user's id. `user.id` is their actor id, which is what opening a chat with them takes.

## Find the devices at a site

Read the site's coordinates, then search near them:

```sh
python3 scripts/gql.py 'query ($org: UUID!, $name: String!) { directory { organization(id: $org) { sites(filter: { search: $name }) { items { id name location { latitude longitude } } } } } }' '{"org": "ORGANIZATION_ID", "name": "Rosebank"}'
```

```sh
python3 scripts/gql.py 'query ($org: UUID!, $near: DeviceNearInput!) { directory { organization(id: $org) { devices(filter: { near: $near }) { items { id name serialNumber location { latitude longitude accuracyMeters fixedAt } user { userId name signedInAt } } } } } }' '{"org": "ORGANIZATION_ID", "near": {"latitude": -26.1467, "longitude": 28.0436, "range": 300}}'
```

- `near` takes a point and a `range` in metres, and lists the devices whose last reported position is within it, nearest first. 300 metres suits most sites; a large estate needs more.
- A site whose `location` is null cannot be searched this way. Say so, and ask which devices belong to it.
- Check `location.fixedAt`. A position hours old means the device has been off or out of signal, so say so instead of treating it as on site.
- The search also looks in site descriptions. If several sites match, pick the one with that exact name, or ask.

## One device's history

What happened on it, newest first:

```sh
python3 scripts/gql.py 'query ($id: UUID!) { infrastructure { device(id: $id) { name serialNumber events(paging: { page_limit: 50 }) { items { __typename occurredAt ... on MemberSignedInEvent { user { name } } ... on MemberSignedOutEvent { user { name } } } } } } }' '{"id": "DEVICE_ID"}'
```

Event types include `MemberSignedInEvent`, `MemberSignedOutEvent`, `DeviceChargerConnectedEvent`, `DeviceChargerDisconnectedEvent`, `DeviceMotionChangedEvent`, `DeviceWifiConnectedEvent`, `DeviceWifiDisconnectedEvent`, `DeviceLinkedEvent` and `DeviceUnlinkedEvent`. Look up each type's fields in the schema.

Battery, signal and position over time:

```sh
python3 scripts/gql.py 'query ($id: UUID!, $since: DateTime!) { infrastructure { device(id: $id) { states(since: $since, points: 100) { sampledAt battery { percent } signal { level } location { latitude longitude } user { name } } } } }' '{"id": "DEVICE_ID", "since": "2026-12-01T00:00:00Z"}'
```

## Reporting

Name devices the way the organization does, by `name`, and fall back to the serial number. Give times in the user's time zone, and say how old a reading is when it is not fresh.
