# CompanyAISkills

A private collection of reusable AI skills for daily POS merchant support work. Each skill is a folder under `skills/` with a `SKILL.md`, linked into Claude Code and other agents by `install.ps1`.

Company programs and scripts (Diff POS Menus, KwickPOS Image Downloader, Clover Customer Export) live in the separate **CompanyTools** repository.

## Using a skill in a web browser (no install)

Use Claude.ai, ChatGPT or Gemini in the browser instead of the desktop setup? Download the skill's single file from the [`web/`](./web/) folder:

| Skill | Web file |
| :--- | :--- |
| `clover-cellular-call-list` | [`web/clover-cellular-call-list.md`](./web/clover-cellular-call-list.md) |
| `korean-pos-merchant-support` | [`web/korean-pos-merchant-support.md`](./web/korean-pos-merchant-support.md) |
| `menu-ai-converter` | [`web/menu-ai-converter.md`](./web/menu-ai-converter.md) |
| `zoho-desk-ticket-writer` | [`web/zoho-desk-ticket-writer.md`](./web/zoho-desk-ticket-writer.md) |

Then attach it to a chat and say *"Follow the instructions in this file"*, or paste it into a Project's (or Gem's) custom instructions so every chat uses it. See [`web/README.md`](./web/README.md) for step-by-step help.

## Getting Started (desktop)

### Install with `npx` (no clone needed)

```powershell
# Interactive: choose which skills to install globally
npx skills add cnb-ilee/CompanyAISkills -g

# Install all skills at once (no prompts, all detected agents)
npx skills add cnb-ilee/CompanyAISkills -g --all

# Install only specific skills
npx skills add cnb-ilee/CompanyAISkills -g --skill menu-ai-converter zoho-desk-ticket-writer

# Install all except specific skills
npx skills add cnb-ilee/CompanyAISkills -g --exclude clover-cellular-call-list

# List available skills without installing
npx skills add cnb-ilee/CompanyAISkills --list
```

*(Note: Omit `-g` to install only into the current project directory instead of globally.)*

### Link locally (for contributors)

```powershell
# Link every skill in ./skills/ into %USERPROFILE%\.agents\skills and %USERPROFILE%\.claude\skills
.\install.ps1
```

The links are directory junctions, so edits in this repo show up immediately in every agent.

```powershell
# After editing a SKILL.md, regenerate its web version in web/
python build_web.py

# Check every SKILL.md (frontmatter, README entry) and that web/ is up to date
python -m venv .venv; .venv\Scripts\pip install pytest
.venv\Scripts\pytest -q
```

## AI Skills (`skills/`)

| Skill | Version | Description |
| :--- | :--- | :--- |
| [`clover-cellular-call-list`](./skills/clover-cellular-call-list/SKILL.md) | `1.0.1` | Turns Clover's quarterly cellular data (Wireless Manager) merchant list into an Excel call list. Looks each MID up in Zoho Desk, checks the name, gathers phones from contacts and ticket comments, and summarizes the cellular on/off history. |
| [`korean-pos-merchant-support`](./skills/korean-pos-merchant-support/SKILL.md) | `1.0.0` | Turns rough POS ISO agent notes into polite, step-by-step Korean SMS/KakaoTalk and email messages for older Korean business owners. Includes a plain-language hardware glossary and fills in missing troubleshooting steps. |
| [`menu-ai-converter`](./skills/menu-ai-converter/SKILL.md) | `1.4.1` | Converts restaurant menu PDFs, photos and online ordering pages into a 4-tier menu JSON for MenuVisualizer in 4 phases (items, options, pricing, QA), plus an audit report of anything the owner must confirm. |
| [`zoho-desk-ticket-writer`](./skills/zoho-desk-ticket-writer/SKILL.md) | `2.1.0` | Writes Zoho Desk POS tickets (Menu, Call Log, Tech, Admin) from rough notes, with a copy-ready subject separate from the body. |

## Docs (`docs/`)

| Document | Description |
| :--- | :--- |
| [`TODO.md`](./docs/TODO.md) | Repository maintenance checklist and backlog items. |

## Project Structure

```text
CompanyAISkills/
├── AGENTS.md                           # Cross-agent instructions & guardrails
├── HANDOFF.md                          # Session handoff notes
├── README.md                           # Skill catalog & getting-started guide
├── install.ps1                         # Links skills into ~/.agents/skills and ~/.claude/skills
├── build_web.py                        # Generates web/<skill>.md from each SKILL.md
├── tests/                              # SKILL.md and web/ checks (pytest)
├── web/                                # Single-file skill versions for web chat users (generated)
├── .agents/
│   └── rules/                          # Workspace-level agent rules
├── docs/                               # Maintenance notes
└── skills/                             # Reusable AI skills (one folder per skill)
    ├── clover-cellular-call-list/
    ├── korean-pos-merchant-support/
    ├── menu-ai-converter/
    └── zoho-desk-ticket-writer/
```
