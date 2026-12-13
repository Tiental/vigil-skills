# Reports: artifacts and share links

An artifact is a finished page published to an organization, such as a patrol report. People in the organization read it under Artifacts in the console. A share link lets somebody outside the organization, such as a client, open one artifact without signing in.

## Permissions

`artifact:read` to list and open, `artifact:create` to publish, `artifact:update` to replace, `artifact:archive` to retire, `artifact:share` to create and revoke public links.

## List artifacts

```sh
python3 scripts/gql.py 'query ($org: UUID!) { directory { organization(id: $org) { artifacts(paging: { page_limit: 50 }) { items { id title description createdAt updatedAt createdBy { displayName } } } } } }' '{"org": "ORGANIZATION_ID"}'
```

## Write the page

An artifact's page is one self-contained HTML document.

- It is shown in a sandbox that cannot load anything over the network. Inline all CSS in a `<style>` element, embed images as `data:` URIs, and do not link to external fonts, scripts or stylesheets.
- Keep it under 2 MB.
- It should read well on a phone and print cleanly.
- Put the organization's name, the site, the period covered and when the report was generated at the top. State times with their time zone.
- Build it only from what you read from Vigil. Do not fill gaps with guesses; say what is missing.

Write the page to a file first and show the user before you publish it.

## Publish

Build the variables from the file, so the HTML is escaped correctly:

```sh
python3 -c 'import json,sys; print(json.dumps({"org": sys.argv[1], "input": {"title": sys.argv[2], "description": sys.argv[3], "html": open(sys.argv[4]).read()}}))' ORGANIZATION_ID "Rosebank Mall patrols, 1 to 7 December" "Every patrol, who walked it and what was missed" report.html > variables.json
python3 scripts/gql.py 'mutation ($org: UUID!, $input: CreateArtifactInput!) { artifacts { artifact { create(organizationId: $org, input: $input) { id title } } } }' "$(cat variables.json)"
```

The title is 1 to 200 characters and the description at most 1,000.

To replace a report with a corrected version, update it. Its share links then show the new page:

```sh
python3 scripts/gql.py 'mutation ($id: UUID!, $input: UpdateArtifactInput!) { artifacts { artifact { update(id: $id, input: $input) { id updatedAt } } } }' "$(cat variables.json)"
```

Here `variables.json` holds `{"id": "ARTIFACT_ID", "input": {"html": "..."}}`.

## Share with a client

A share link is public: anyone who has it can open the page. Get the user's go-ahead, and tell them the link when it is made.

```sh
python3 scripts/gql.py 'mutation ($id: UUID!, $input: ShareArtifactInput) { artifacts { share { create(artifactId: $id, input: $input) { id url expiresAt label } } } }' '{"id": "ARTIFACT_ID", "input": {"label": "Acme Mall, weekly", "expiresAt": "2027-01-04T00:00:00Z"}}'
```

- Without `expiresAt` the link lasts 30 days. The longest allowed is 90 days.
- The label is for the organization's own records: who the link is for.
- The link always shows the artifact's latest page, and stops working when it expires, is revoked, or the artifact is archived.

Existing links, and revoking one:

```sh
python3 scripts/gql.py 'query ($id: UUID!) { artifacts { artifact(id: $id) { title shares { id label url expiresAt revokedAt } } } }' '{"id": "ARTIFACT_ID"}'
python3 scripts/gql.py 'mutation ($id: UUID!) { artifacts { share { revoke(id: $id) { id revokedAt } } } }' '{"id": "SHARE_ID"}'
```

## Archive

```sh
python3 scripts/gql.py 'mutation ($id: UUID!) { artifacts { artifact { archive(id: $id) { id archivedAt } } } }' '{"id": "ARTIFACT_ID"}'
```

Archiving hides the artifact from lists and stops its share links.

## Regular reports

You run only when the user asks. A report every Monday morning is a job for one of the organization's own agents inside Vigil, which can publish artifacts on a schedule. Offer to write the instructions for that agent. See https://vigilsecure.co.za/documentation/examples/client-reports/.
