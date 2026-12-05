# The gate register

At a gate, guards record each vehicle and each person on foot going in or out. Each record is a message of kind `vehicle` or `person` in a chat, usually one group chat per gate. Guards capture them in the guard app by scanning the licence disc and the driver's ID card or driver's licence. You read the register; you do not write to it.

The user sees only the chats they are in. If they are not in the gate's chat, say so.

## Read the register

```sh
python3 scripts/gql.py 'query ($id: UUID!, $after: DateTime, $before: DateTime) { communication { channel(id: $id) { name messages(filter: { kinds: [vehicle, person], after: $after, before: $before }, paging: { page_limit: 100 }) { items { id kind sentAt author { actor { displayName } } content { ... on VehicleContent { direction reason passengerCount enteredAt exitedAt registration { plate make model colour discExpiresOn source } driver { __typename number source } } ... on PersonContent { direction reason enteredAt exitedAt document { __typename number source } } } } } } } }' '{"id": "CHAT_ID", "after": "2026-12-01T00:00:00Z", "before": "2026-12-02T00:00:00Z"}'
```

- `direction` is `in` or `out`.
- An exit is linked to its entry: the latest entry with the same plate, or the same document number for a person, in the 48 hours before. On an entry, `exitedAt` is set once the vehicle or person has left. On an exit, `enteredAt` is when they came in.
- A vehicle or person is still on site when their entry has no `exitedAt`.
- `source` is `scan` when the detail was read from a barcode and `typed` when the guard typed it. Say which when it matters, because typed details can contain mistakes.
- `discExpiresOn` in the past means the licence disc had expired.
- Page through with `paging: { page_no: 2, page_limit: 100 }` until a page comes back short.

More detail on a document, by type:

```graphql
driver {
  __typename
  number
  ... on SaDriversLicenceDocument { surname initials validTo vehicleCodes }
  ... on SaIdCardDocument { surname names }
  ... on PassportDocument { country }
}
```

Look up the exact fields of each document type in the schema before you use them.

## Personal information

The register holds visitors' names, identity numbers and number plates. Give the user what they asked for and no more. In a summary, prefer counts and plates to identity numbers, and never copy the register into files or services the user did not ask for.
