# Web versions of the skills

Each file here is one skill as a single Markdown file, for people who use an AI chat in the browser (Claude.ai, ChatGPT, Gemini) instead of the desktop setup. Nothing to install.

| File | Skill |
| :--- | :--- |
| [`clover-cellular-call-list.md`](./clover-cellular-call-list.md) | Clover cellular data merchant list into a Zoho Desk call list with phones and Wireless Manager history |
| [`korean-pos-merchant-support.md`](./korean-pos-merchant-support.md) | Polite, step-by-step Korean SMS/KakaoTalk and email messages for merchants |
| [`menu-ai-converter.md`](./menu-ai-converter.md) | Menu photos, PDFs or ordering pages into a MenuVisualizer menu JSON plus an audit report |
| [`zoho-desk-ticket-writer.md`](./zoho-desk-ticket-writer.md) | Zoho Desk POS tickets (Menu, Call Log, Tech, Admin) from rough notes |

## How to use

1. Download the file (open it on GitHub, then **Download raw file**).
2. Then either:
   - **One chat:** attach the file to a new chat, say *"Follow the instructions in this file"*, and paste your notes.
   - **Every chat:** create a Project (Claude.ai / ChatGPT) or Gem (Gemini) and paste the whole file into its custom instructions.

If a skill uses scripts on the desktop, its web file says which steps the AI should do itself instead.

These files are generated from `skills/<name>/SKILL.md` by `build_web.py`; don't edit them here.
