import re
from pathlib import Path

import pytest

from slack_personal_mcp import __version__
from slack_personal_mcp.server import mcp

pytestmark = pytest.mark.anyio

ROOT = Path(__file__).parent.parent
READMES = [(ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "README.ru.md")]
TOOLS_DOC = (ROOT / "docs" / "tools.md").read_text(encoding="utf-8")
MANIFEST_SCOPES = set(re.findall(r"^\s+- ([a-z.]+:[a-z.]+)$", (ROOT / "slack-app-manifest.yaml").read_text(), re.M))
TOOL_ROWS = re.findall(r"^\| `(slack_\w+)\((.*?)\)` \| ([RWD]) \|.*\| (.*) \|$", TOOLS_DOC, re.M)


async def test_docs_list_every_tool_with_its_arguments_and_kind():
    tools = {t.name: t for t in await mcp.list_tools()}
    assert sorted(name for name, *_ in TOOL_ROWS) == sorted(tools)
    for name, args, kind, _ in TOOL_ROWS:
        schema = tools[name].input_schema
        required = set(schema.get("required", []))
        expected = [arg if arg in required else f"{arg}?" for arg in schema.get("properties", {})]
        assert (args.split(", ") if args else []) == expected, name
        hints = tools[name].annotations
        assert kind == ("R" if hints.read_only_hint else "D" if hints.destructive_hint else "W"), name


def test_manifest_has_every_scope_the_docs_name():
    named = {scope for *_, scopes in TOOL_ROWS for scope in re.findall(r"`([a-z][a-z.]*:[a-z.]+)`", scopes)}
    assert named <= MANIFEST_SCOPES
    assert re.search(r"^  token_rotation_enabled: false$", (ROOT / "slack-app-manifest.yaml").read_text(), re.M)


def test_version_matches_the_package():
    pyproject = re.search(r'^version = "(.+)"$', (ROOT / "pyproject.toml").read_text(), re.M).group(1)
    assert pyproject == __version__
    for readme in READMES:
        assert set(re.findall(r"slack-personal-mcp@v([\d.]+\d)", readme)) == {__version__}
