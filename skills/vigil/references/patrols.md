# Patrols

A patrol request is a message listing beacons for a guard to scan, in any order, within a window from `startsAt` to `endsAt`. On the guard's device it is a card in the chat it was posted in. Opening it lists the beacons, each with a Scan button: the guard scans the QR code or checks in at the marked area, and the beacon is ticked off. The API accepts a scan only with proof that matches the beacon.

Each beacon is a slot. A scan posted in the same chat fills its beacon's slot when the request is that chat's latest patrol request, the beacon was read inside the window and the slot is still empty. Any other scan, such as a second scan of a beacon, one read outside the window or a beacon not on the patrol, stays an ordinary message in the chat. To have one checkpoint checked, send a request with one beacon.

## Permissions

- `site:read` and `beacon:read` to find a site's beacons. Posting a patrol request needs `beacon:read`.
- `device:read` and `device:locate` to find who is signed in at the site.
- `channel:create` to open a direct chat with that user.

## Read patrols that were already requested

Patrol requests in a chat, newest first, with their progress:

```sh
python3 scripts/gql.py 'query ($id: UUID!) { communication { channel(id: $id) { messages(filter: { kinds: [patrol_request] }, paging: { page_limit: 25 }) { items { id sentAt author { actor { displayName } } content { ... on PatrolRequestContent { startsAt endsAt note scannedCount complete beacons { beacon { id name } scan { sentAt author { actor { displayName } } content { ... on BeaconScanContent { scannedAt } } } } } } } } } } }' '{"id": "CHAT_ID"}'
```

- A patrol is done when `complete` is true. It was missed, in whole or in part, when `endsAt` has passed and it is not complete: the beacons whose `scan` is null are the ones missed.
- `scannedAt` is when the guard read the beacon, by the device's clock. `sentAt` can be later when the device was offline.
- Patrols are usually requested by one of the organization's agents in its direct chat with each guard. The user sees only the chats they are in. If they are not in those chats, ask that agent for the summary instead, as [communication.md](communication.md) describes.

Every scan in a chat, whether or not it belonged to a patrol:

```sh
python3 scripts/gql.py 'query ($id: UUID!, $after: DateTime) { communication { channel(id: $id) { messages(filter: { kinds: [beacon_scan], after: $after }, paging: { page_limit: 100 }) { items { sentAt author { actor { displayName } } content { ... on BeaconScanContent { scannedAt patrolRequestId beacon { name site { name } } } } } } } } }' '{"id": "CHAT_ID", "after": "2026-12-01T00:00:00Z"}'
```

## Request a patrol

Get the user's go-ahead before step 4. The request sounds on the guard's device.

### 1. Find the site's beacons

```sh
python3 scripts/gql.py 'query ($org: UUID!, $name: String!) { directory { organization(id: $org) { sites(filter: { search: $name }) { items { id name location { latitude longitude } beacons { items { id name kind enabled } } } } } } }' '{"org": "ORGANIZATION_ID", "name": "Rosebank"}'
```

Use only enabled beacons of kind `qr` or `geo`. A patrol request refuses `nfc`, `ble` and `wifi` beacons, because the guard app cannot scan them yet. Use the beacons the user names, or all of the site's scannable beacons for a full patrol.

### 2. Find who is signed in

Find the devices near the site and who is signed in on them, as [devices.md](devices.md) describes. If nobody is signed in, tell the user; a patrol request only reaches somebody who is signed in. [sign-ins.md](sign-ins.md) describes how to make the device ask for a sign-in.

### 3. Open a chat with them

A direct chat that already exists is returned instead of a new one. The patrol then lives in the user's own direct chat with the guard. `ACTOR_ID` is the `id` of the device's `user`, not its `userId`.

```sh
python3 scripts/gql.py 'mutation ($org: UUID!, $actor: UUID!) { communication { channel { create(organizationId: $org, input: { kind: direct, actorIds: [$actor] }) { id } } } }' '{"org": "ORGANIZATION_ID", "actor": "ACTOR_ID"}'
```

### 4. Send the request

```sh
python3 scripts/gql.py 'mutation ($channel: UUID!, $input: PostMessageInput!) { communication { message { post(channelId: $channel, input: $input) { id } } } }' '{"channel": "CHAT_ID", "input": {"content": {"patrolRequest": {"beaconIds": ["BEACON_ID_1", "BEACON_ID_2"], "startsAt": "2026-12-05T19:00:00Z", "endsAt": "2026-12-05T19:30:00Z", "note": "Evening patrol: check every door is locked."}}}}'
```

- `startsAt` and `endsAt` are both required. `startsAt` is usually now, and may be in the past. `endsAt` must be after it and in the future. Give a realistic window: about two minutes per beacon plus the walk. Only scans read inside the window fill a slot.
- The note is shown above the checklist. Keep it to what the guard must do or look out for.
- The device sounds a notification when the request arrives. Do not send a text message as well.
- Keep the returned `id`: it is the patrol request to follow.

### 5. Follow it

```sh
python3 scripts/gql.py 'query ($id: UUID!) { communication { message(id: $id) { content { ... on PatrolRequestContent { endsAt scannedCount complete beacons { beacon { name } scan { content { ... on BeaconScanContent { scannedAt } } } } } } } } }' '{"id": "PATROL_REQUEST_ID"}'
```

You are not woken when a scan arrives. Read the request again when the user asks, or once the window has closed, and report: done, or which beacons were missed.

## Errors

- `NOT_FOUND` for a beacon: it is archived or belongs to another organization. Leave it out.
- `BEACON_KIND_UNAVAILABLE`: an NFC, Bluetooth or Wi-Fi beacon. Leave it out.
- `BAD_USER_INPUT`: a disabled beacon, more than 100 beacons, `endsAt` in the past or not after `startsAt`. Fix the request.

## Patrols on a schedule

You run only when the user asks. Patrols every few hours are a job for one of the organization's own agents inside Vigil, which has the same abilities and a schedule. Offer to write the instructions for that agent. See https://vigilsecure.co.za/documentation/examples/guard-patrols/.
