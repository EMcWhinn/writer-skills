# Writer skills

Agent skills for Red Hat Ansible documentation writers. Each skill is a `SKILL.md` file that Claude Code (and other agents that read the same format) loads as task instructions.

## Skills

| Skill | Use it to |
|---|---|
| [`ao-api-changelog`](skills/ao-api-changelog/SKILL.md) | Review an automation orchestrator release for REST API changes, then draft the API changelog entries and the tracking Jira story text. |

## Install

Copy the skill folder into your skills directory:

```bash
git clone https://github.com/EMcWhinn/writer-skills.git
cp -r writer-skills/skills/ao-api-changelog ~/.claude/skills/
```

To scope a skill to one project, copy it into that project's `.claude/skills/` folder instead.

## Requirements

- `gh` CLI, authenticated (`gh auth login`).
- Jira access, for example through the Atlassian MCP server. Without it, paste the issue list when the skill asks.

## Use

```
/ao-api-changelog provisional
/ao-api-changelog final <paste the release snapshot>
```

Run the provisional pass as soon as the next release is in progress. When engineering posts the release snapshot, run the final pass so you only review the differences.

The skills are read-only: they draft text and recommendations, and the writer makes every decision and every Jira, AEM, and publishing change.

The process each skill supports is defined on its Confluence page, which is the source of truth. If a skill and its page disagree, follow the page.

These skills were written with AI assistance (Claude Code).

## License

Apache License 2.0. See [LICENSE](LICENSE).
