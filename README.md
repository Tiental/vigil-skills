# Vigil skills

Skills that teach an AI assistant to work with [Vigil](https://vigilsecure.co.za), the security operations platform for guarding companies. With them, an assistant such as Claude Code, Codex or Cursor can read and change your Vigil organization through the Vigil API: look up who is signed in at a site, summarise last night's patrols, request a patrol, post in a chat, or publish a report for a client.

The skills follow the open [Agent Skills](https://agentskills.io) format, so they work in any assistant that supports it.

## What is included

One skill, `vigil`, with a guide for each kind of task:

| Guide | What the assistant learns |
| --- | --- |
| `SKILL.md` | Credentials, making a request, finding fields in the schema, and the rules for making changes |
| `references/communication.md` | Reading chats, searching messages, posting a message, sending a file or photo |
| `references/devices.md` | Devices, where they are, their battery and signal, and who is signed in |
| `references/patrols.md` | Requesting a patrol, following the scans, finding missed checkpoints |
| `references/sign-ins.md` | Making a device ask for a sign-in, and signing a user out |
| `references/gate.md` | Reading the gate register of vehicles and people |
| `references/reports.md` | Publishing a report as an artifact and sharing it by link |
| `references/setup.md` | Adding sites and beacons, inviting people |

The scripts need Python 3 and nothing else.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), which finds the assistants on your computer:

```sh
npx skills add Tiental/vigil-skills
```

Add `-g` to install for every project instead of only the current one.

Or copy the folder yourself. For Claude Code:

```sh
git clone https://github.com/Tiental/vigil-skills.git
mkdir -p ~/.claude/skills
cp -r vigil-skills/skills/vigil ~/.claude/skills/vigil
```

Other assistants keep skills in their own folder, such as `~/.codex/skills` for Codex. Check your assistant's documentation.

## Connect it to your Vigil account

1. Create a personal access token in the Vigil console under **Account settings → API tokens**. See [Create an access token](https://vigilsecure.co.za/documentation/setup/use-vigil-with-ai/#step-1-create-an-access-token).
2. Set two environment variables where your assistant runs:

   ```sh
   export VIGIL_API_URL="https://vigilsecure.co.za/api/graphql"
   export VIGIL_API_TOKEN="vigil_pat_…"
   ```

3. Ask your assistant something, for example "Using Vigil, who is signed in at Rosebank Mall right now?"

A token can do everything you can do in Vigil, in every organization you belong to. Keep it out of chat messages and source control, give it a short expiry, and revoke it when you no longer need it. The skill tells the assistant to ask before it changes anything.

[Use Vigil with AI](https://vigilsecure.co.za/documentation/setup/use-vigil-with-ai/) has the full guide.

## For maintainers

`tests/validate_queries.py` checks every GraphQL document in the skills against a live Vigil API without running any of them:

```sh
VIGIL_API_URL=... VIGIL_API_TOKEN=... python3 tests/validate_queries.py
```

Run it before each change and after each Vigil release that changes the API.

## Support

Email [admin@vigilsecure.net](mailto:admin@vigilsecure.net), or open an issue in this repository.

## Licence

[MIT](LICENSE)
