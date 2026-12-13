"""Send one query or mutation to the Vigil GraphQL API.

Usage: gql.py 'QUERY' ['{"variable": "value"}']

Reads VIGIL_API_URL (for example https://vigilsecure.co.za/api/graphql) and
VIGIL_API_TOKEN (a personal access token) from the environment.
Prints the JSON response. Check its `errors` array.
"""

import json
import os
import sys
import urllib.error
import urllib.request

missing = [name for name in ("VIGIL_API_URL", "VIGIL_API_TOKEN") if not os.environ.get(name)]
if missing:
    sys.exit(f"Set {' and '.join(missing)} first. See https://vigilsecure.co.za/documentation/setup/use-vigil-with-ai/")
if len(sys.argv) < 2:
    sys.exit(__doc__)

request = urllib.request.Request(
    os.environ["VIGIL_API_URL"],
    data=json.dumps(
        {"query": sys.argv[1], "variables": json.loads(sys.argv[2]) if len(sys.argv) > 2 else None}
    ).encode(),
    headers={
        "Authorization": f"Bearer {os.environ['VIGIL_API_TOKEN']}",
        "Content-Type": "application/json",
    },
)
try:
    with urllib.request.urlopen(request, timeout=30) as response:
        print(response.read().decode())
except urllib.error.HTTPError as error:
    print(error.read().decode())
except (urllib.error.URLError, TimeoutError) as error:
    sys.exit(f"{os.environ['VIGIL_API_URL']} could not be reached: {error}")
