"""Shared by say.py, send_file.py and publish_report.py: the Vigil API as the owner of the token."""

import json
import os
import sys
import urllib.error
import urllib.request

missing = [name for name in ("VIGIL_API_URL", "VIGIL_API_TOKEN") if not os.environ.get(name)]
if missing:
    sys.exit(f"Set {' and '.join(missing)} first. See https://vigilsecure.co.za/documentation/setup/use-vigil-with-ai/")

GRAPHQL_URL = os.environ["VIGIL_API_URL"]
AUTHORIZATION = {"Authorization": f"Bearer {os.environ['VIGIL_API_TOKEN']}"}
TIMEOUT_SECONDS = 30

POST = """mutation ($channel: UUID!, $input: PostMessageInput!) {
  communication { message { post(channelId: $channel, input: $input) { id } } }
}"""
UPLOAD_REQUEST = """mutation ($org: UUID!, $input: UploadRequestInput!) {
  asset { uploadRequest(organizationId: $org, input: $input) {
    uploadUrl method headers { name value } asset { id }
  } }
}"""
UPLOAD_CONFIRM = "mutation ($id: UUID!) { asset { uploadConfirm(id: $id) { status } } }"


def fail(reason):
    print(f"failed: {reason}")
    sys.exit(1)


def send(url, body=None, headers=None, method=None):
    """Return the status and body of one request, whatever its status."""
    request = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()
    except (urllib.error.URLError, TimeoutError) as error:
        fail(f"{url.split('?')[0]} could not be reached: {error}")


def graphql(query, variables):
    status, body = send(
        GRAPHQL_URL,
        json.dumps({"query": query, "variables": variables}).encode(),
        {**AUTHORIZATION, "Content-Type": "application/json"},
    )
    try:
        result = json.loads(body)
    except ValueError:
        fail(f"the API returned {status}")
    if result.get("errors"):
        fail(json.dumps(result["errors"]))
    return result["data"]


def destination(arguments):
    """Take the leading `--to CHAT_ID` off the arguments."""
    if arguments[:1] != ["--to"] or len(arguments) < 2:
        fail("start with --to and the id of the chat to post in")
    return arguments[1], arguments[2:]


def upload(organization, content, mime_type):
    """Store bytes as media in the organization and return the media id."""
    requested = graphql(
        UPLOAD_REQUEST,
        {
            "org": organization,
            "input": {"mimeType": mime_type, "sizeBytes": len(content)},
        },
    )["asset"]["uploadRequest"]
    status, _ = send(
        requested["uploadUrl"],
        content,
        {header["name"]: header["value"] for header in requested["headers"]},
        requested["method"],
    )
    if status >= 300:
        fail(f"the file could not be stored ({status})")
    media_id = requested["asset"]["id"]
    if graphql(UPLOAD_CONFIRM, {"id": media_id})["asset"]["uploadConfirm"]["status"] != "ready":
        fail("the upload was not confirmed")
    return media_id


def post(channel, content):
    message = graphql(POST, {"channel": channel, "input": {"content": content}})
    print("posted", message["communication"]["message"]["post"]["id"])
