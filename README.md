# CompanyAISkills

A private collection of reusable AI skills for daily POS merchant support work. Each skill is a folder under `skills/` with a `SKILL.md`, linked into Claude Code and other agents by `install.ps1`.

Company programs and scripts (Diff POS Menus, KwickPOS Image Downloader, Clover Customer Export) live in the separate **CompanyTools** repository.

## Getting Started

```powershell
# Link every skill in ./skills/ into %USERPROFILE%\.agents\skills and %USERPROFILE%\.claude\skills
.\install.ps1
```

The links are directory junctions, so edits in this repo show up immediately in every agent.

```powershell
# Check every SKILL.md (frontmatter name/description/version, README catalog entry)
python -m venv .venv; .venv\Scripts\pip install pytest
.venv\Scripts\pytest -q
```

## AI Skills (`skills/`)

| Skill | Version | Description |
| :--- | :--- | :--- |
| [`korean-pos-merchant-support`](./skills/korean-pos-merchant-support/SKILL.md) | `1.0.0` | Turns rough POS ISO agent notes into polite, step-by-step Korean SMS/KakaoTalk and email messages for older Korean business owners. Includes a plain-language hardware glossary and fills in missing troubleshooting steps. |
| [`zoho-desk-ticket-writer`](./skills/zoho-desk-ticket-writer/SKILL.md) | `1.0.0` | Writes Zoho Desk POS tickets (Menu, Call Log, Tech, Admin) from rough notes, with a copy-ready subject separate from the body. |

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
├── tests/                              # SKILL.md checks (pytest)
├── .agents/
│   └── rules/                          # Workspace-level agent rules
├── docs/                               # Maintenance notes
└── skills/                             # Reusable AI skills (one folder per skill)
    ├── korean-pos-merchant-support/
    └── zoho-desk-ticket-writer/
```
