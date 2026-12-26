"""Upload a file and post it in a chat. An image is posted as a photo, anything else as a file.

Usage: send_file.py --to CHAT_ID PATH [CAPTION]
"""

import os
import sys

from vigil import destination, fail, graphql, post, upload

CHANNEL = "query ($id: UUID!) { communication { channel(id: $id) { organizationId } } }"

BY_ENDING = {
    ".csv": "text/csv",
    ".heic": "image/heic",
    ".html": "text/html",
    ".json": "application/json",
    ".md": "text/markdown",
    ".mp3": "audio/mpeg",
    ".pdf": "application/pdf",
    ".txt": "text/plain",
    ".zip": "application/zip",
}


def image_type(content):
    """The type an image's first bytes show, so its name does not matter."""
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp"
    if content[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return None


channel, arguments = destination(sys.argv[1:])
if not arguments:
    fail("give the path of the file to send")
path = arguments[0]
caption = {"caption": arguments[1]} if len(arguments) > 1 and arguments[1] else {}
if not os.path.isfile(path):
    fail(f"there is no file at {path}")
with open(path, "rb") as file:
    content = file.read()
name = os.path.basename(path)
mime_type = image_type(content) or BY_ENDING.get(os.path.splitext(name)[1].lower())
if not mime_type:
    fail(
        f"{name} is not a type that can be sent: a JPEG, PNG, WebP or GIF image under any name, "
        f"or a file ending in {', '.join(sorted(ending[1:] for ending in BY_ENDING))}"
    )
chat = graphql(CHANNEL, {"id": channel})["communication"]["channel"]
if not chat:
    fail("there is no such chat, or you are not in it")
media_id = upload(chat["organizationId"], content, mime_type)
if mime_type.startswith("image/"):
    post(channel, {"photo": {"mediaId": media_id, **caption}})
else:
    post(channel, {"file": {"mediaId": media_id, "filename": name, **caption}})
