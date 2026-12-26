# Setting up: sites, beacons and people

## Sites

A site is a place the organization is responsible for. Give it coordinates, because the map and the search for devices near a site both need them.

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { sites(paging: { page_limit: 100 }) { items { id name description location { latitude longitude } beacons { items { id name kind enabled } } } } } } }' '{"org": "ORGANIZATION_ID"}'
```

Create one (`site:create`):

```sh
python3 scripts/gql.py 'mutation ($org: UUID!, $input: CreateSiteInput!) { infrastructure { site { create(organizationId: $org, input: $input) { id name } } } }' '{"org": "ORGANIZATION_ID", "input": {"name": "Rosebank Mall", "description": "Client: Acme Property. Main entrance on Cradock Avenue.", "location": {"latitude": -26.1467, "longitude": 28.0436}}}'
```

- Ask the user for the address or a point on the map. Do not invent coordinates; a site in the wrong place hides real devices from it.
- Check for an existing site with the same name first.
- `update(id:, input:)` changes a site and `archive(id:)` retires it. Archiving cannot be undone through the API.

## Beacons

A beacon is a patrol checkpoint. Its `kind` decides how a guard proves they were there:

- `geo`: the guard's GPS position inside a circle around the point. You can create these.
- `qr`: a printed Vigil code the guard scans. Registering one needs the code read from the physical label, so the user does this in the console.
- `nfc`: a Vigil tag. The user registers these in the console with an Android phone.

Create a geofence beacon (`beacon:create`):

```sh
python3 scripts/gql.py 'mutation ($org: UUID!, $input: CreateBeaconInput!) { infrastructure { beacon { create(organizationId: $org, input: $input) { id name kind } } } }' '{"org": "ORGANIZATION_ID", "input": {"name": "North perimeter corner", "description": "Where the fence meets the river path", "siteId": "SITE_ID", "location": {"latitude": -26.1459, "longitude": 28.0441}, "config": {"geo": {"radiusMeters": 30}}}}'
```

- The radius is 5 to 10,000 metres. A guard's GPS fix must be accurate to 50 metres or better to count, so a radius under about 20 metres is hard to check in at.
- Leave out `siteId` to keep a beacon in stock, unassigned.
- `assignToSite(id:, siteId:)` and `unassignFromSite(id:)` move a beacon (`beacon:assign`). `update(id:, input: { enabled: false })` takes it out of patrols without removing it (`beacon:update`).

## People and roles

Read who is in the organization and what roles exist:

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { roles { id name } members(paging: { page_limit: 100 }) { items { userId name email roles { name } joinedAt } } } } }' '{"org": "ORGANIZATION_ID"}'
```

Invite somebody by email or mobile number (`invitation:create`). Get the user's go-ahead first: this sends a real email or SMS.

```sh
python3 scripts/gql.py 'mutation ($org: UUID!, $email: String!, $roles: [UUID!]!) { directory { invitation { send(organizationId: $org, email: $email, roleIds: $roles) { id } } } }' '{"org": "ORGANIZATION_ID", "email": "thandi@example.co.za", "roles": ["ROLE_ID"]}'
```

- Pass `mobile` instead of `email` for an SMS. The number must be in international format, such as `+27821234567`.
- The user cannot give roles that hold more than they hold themselves.
- Guards do not need an invitation. A guard joins with the guard role the first time they sign in, with their South African ID number, on a device linked to the organization.
- Default roles, from least to most access: guard, supervisor, operator, manager, admin, owner. https://vigilsecure.co.za/documentation/concepts/roles/ lists what each can do.

## Devices

Linking a device to an organization is done by scanning the QR code on the device's screen, in the console. You cannot do it for the user. Once linked, see [devices.md](devices.md).

## Agents

The organization's own AI agents run inside Vigil, on schedules and in chats. To set one up, the user creates it under Directory, Agents in the console and gives it instructions and roles. You can draft those instructions. See https://vigilsecure.co.za/documentation/concepts/agents/.
