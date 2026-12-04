# IDE & Agent Integrations (Antigravity, Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Codex CLI)

ResearchPilot v2 exposes a **zero-dependency stdio MCP server** (`python3 -m researchpilot.mcp_server`) and **9 methodological skills** (`plugin/skills/`) that work across all major AI IDEs and CLIs.

---

## One-Command Auto-Installer (Dry-Run First)

Preview the exact configuration for any IDE without modifying files:

```bash
# Preview Antigravity config (MCP + 9 methodological skills)
python3 -m researchpilot install-ide --target antigravity --install-skills

# Preview all supported IDEs
python3 -m researchpilot install-ide --target all
```

Apply non-destructively (merges into your existing config and writes a `.bak` backup if the file already exists):

```bash
# Antigravity (MCP + skills)
python3 -m researchpilot install-ide --target antigravity --install-skills --apply

# Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Codex CLI
python3 -m researchpilot install-ide --target claude --install-skills --apply
python3 -m researchpilot install-ide --target cursor --install-skills --apply
python3 -m researchpilot install-ide --target vscode --apply
python3 -m researchpilot install-ide --target windsurf --install-skills --apply
python3 -m researchpilot install-ide --target gemini --install-skills --apply
python3 -m researchpilot install-ide --target codex --install-skills --apply
```

> **Windows tip**: pass `--python python` (or your full `python.exe` path) and optionally `--email you@university.edu` to enable the OpenAlex/CrossRef polite pool and Unpaywall automatically.
>
> ```powershell
> python -m researchpilot install-ide --target antigravity --python python --email you@university.edu --install-skills --apply
> ```

---

## Workspace-Ready Configs Included in This Repo

Opening this repository directly in a supported IDE automatically exposes the MCP server via workspace configs:

| IDE / Agent | Workspace Config Included | Global Config Path | Skills Support |
| --- | --- | --- | --- |
| **Antigravity** | [`.agent/mcp_config.json`](../.agent/mcp_config.json) | `~/.gemini/antigravity/mcp_config.json` | `~/.gemini/antigravity/skills/` (or Customizations → Skills) |
| **Claude Code** | [`.mcp.json`](../.mcp.json) + [`.claude-plugin/plugin.json`](../.claude-plugin/plugin.json) | `~/.claude.json` | `~/.claude/skills/` or Plugin (`plugin/skills/`) |
| **Cursor** | [`.cursor/mcp.json`](../.cursor/mcp.json) | `~/.cursor/mcp.json` | `~/.cursor/skills/` |
| **VS Code (Copilot)** | [`.vscode/mcp.json`](../.vscode/mcp.json) | User `mcp.json` (`%APPDATA%\Code\User\mcp.json` on Windows) | Uses MCP tools natively |
| **Windsurf** | — | `~/.codeium/windsurf/mcp_config.json` | `~/.codeium/windsurf/skills/` |
| **Gemini CLI** | [`.gemini/settings.json`](../.gemini/settings.json) | `~/.gemini/settings.json` | `~/.gemini/skills/` |
| **Codex CLI** | — | `~/.codex/config.toml` | `~/.codex/skills/` |

---

## Manual Copy-Paste Snippets

### Antigravity / Claude Code / Cursor / Windsurf / Gemini CLI

Add under `mcpServers`:

```json
{
  "mcpServers": {
    "researchpilot": {
      "command": "python3",
      "args": ["-m", "researchpilot.mcp_server"],
      "env": {
        "PYTHONPATH": "/ABSOLUTE/PATH/TO/ResearchPilot-Skills",
        "RESEARCHPILOT_EMAIL": "you@university.edu"
      }
    }
  }
}
```

### VS Code (`.vscode/mcp.json` or User `mcp.json`)

```json
{
  "servers": {
    "researchpilot": {
      "type": "stdio",
      "command": "python3",
      "args": ["-m", "researchpilot.mcp_server"],
      "env": {
        "PYTHONPATH": "/ABSOLUTE/PATH/TO/ResearchPilot-Skills",
        "RESEARCHPILOT_EMAIL": "you@university.edu"
      }
    }
  }
}
```

### Codex CLI (`~/.codex/config.toml`)

```toml
[mcp_servers.researchpilot]
command = "python3"
args = ["-m", "researchpilot.mcp_server"]

[mcp_servers.researchpilot.env]
PYTHONPATH = "/ABSOLUTE/PATH/TO/ResearchPilot-Skills"
RESEARCHPILOT_EMAIL = "you@university.edu"
```
