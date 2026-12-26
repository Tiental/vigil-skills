# Chats and messages

A chat is a channel. A direct chat has exactly two participants; a group has any number and usually a name. The user sees only the chats they are in, and so do you.

Every message has a `kind`: `text`, `voice_note`, `photo`, `video`, `audio`, `file`, `voice_call`, `beacon_scan`, `patrol_request`, `vehicle`, `person`, `location`, `panic`, `panic_ended` or `artifact_discussion`.

## List the user's chats

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { channels(paging: { page_limit: 50 }) { items { id name kind participantCount lastMessageAt participants { actor { id displayName } } } } } } }' '{"org": "ORGANIZATION_ID"}'
```

A direct chat has no `name`; name it by its other participant.

## Read a chat

Newest first, 25 at a time:

```sh
python3 scripts/gql.py 'query ($id: UUID!) { communication { channel(id: $id) { name messages(paging: { page_limit: 25 }) { items { id kind sentAt author { kind actor { displayName } label } content { ... on TextContent { text } ... on VoiceNoteContent { transcript } ... on PhotoContent { caption } ... on BeaconScanContent { scannedAt beacon { name } } } } } } } }' '{"id": "CHAT_ID"}'
```

- `author.kind` is `user`, `agent`, `device`, `system` or `webhook`.
- `filter: { after: "...", before: "...", kinds: [beacon_scan] }` narrows by time and kind. Times are ISO 8601 with a time zone.
- `paging: { page_no: 2, page_limit: 25 }` reads further back.
- A voice note carries a transcript made by Vigil. Quote it as a transcript, not as the person's exact words.

## Search messages

```sh
python3 scripts/gql.py 'query ($org: UUID!, $query: String!) { communication { search(organizationId: $org, query: $query) { items { text message { id channelId sentAt author { actor { displayName } } } } } } }' '{"org": "ORGANIZATION_ID", "query": "generator"}'
```

## Post a message

Get the user's go-ahead first, and show them the text. You post as them, under their name.

```sh
python3 scripts/say.py --to CHAT_ID <<'MESSAGE'
The north gate is locked.
MESSAGE
```

- The quoted here-document keeps quotes, dollar signs and new lines as written.
- Messages are plain text, at most 8,000 characters. Markdown is not rendered.
- Keep it short. Guards read on a phone during a shift.
- It prints `posted` and the message id, or `failed:` and the reason. After `failed`, fix the cause before you try again, so the same message is not sent twice.

## Send a file or photo

```sh
python3 scripts/send_file.py --to CHAT_ID /path/to/patrols-november.csv "Patrols in November, one row per patrol"
```

It takes `jpg`, `png`, `webp`, `gif` and `heic`, which are posted as photos, and `pdf`, `csv`, `txt`, `md`, `html`, `json`, `zip` and `mp3`, which are posted as files under their own name. A file can be at most 25 MB. The second argument is the caption.

## Open a direct chat

A direct chat that already exists is returned instead of a new one. People and agents are both added by their `actorId`, which is not their user or agent id.

```sh
python3 scripts/gql.py 'mutation ($org: UUID!, $actor: UUID!) { communication { channel { create(organizationId: $org, input: { kind: direct, actorIds: [$actor] }) { id } } } }' '{"org": "ORGANIZATION_ID", "actor": "ACTOR_ID"}'
```

Find a person by name:

```sh
python3 scripts/gql.py 'query ($org: UUID!, $name: String!) { directory { organization(id: $org) { members(filter: { search: $name }) { items { actorId userId name roles { name } } } } } }' '{"org": "ORGANIZATION_ID", "name": "Sipho"}'
```

And the organization's agents:

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { agentMemberships { items { actorId agent { id name description } } } } } }' '{"org": "ORGANIZATION_ID"}'
```

## Ask an agent

Every organization has an agent called Operations, and may have more. Posting in a direct chat with an agent wakes it, and it answers in that chat a little later. In a group, an agent answers only when it is mentioned. Reading the chat again after half a minute shows its answer.
