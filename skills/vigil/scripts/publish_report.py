"""Publish an HTML page as a report, or replace the page of a report that exists.

Usage: publish_report.py --org ORGANIZATION_ID PAGE.html TITLE [DESCRIPTION]
       publish_report.py --replace ARTIFACT_ID PAGE.html [TITLE] [DESCRIPTION]
"""

import sys

from vigil import fail, graphql, upload

REPORT = "query ($id: UUID!) { artifacts { artifact(id: $id) { organizationId } } }"
CREATE = """mutation ($org: UUID!, $input: CreateReportInput!) {
  artifacts { report { create(organizationId: $org, input: $input) { id } } }
}"""
UPDATE = """mutation ($id: UUID!, $input: UpdateReportInput!) {
  artifacts { report { update(id: $id, input: $input) { id } } }
}"""

arguments = sys.argv[1:]
if len(arguments) < 3 or len(arguments) > 5 or arguments[0] not in ("--org", "--replace"):
    sys.exit(__doc__)
target, record_id, path = arguments[:3]
details = dict(zip(("title", "description"), arguments[3:]))
if target == "--org" and not details.get("title"):
    fail("give the report a title")
try:
    with open(path, "rb") as file:
        page = file.read()
except OSError as error:
    fail(f"{path} could not be read: {error.strerror}")

if target == "--org":
    asset_id = upload(record_id, page, "text/html")
    report_id = graphql(CREATE, {"org": record_id, "input": details})["artifacts"]["report"]["create"]["id"]
    graphql(UPDATE, {"id": report_id, "input": {"assetId": asset_id}})
else:
    found = graphql(REPORT, {"id": record_id})["artifacts"]["artifact"]
    if not found:
        fail("there is no such report, or you may not see it")
    report_id = record_id
    asset_id = upload(found["organizationId"], page, "text/html")
    graphql(UPDATE, {"id": report_id, "input": {**details, "assetId": asset_id}})
print("published", report_id)
