---
name: vigil
description: Read and change a Vigil security operations organization through its GraphQL API with a personal access token. Covers sites, beacons, devices and who is signed in on them, chats and messages, patrol requests, sign-in requests, sign-outs, gate entries and reports published as artifacts. Use when the user mentions Vigil or vigilsecure.net, or asks about their security company's guards, patrols, beacon scans, gate register, devices or client reports.
---

# Working with Vigil

Vigil is a security operations platform for guarding companies. A company's workspace is an organization. It holds sites, beacons (patrol checkpoints), devices (the handsets guards sign in on), chats, AI agents and artifacts (published reports). Everything guards do on shift, such as a beacon scan or a vehicle at the gate, is a message in a chat.

You work with Vigil through its GraphQL API, as the person whose personal access token you were given. You can do what they can do, in every organization they belong to, and nothing more.

Documentation for people is at https://vigilsecure.co.za/documentation/ and as plain text at https://vigilsecure.co.za/llms.txt.

## Credentials

Two environment variables must be set before you start:

- `VIGIL_API_URL` is the GraphQL endpoint, for example `https://vigilsecure.co.za/api/graphql`.
- `VIGIL_API_TOKEN` is a personal access token. It starts with `vigil_pat_`.

If either is missing, stop and ask the user to set it; https://vigilsecure.co.za/documentation/setup/use-vigil-with-ai/ explains how. Never ask them to paste the token into the conversation. Never print, store or send the token anywhere other than this API.

## Making a request

`scripts/gql.py` in this skill's folder sends one query or mutation and prints the JSON response. It needs Python 3 and nothing else. It takes the query, then the variables as JSON:

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { name } } }' '{"org": "ORGANIZATION_ID"}'
```

Put values in the variables, not in the query text. The paths in this skill are relative to the skill's folder; use its full path when you run a script from elsewhere.

## Start here: who you are and which organization

```sh
python3 scripts/gql.py '{ identity { id displayName ... on UserIdentity { membershipsOrganizations { organization { id name } roles { name } permissions } } } }'
```

- `identity` is `null` when the token is wrong, expired or revoked, or belongs to another Vigil host. Tell the user; do not retry.
- `permissions` lists what the user may do in that organization, as `resource:action`, such as `site:read`.
- When the user belongs to several organizations and has not said which one they mean, ask. Do not guess, and never act in more than one.

## Finding fields

Do not guess field names. The schema is the reference and it is always current. Fetch it once with one full introspection query, save it, and search the file:

```sh
python3 scripts/gql.py '{ __schema { queryType { name } mutationType { name } types { name kind description fields { name description args { name type { name kind ofType { name kind ofType { name kind ofType { name kind } } } } } type { name kind ofType { name kind ofType { name kind ofType { name kind } } } } } inputFields { name description type { name kind ofType { name kind ofType { name kind ofType { name kind } } } } } enumValues { name } } } }' > vigil-schema.json
```

Save it in a temporary folder, not in the user's project. Field descriptions say which permission a field needs and what its limits are.

## Where things are

- `identity` is the caller.
- `directory { organization(id: ...) }` holds one organization's `sites`, `beacons`, `devices`, `members`, `agentMemberships`, `artifacts`, `channels` and `roles`. All but `roles`, which is a plain list, return `{ items { ... } }` and take `filter`, `sort` and `paging: { page_no, page_limit }`.
- `infrastructure { site(id:) beacon(id:) device(id:) }` reads one record.
- `communication { channel(id:) message(id:) }` reads a chat or a message.
- Changes are grouped by area under the mutation root, such as `infrastructure`, `communication`, `artifacts` and `directory`, which holds `invitation` and `member`.

## Guides

Read the guide for the task before you start it. Each one has the queries, the permissions needed and the mistakes to avoid.

| Task | Guide |
| --- | --- |
| Read chats, post a message, send a file or photo | [references/communication.md](references/communication.md) |
| See devices, where they are and who is signed in | [references/devices.md](references/devices.md) |
| Ask a guard to patrol a site and follow the scans | [references/patrols.md](references/patrols.md) |
| Make a device ask for a sign-in, or sign a user out | [references/sign-ins.md](references/sign-ins.md) |
| Read the gate register: vehicles and people in and out | [references/gate.md](references/gate.md) |
| Publish a report and share it with a client | [references/reports.md](references/reports.md) |
| Add sites and beacons, invite people | [references/setup.md](references/setup.md) |

## Before you change anything

Reading is safe. Changes reach real people on shift, so:

- Say what you are about to do and get the user's go-ahead before you post a message, send a patrol request, send a device command, invite or remove somebody, create a share link or archive anything. One go-ahead covers the task they asked for, not later ones.
- A sign-in request sounds an alarm on a device. A sign-out ends somebody's session. A share link is public. Treat these with particular care.
- Do each change once. If a response is unclear, read the current state before you try again, so nothing is sent twice.

## Errors

- Check the `errors` array of every response, not only `data`. A response can carry errors with HTTP status 200.
- `FORBIDDEN`, or `null` where you expected data, means the user lacks the permission. Say which permission the field needs; do not look for another way.
- `UNAUTHENTICATED` means the token is no longer valid. Ask the user for a new one.
- `NOT_FOUND` means the record does not exist, is archived or belongs to another organization.
- `BAD_USER_INPUT` says what is wrong with the input. Fix it and send it again.
