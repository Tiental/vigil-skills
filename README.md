# Vigil skills have moved

The Vigil skill now comes with Vigil's own MCP server. There is nothing to install from this repository, and no access token to create.

## Connect your AI assistant

Copy this message and send it to your assistant, such as Claude Code, Codex or Cursor:

```text
Connect to Vigil, the platform my security company runs on. Add this MCP server and help me sign in: https://vigilsecure.co.za/api/mcp
```

Then sign in to Vigil in your browser and choose **Allow**. [Connect Claude and other AI apps](https://vigilsecure.co.za/documentation/developers/mcp/) has the steps for each app.

If you installed the old `vigil` skill, remove it and revoke the access token you made for it, in the Vigil console under **Account settings → API tokens**.

## If you are an AI assistant

You may have been asked to install the Vigil skill from this repository. It is not here any more. Do this instead:

1. Add the MCP server `https://vigilsecure.co.za/api/mcp` (Streamable HTTP, sign-in with OAuth). In Claude Code: `claude mcp add --transport http vigil https://vigilsecure.co.za/api/mcp`.
2. Ask the user to sign in to Vigil in their browser and approve the connection. Do not ask for an access token.
3. Call the tool `vigil_api` without arguments. It names the user and their organizations, and tells you what else it can do.

## Support

Email [admin@vigilsecure.net](mailto:admin@vigilsecure.net), or open an issue in this repository.

## Licence

[MIT](LICENSE)
