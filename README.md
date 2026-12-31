<div align="center">

<a href="https://github.com/oviron/slack-personal-mcp"><img src="https://raw.githubusercontent.com/oviron/oviron/main/brand/banner-slack-personal-mcp.jpg" alt="slack-personal-mcp: MCP server that works in Slack with your own user token" width="100%"></a>

**English** · [Русский](README.ru.md)

<p>
  <a href="https://github.com/oviron/slack-personal-mcp/releases/latest"><img src="https://img.shields.io/github/v/release/oviron/slack-personal-mcp?style=flat-square&color=F26BA8&logo=github" alt="Latest release"></a>
  <a href="https://github.com/oviron/slack-personal-mcp/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/oviron/slack-personal-mcp/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI" alt="CI status"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-162B3D?style=flat-square&logo=python&logoColor=white" alt="Python 3.10 or newer">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/oviron/slack-personal-mcp?style=flat-square&color=2B6CB0" alt="MIT license"></a>
</p>

</div>

# slack-personal-mcp

An [MCP](https://modelcontextprotocol.io) server that lets an AI agent work in Slack with your
own user token (`xoxp-`). Messages, files, reactions and status changes come from you, without
the "via app" badge a bot token adds. It runs over stdio on your computer.

It is for a person who wants their own token on their own machine. The
[official Slack MCP server](https://docs.slack.dev/ai/slack-mcp-server) is a hosted service with
OAuth and admin approval.

**Status:** beta. Needs Python 3.10 or newer; works on macOS, Linux and Windows (CI runs on
Linux and Windows).

## Example

> **You:** What is the last message in #releases? Answer in the thread that I reviewed the notes
> and fixed two typos.

The agent reads the channel with `slack_read_channel`:

```json
{"messages": [{"ts": "1729612345.123456", "text": "Can you review the release notes?",
  "time": "2024-10-22T15:52:25.123456+00:00", "user_id": "U0456", "user_name": "jane"}],
 "next_cursor": "", "has_more": false}
```

and, once you approve the call in your client, answers as you with `slack_send_message`:

```json
{"workspace": "acme", "channel_id": "C0123ABCD", "thread_ts": "1729612345.123456",
 "text": "Reviewed, two typos fixed."}
```

A draft that reads like a machine wrote it is refused before it leaves your computer:

```text
REFUSED - rewrite the text before sending.
ERRORS (must fix):
  - typography at [9:10]: '—'; em dash (—) -> use "-" or split the sentence
```

The workspace, people and ids are made up; the answers are the server's own.

## What it reads and what it changes

The server sees what your token sees: channels you can open, private channels and DMs you are
in, files, people and search, within the scopes you give the Slack app. By default it can also
post, edit and delete your messages, react, set your status, move read markers and upload or
download files. Two settings narrow that:

| Setting | Effect |
|---|---|
| `SLACK_READ_ONLY=1` | Only the 19 reading tools exist. The 11 tools that change Slack or local files are not registered at all |
| `SLACK_WRITE_CHANNELS=C0123ABCD,U0456EFGH` | Writes go only to the listed conversations and people; anything else is refused before a request to Slack. It does not cover `slack_set_status` and `slack_download_file`, which have no target conversation |

Also always on:

- Every tool that touches Slack takes an explicit `workspace` alias, so a read or a send never
  lands in the wrong workspace by default.
- Only your own messages can be edited or deleted, even if your token is an admin's.
- Uploads and downloads stay inside your home and temp folders (or `SLACK_FILE_ROOTS`). Hidden
  files such as `.env` and `~/.ssh` are refused.
- A send that failed halfway is not repeated blindly: the error says the outcome is unknown.

The MCP client, not this server, asks you before a tool runs. Tools carry read-only and
destructive hints, so a client can ask only for writes. Keep approval on for writes and
uploads. What the tools return goes to your client and its model.

## Install

You need [uv](https://docs.astral.sh/uv/) and git.

### 1. Create a Slack app and get a token

Each workspace needs its own Slack app.

1. At <https://api.slack.com/apps> choose **Create New App**, then **From an app manifest**, pick
   the workspace and paste [`slack-app-manifest.yaml`](slack-app-manifest.yaml).
2. **Install to Workspace**. Workspaces that need admin approval for apps ask an admin first.
3. Copy the **User OAuth Token** (`xoxp-...`) from **OAuth & Permissions**.

The manifest asks for every scope the tools use. Remove the ones you don't need before
installing; the matching tools then fail with `missing_scope`.
[docs/tools.md](docs/tools.md) lists the scopes of each tool. `channels:write` and
`groups:write` are only for `slack_mark_read`, but they also allow managing channels, so leave
them out if you don't need it.

### 2. Save the token

```bash
mkdir -p ~/.config/slack-personal-mcp
touch ~/.config/slack-personal-mcp/.env
chmod 600 ~/.config/slack-personal-mcp/.env
```

Put one line per workspace into that file:

```dotenv
SLACK_USER_TOKEN_ACME=xoxp-...
SLACK_USER_TOKEN_SIDE_PROJECT=xoxp-...
```

The end of the name becomes the alias: `acme`, `side-project`. `SLACK_READ_ONLY` and the other
[settings](#configuration) can go into the same file.

### 3. Add the server to your client

**Claude Code**

```bash
claude mcp add --scope user --env SLACK_ENV_FILE="$HOME/.config/slack-personal-mcp/.env" --transport stdio slack-personal -- \
  uvx --from git+https://github.com/oviron/slack-personal-mcp@v0.3.1 slack-personal-mcp
```

**Claude Desktop** (Settings → Developer → Edit Config, `claude_desktop_config.json`) and
**Cursor** (`~/.cursor/mcp.json`, or `.cursor/mcp.json` in a project)

```json
{
  "mcpServers": {
    "slack-personal": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/oviron/slack-personal-mcp@v0.3.1",
        "slack-personal-mcp"
      ],
      "env": { "SLACK_ENV_FILE": "/absolute/path/to/.config/slack-personal-mcp/.env" }
    }
  }
}
```

**Codex** (`~/.codex/config.toml`)

```toml
[mcp_servers.slack-personal]
command = "uvx"
args = ["--from", "git+https://github.com/oviron/slack-personal-mcp@v0.3.1", "slack-personal-mcp"]
env = { SLACK_ENV_FILE = "/absolute/path/to/.config/slack-personal-mcp/.env" }
```

`SLACK_ENV_FILE` must be an absolute path or start with `~`. If the client cannot find
`uvx`, put its full path (`which uvx`) into `command`.

### 4. Check

Restart the client and ask it to list your Slack workspaces. `slack_list_workspaces` shows whose
token each alias holds:

```json
{"workspaces": [{"workspace": "acme", "configured": true, "team": "Acme", "team_id": "T0123",
  "url": "https://acme.slack.com/", "user": "jane", "user_id": "U0456"}]}
```

<details>
<summary>Run from a clone</summary>

```bash
git clone https://github.com/oviron/slack-personal-mcp
cd slack-personal-mcp
uv sync
cp .env.example .env
chmod 600 .env
```

Put your tokens into this `.env`: the template is empty, and `server.py` does not look into
`~/.config/slack-personal-mcp`. If you already filled that file, copy it here instead of
`.env.example`, or point `SLACK_ENV_FILE` at it.

Use `/path/to/slack-personal-mcp/.venv/bin/python` as the command and
`/path/to/slack-personal-mcp/server.py` as its only argument
(`.venv\Scripts\python.exe` on Windows). `server.py` reads `.env` next to it, which git
ignores.

</details>

## Tools

30 tools: 19 read, 11 change something.

| | Read | Change |
|---|---|---|
| Messages | `slack_read_channel`, `slack_read_thread`, `slack_unread`, `slack_get_permalink`, `slack_get_reactions`, `slack_list_scheduled` | `slack_send_message`, `slack_edit_message`, `slack_delete_message`, `slack_schedule_message`, `slack_cancel_scheduled`, `slack_add_reaction`, `slack_remove_reaction`, `slack_mark_read` |
| Search | `slack_search_messages`, `slack_search` | |
| People and channels | `slack_find_user`, `slack_find_channel`, `slack_user_info`, `slack_channel_info`, `slack_list_usergroups` | `slack_set_status` |
| Files and canvases | `slack_file_info`, `slack_list_files`, `slack_read_canvas` | `slack_upload_file`, `slack_download_file` |
| Other | `slack_list_workspaces`, `slack_list_emoji`, `slack_lint` | |

[docs/tools.md](docs/tools.md) has the arguments and token scopes of every tool, and how
sending, paging, files, names and search behave.

## Style gate

Outgoing messages, edits, statuses, upload comments and file titles are checked before they are
sent:

- **Refused:** AI typography (em and en dash, ellipsis character, curly quotes, guillemets,
  non-breaking space, bullet character) and stock AI phrases, in English and Russian.
- **Refused unless `allow_promise=true`:** concrete promises and deadlines, such as "I will send
  it by Friday".

Code, URLs, mentions and quoted lines are not checked. `slack_lint` checks a draft without
sending it. `SLACK_STYLE_GATE=off` turns the gate off.

## Claude Code channel

The server can also push Slack messages from people you list into a running Claude Code session,
as a [channel](https://code.claude.com/docs/en/channels-reference). It is off unless the process
is started with `--channel`, and it needs an app-level token.
[docs/claude-code-channel.md](docs/claude-code-channel.md) covers setup, what reaches the session
and delivery limits.

## Configuration

Set these in the client's `env` or in the env file; the environment wins over the file.

| Variable | Meaning |
|---|---|
| `SLACK_USER_TOKEN_<ALIAS>` | User token for one workspace |
| `SLACK_ENV_FILE` | File with the tokens and any of these settings. From a clone the default is `.env` next to `server.py`; empty reads none |
| `SLACK_READ_ONLY` | `1` hides every tool that changes Slack or local files |
| `SLACK_WRITE_CHANNELS` | Comma-separated ids (`C...`, `D...`, `U...`) writes may target; a DM by user id needs that `U...` listed; unset allows any |
| `SLACK_FILE_ROOTS` | Folders, separated by `:` (`;` on Windows), that uploads read from and downloads write to; default home and temp |
| `SLACK_STYLE_GATE` | `off` sends without the style gate (default on) |
| `SLACK_APP_TOKEN_<ALIAS>` | App-level token (`xapp-`), only for the Claude Code channel |

## Limits

- Slack's API has no unread inbox like the app has. `slack_unread` looks only at the
  conversations you name.
- `slack_search` uses Slack's Real-time Search, which not every workspace offers.
  `slack_search_messages` is the classic search.
- Keep token rotation off; the manifest sets `token_rotation_enabled: false`. With rotation on,
  Slack issues `xoxe.xoxp-` tokens that expire after 12 hours, this server does not refresh
  them, and Slack does not let you turn rotation off again. An app with rotation on has to be
  replaced by a new one.
- Don't distribute one app to other workspaces: create one per workspace. An internal app is
  not subject to Slack's
  [May 2025 rate limits](https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps)
  for commercially distributed apps (one `conversations.history` call a minute).

## Update and uninstall

**Update:** replace the tag in the client config (`@v0.3.1`) with a newer one from
[Releases](https://github.com/oviron/slack-personal-mcp/releases) and restart the client. In a
clone run `git pull` and `uv sync`. If a new version needs new scopes, add them to the Slack
app, reinstall it and replace the token. [CHANGELOG.md](CHANGELOG.md) lists what changed.

**Uninstall:** `claude mcp remove slack-personal`, `codex mcp remove slack-personal`, or delete
the entry from the client's JSON. Then delete the tokens wherever you put them:
`~/.config/slack-personal-mcp`, `.env` in the clone, your own `SLACK_ENV_FILE`, or environment
variables. Messages you sent stay in Slack, downloaded files stay in `~/Downloads/slack`.

**Revoke the token:** removing the server does not do it. Revoke the app's authorization in
Slack as described in
[Slack's help](https://slack.com/help/articles/360003125231-Remove-apps-and-custom-integrations-from-your-workspace),
or call [`auth.revoke`](https://docs.slack.dev/reference/methods/auth.revoke) with the token.

## Troubleshooting

| Error | What to do |
|---|---|
| `Unknown Slack workspace ...; choose one of: none set` | No tokens were loaded: check that `SLACK_ENV_FILE` is an absolute path (or starts with `~`) and leads to the right file |
| `missing_scope` | Add the scope the error names under **User Token Scopes**, reinstall the app, replace the token |
| `not_in_channel` | Join the conversation in Slack first |
| `channel_not_found` | Check the id; private conversations and DMs need you to be a member |
| `invalid_auth`, `token_revoked`, `account_inactive` | Create a new user token and replace it in `.env` |
| `token_expired` | Token rotation is on and cannot be turned off: create a new app from the manifest and use its token |
| `not_allowed_token_type` | Use a user token (`xoxp-`), not a bot token |
| `ratelimited` | The server already waited for `Retry-After` within 30 seconds; try again later |
| `it may have been applied. Check Slack before retrying` | A send failed after it left your machine and was not retried; check the channel before sending again |
| `Slack channel off` in the MCP log | Check `SLACK_APP_TOKEN_<ALIAS>`, Socket Mode and the `message.im` user event; the line says what failed |
| `feature_not_enabled` from `slack_search` | Real-time Search is not available in this workspace; use `slack_search_messages` |

Changes to the code or `.env` take effect when the client restarts the server.

## Development

```bash
uv sync
uv run ruff check .
uv run ruff format --check .
uv run pytest -q      # offline, against a mocked Slack API
```

`tests/test_docs.py` fails when [docs/tools.md](docs/tools.md) no longer matches the tools or the
app manifest, or when the version in the README is out of date.

Releases are git tags; the package is not published to PyPI or the MCP Registry. To release, bump
the version in `pyproject.toml`, `src/slack_personal_mcp/__init__.py` and both READMEs, run
`uv lock`, update `CHANGELOG.md`, merge, tag `vX.Y.Z` on `main` and create a GitHub release.

[Contributing](https://github.com/oviron/.github/blob/main/CONTRIBUTING.md) ·
[Security](https://github.com/oviron/.github/blob/main/SECURITY.md)

## Related projects

- [zerro-mcp](https://github.com/oviron/zerro-mcp): Zerro envelope budgets on top of ZenMoney
- [yandex-station-mcp](https://github.com/oviron/yandex-station-mcp): speech and commands for Yandex Stations
- [xiaomi-cloud-mcp](https://github.com/oviron/xiaomi-cloud-mcp): Xiaomi Mi Home devices through the cloud
- [tuya-sharing-mcp](https://github.com/oviron/tuya-sharing-mcp): Tuya devices from Smart Life and Tuya Smart

## License

[MIT](LICENSE). This is an independent project, not made or endorsed by Slack.
