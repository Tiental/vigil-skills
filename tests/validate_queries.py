"""Check every GraphQL document in the skills against a live Vigil API, without running any.

Usage: VIGIL_API_URL=... VIGIL_API_TOKEN=... python3 tests/validate_queries.py

Each document is sent next to a second, harmless operation, and the API is asked to run
only that one. It validates the whole request against its schema first, so an invalid
document comes back with its validation errors and a valid one is never executed.
"""

import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
HARMLESS = "query ValidateOnly { __typename }"
DOCUMENT = re.compile(r"gql\.py '((?:query|mutation|\{)[^']*)'|^([A-Z_]+) = \"{1,3}((?:query|mutation)[^\"]*)\"{1,3}", re.M)


def named(document):
    """Give an anonymous operation a name, so a second operation may sit beside it."""
    document = document.strip()
    if document.startswith("{"):
        return f"query Checked {document}"
    kind, rest = document.split(None, 1)
    return f"{kind} Checked {rest}"


def validate(document):
    request = urllib.request.Request(
        os.environ["VIGIL_API_URL"],
        data=json.dumps({"query": f"{named(document)} {HARMLESS}", "operationName": "ValidateOnly"}).encode(),
        headers={
            "Authorization": f"Bearer {os.environ['VIGIL_API_TOKEN']}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
    except urllib.error.HTTPError as error:
        body = error.read()
    return [error["message"] for error in json.loads(body).get("errors", [])]


failures = 0
checked = 0
for path in sorted(ROOT.glob("skills/**/*")):
    if path.suffix not in (".md", ".py"):
        continue
    for match in DOCUMENT.finditer(path.read_text()):
        document = match.group(1) or match.group(3)
        if "__schema" in document:
            continue
        checked += 1
        problems = validate(document)
        if problems:
            failures += 1
            print(f"{path.relative_to(ROOT)}: {document[:70]}…")
            for problem in problems:
                print(f"  {problem}")
print(f"{checked} documents checked, {failures} invalid")
sys.exit(1 if failures else 0)
