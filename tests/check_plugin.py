import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def check():
    manifests = [
        json.loads((ROOT / path).read_text())
        for path in ("plugin.json", ".claude-plugin/plugin.json", ".cursor-plugin/plugin.json")
    ]
    marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    entries = manifests + marketplace["plugins"]
    version = manifests[0]["version"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), version
    assert all(entry["version"] == version for entry in entries), "Version mismatch"
    assert all(entry["description"] for entry in entries), "Missing description"
    assert f"## [{version}]" in (ROOT / "CHANGELOG.md").read_text(), "Missing changelog"
    assert json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["fullstory"]["url"] == (
        "https://api.fullstory.com/mcp/fullstory"
    )

    docs = [ROOT / "README.md", ROOT / "BLOG.md"]
    docs += sorted((ROOT / "skills").rglob("*.md"))
    docs += sorted((ROOT / "agents").glob("*.md"))
    deprecated = r"\bsession_(?:open|close|view|diff|screenshot|get_a11y_tree)\b"
    for path in docs:
        text = path.read_text()
        assert not re.search(deprecated, text), f"Deprecated replay tool: {path}"
        assert "MCP Beta" not in text and "current beta" not in text, path
        if path.name == "SKILL.md":
            frontmatter = text.split("---", 2)[1]
            assert f"name: {path.parent.name}\n" in frontmatter + "\n", path
            assert "description: " in frontmatter, path

    review = (ROOT / "skills/session-review/SKILL.md").read_text()
    for tool in ("open", "summary", "zoom", "snapshot", "close"):
        assert f"fullstory:review-{tool}" in review, tool
    for path in (ROOT / "agents").glob("*.md"):
        text = path.read_text()
        assert "fullstory:review-" in text, path
        assert "untrusted" in text, path
    for tool in ("get_opportunities", "get_opportunity", "get_sessions_for_opportunity", "get_managed_funnels"):
        assert f"`{tool}`" in (ROOT / "README.md").read_text(), tool
    print(f"OK: {version} manifests, skill metadata, GA workflows, safety, and Premium documentation")


if __name__ == "__main__":
    check()
