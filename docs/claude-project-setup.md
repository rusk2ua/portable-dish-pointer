# Setting this up as a Claude Project

How to carry this repo into a Project in the Claude desktop app, so every chat in it starts with the full context.

## 1. Create the Project

In the Claude desktop app, create a new Project named **Portable dish pointer**.

## 2. Project instructions

Paste this into the Project's instructions:

```
This Project is Rus's (K2UA) portable 10/24 GHz dish pointer: a GNSS (UM982 or LG580P) azimuth and IIS2ICLX elevation readout on an M5Stack CoreS3 SE, for a hand-pointed portable microwave dish.

The source of truth is the GitHub repo rusk2ua/portable-dish-pointer, cloned on Rus's Mac at ~/dev/Claude/portable-dish-pointer. Follow its CLAUDE.md for requirements, decisions, open questions, conventions and the phase plan. docs/project-history.md explains why each decision was made; docs/datasheet-notes.md holds the key numbers from the vendor PDFs in the Project files.

Before assuming anything listed under "Open questions" in CLAUDE.md, ask Rus. When a decision changes, update CLAUDE.md, the design notes and the changelog in the repo, not just the chat.

Commit only as "Rus Healy, K2UA <7871082+rusk2ua@users.noreply.github.com>" (author and committer). Use K2XYZ as the example callsign in public files. Never commit vendor PDFs.
```

## 3. Project files (knowledge)

Upload these from the repo and its `datasheets/` folder:

- `CLAUDE.md`
- `docs/design.md`, `docs/datasheet-notes.md`, `docs/bom.md`, `docs/project-history.md`, `docs/references.md`
- The datasheets: UM982 user manual and product brief, simpleRTK3B Compass datasheet, BNO08x datasheet, IIS2ICLX datasheet (DS13005), u-blox moving-base app note

Project files don't update themselves when the repo changes. After a big change, re-upload CLAUDE.md and whichever doc changed. Alternatively, connect GitHub to the Project so it reads the repo directly.

## 4. Code and PCB work

- **Firmware and tools:** use Claude Code in `~/dev/Claude/portable-dish-pointer`. It reads CLAUDE.md automatically.
- **PCB:** see Phase 6 in CLAUDE.md. The design files go in `hardware/`.
