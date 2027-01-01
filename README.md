# Random skills

Skills for Claude Code and other coding agents. They install with the [skills](https://github.com/vercel-labs/skills) command, which needs Node.js 22.20 or newer.

| Skill | What it does |
| --- | --- |
| [linuxserver-dockerfiles](skills/linuxserver-dockerfiles/SKILL.md) | Writes new Dockerfiles in the layout of [linuxserver.io](https://www.linuxserver.io): their base image, s6 services, `PUID` and `PGID`, and all state in `/config`. Covers the non-root and read-only modes too. Not made by linuxserver.io. |
| [luminoso-architecture-review](skills/luminoso-architecture-review/SKILL.md) | Audits a codebase's architecture, or how it uses a framework. Shows the findings as a page with numbered items to tick, then writes one ticket from your picks. Changes no code. Starts only when you type its name. |

## Install

Choose from a list:

```sh
npx skills add luminoso/random-skills
```

Or install one skill for all your projects, in Claude Code:

```sh
npx skills add luminoso/random-skills --skill linuxserver-dockerfiles -g -a claude-code
```

## Update

```sh
npx skills update -g --source luminoso/random-skills
```

Leave out `-g` if you installed the skill in a single project.

## Add a skill

1. Create `skills/<name>/SKILL.md`. The `name` at the top must match the folder.
2. Add a row to the table above.
3. Run `npx skills add . --list` to check that the skill is found.

This repository is public, so keep secrets and private details out.

## Licence

[GNU AGPL, version 3](LICENSE).
