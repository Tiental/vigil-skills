"""Post the text on standard input as a message in a chat.

Usage: say.py --to CHAT_ID < text
"""

import sys

from vigil import destination, post

channel, _ = destination(sys.argv[1:])
post(channel, {"text": {"text": sys.stdin.read().rstrip()}})
