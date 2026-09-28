# Claude skills

Three [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) I use every week, for Claude Code, the Claude apps and any agent that reads `SKILL.md` folders.

<a href="https://furyoktria.github.io/explainers/claude-skills/"><img src="docs/explainer-poster.jpg" width="100%" alt="Watch the 2:35 video tour of claude-skills: what it does, a map of the code, the life of a request, the core ideas and a real run"></a>

**[Watch the 2:35 tour](https://furyoktria.github.io/explainers/claude-skills/)**: what it does, a map of the code, the life of a request, the core ideas and a real run.

| Skill | What it does |
|---|---|
| [`bpom-notifikasi-kosmetika`](skills/bpom-notifikasi-kosmetika) | Answers questions about getting a cosmetic product its BPOM notification (izin edar) in Indonesia, from the full text of PerBPOM No. 21 Tahun 2022: who can apply, documents, categories, timelines, renewals and sanctions. For beauty founders, importers and contract manufacturers. |
| [`landing-page-design`](skills/landing-page-design) | A complete system for landing pages that convert: intake questions, page structure, copy, SEO, and strict visual rules for type, spacing, radius, color and motion, including GPU backgrounds that stay fast. |
| [`component-sourcing`](skills/component-sourcing) | Decides which open-source UI library to install and whether you are allowed to ship it: a vetted registry with license gates (AGPL is blocked for anything served over a network) and a check you can run before any new dependency. |

## Install

Claude Code, for all your projects:

```bash
git clone https://github.com/furyoktria/claude-skills
cp -R claude-skills/skills/* ~/.claude/skills/
```

For one project only, copy the folders into `.claude/skills/` in that repo instead. In the Claude apps, zip a skill folder and upload it under Settings > Capabilities > Skills.

Claude picks a skill up on its own when your request matches its description. You can also name it: "use the bpom-notifikasi-kosmetika skill".

## Notes

- The BPOM skill summarizes a public regulation; it is not legal advice. Check the current text on the BPOM or JDIH site before you file.
- License counts and star numbers in `component-sourcing` were checked in September 2026. Re-check a license at the source before you rely on it.

## License

MIT
