# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project follows
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.3.1] - 2026-12-31

### Added

- Russian README and this changelog. The tool reference moved to `docs/tools.md`, the channel
  guide to `docs/claude-code-channel.md`.

### Changed

- Moved to MCP Python SDK 2 (`mcp>=2.3,<3`). Tool errors still carry Slack's reason, and their
  text stays out of the logs. With `--channel` the server speaks only the handshake protocol,
  because the newer one cannot carry the channel.
- Updated Python and GitHub Actions dependencies.

### Fixed

- `~` in `SLACK_ENV_FILE` means the home folder. Before, the file was not found and the server
  started without tokens and without a word about it.

## [0.3.0] - 2026-11-27

### Added

- Claude Code channel: with `--channel` the server listens to Slack over Socket Mode and pushes
  direct messages from allowlisted people into the Claude Code session. It needs an app-level
  token (`SLACK_APP_TOKEN_<ALIAS>`) and the `message.im` user event.

### Changed

- File tools use one code path on macOS, Linux and Windows; `~/AppData` is off limits under the
  default roots, like `~/Library`.

## [0.2.3] - 2026-10-23

### Fixed

- JSON requests send `Content-Type` with `charset=utf-8`, so Slack no longer adds a
  `missing_charset` warning to sends, edits and other JSON calls.

## [0.2.2] - 2026-10-23

### Removed

- Publishing to PyPI and the MCP Registry: `server.json` and the Publish workflow. Releases are
  git tags, installed through uvx.

## [0.2.1] - 2026-10-22

### Added

- Packaging for PyPI and the MCP Registry (dropped in 0.2.2).

### Security

- The source distribution takes an explicit file list, so a build from a clone can never pack
  `.env`.

## [0.2.0] - 2026-10-22

New features need new user token scopes: add them and reinstall the Slack app.

### Added

- 16 more tools, 30 in total: edit and delete your own messages, schedule and cancel messages,
  permalinks, status, unread counts and read markers, user and channel info, user groups, custom
  emoji, reactions on a message, canvases, Real-time Search.
- `SLACK_READ_ONLY`, `SLACK_WRITE_CHANNELS` and `SLACK_FILE_ROOTS`; MCP tool annotations.
- Cursors and timestamp ranges for history and threads, message text from attachments and blocks,
  author names and ISO times, a one-hour directory cache, email and id lookup, search filters and
  pages, structured output.
- `reply_broadcast`, and a DM by user id in every writing tool.
- `slack-app-manifest.yaml` with token rotation off.
- Tests and CI; the server is now a Python package.

### Changed

- Messages are sent as standard Markdown by default, with link previews off.
- Uploads and downloads are limited to `SLACK_FILE_ROOTS`, hidden paths are refused, and downloads
  are atomic.
- The style gate skips code, URLs, mentions and quotes, knows Russian word forms and phrases, and
  gives the character position of each finding.
- Rate limits are retried; a send whose outcome is unknown is not. Errors say what to do, and
  search queries stay out of the logs.

## 0.1.0 - 2026-10-22

First version, not tagged: 14 tools in a single `server.py`, and a style gate that can be turned
off.

[Unreleased]: https://github.com/oviron/slack-personal-mcp/compare/v0.3.1...HEAD
[0.3.1]: https://github.com/oviron/slack-personal-mcp/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/oviron/slack-personal-mcp/compare/v0.2.3...v0.3.0
[0.2.3]: https://github.com/oviron/slack-personal-mcp/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/oviron/slack-personal-mcp/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/oviron/slack-personal-mcp/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/oviron/slack-personal-mcp/releases/tag/v0.2.0
