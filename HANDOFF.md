# Session handoff

Read this first in every new session; rewrite it at the end of a session when asked for a handoff.

Last updated: 2026-12-13

## Goal right now

Maintain the CompanyAISkills repo of reusable AI skills (`skills/`).
Standing constraints: see [AGENTS.md](AGENTS.md) — skills only (programs go to CompanyTools), no secrets or customer data, update [README.md](README.md) when skills change.

## Where things stand

- Branch: `main`. Repo renamed from `HelpfulScript` to `CompanyAISkills`.
- On 2026-12-13 the KwickPOS Image Downloader, Clover Customer Export, their tests, docs and the `.exe` release workflow moved to CompanyTools. Their history up to that point stays here.
- Earlier KwickPOS releases (`kwickpos-image-downloader-v1.0.0`, `v1.0.1`) remain on this repo's GitHub Releases.

## Next steps

1. Start the next task from the user's request.

## Open questions

None.

## Gotchas

- `install.ps1` replaces existing junctions but skips real folders with the same name; remove those by hand first.
