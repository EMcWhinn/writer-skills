---
name: ao-api-changelog
description: Review an automation orchestrator release for REST API changes and draft the API changelog entries and tracking Jira story text. Run a provisional pass from the Jira query before the snapshot, then a final pass when engineering posts the release snapshot. Read-only; the writer makes every decision and every Jira, AEM, and publishing change.
---

# Automation orchestrator API changelog review

Process source of truth: [Automation Orchestrator API changelog process](https://redhat.atlassian.net/wiki/spaces/AAP/pages/540541723/Automation+Orchestrator+API+changelog+process). This skill covers the assistant's part of that process. If the page and this skill disagree, follow the page and tell the writer.

Published changelog: https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/whats_new-rest_api_change_log

Repository: `syntara-orchestration/syntara`

## Arguments

- No argument, or `provisional`: build the candidate list from the Jira query.
- `final` plus the snapshot text: the writer pastes the release snapshot from the #wg-ansible-syntara Slack channel (version and issue list). The snapshot is the authoritative scope.

## Hard rules

1. **The snapshot decides scope.** The Jira query only shows what might ship. Engineering confirms the issue list and version in the snapshot. Never present the query results as the final release scope.
2. **The schedule is not fixed.** The snapshot can arrive late, including on the morning of a release. Do the provisional pass as early as possible so the final pass is only a diff.
3. **Read the PR for every candidate.** Check state, base branch, merged status, and changed files. Never decide from Jira summaries or PR titles alone. Take the PR from the Jira **Git Pull Request** field first; a search for the issue key alone misses PRs that don't carry the key (Step 3).
4. **Devel only.** Only changes merged to `devel` that ship in a published release get entries. Skip PRs to `early-access` and feature branches, even if they fail the oasdiff breaking-change check.
5. **Labels and release-note fields are signals, not filters.** A missing `api-changelog` label, or "Release Note Not Required", does not rule out an API change. Don't hold an entry because a label is missing.
6. **Check the published page for existing coverage,** never a local draft.
7. **Release date comes from the release notes table,** in MM/DD/YYYY. Never derive it from the version epoch, which is a build timestamp.
8. **Terminology:** "step" and "step type", never "node", except in literal API fields such as `node_id`. Write "Automation orchestrator" at sentence start and "automation orchestrator" mid-sentence, never "the automation orchestrator".
9. **Read-only.** Don't create or transition Jira issues, edit AEM, post to Slack, or publish. Draft text for the writer.
10. **State facts from code, not from descriptions.** Take endpoint lists, HTTP status codes, field names, and versions from the repository at the merged revision. PR descriptions and tickets go stale, for example a description that names an API version that devel has since moved past.

## Step 1. Draft the tracking story

At the start of the provisional pass, draft text for the writer to create the docs story. If a story already exists for this release, or the release slipped or was skipped, the same story carries forward: draft updates and the rename, not a new story. Follow the previous release story, for example AAP-106308:

- Summary: `[Docs] Write Automation Orchestrator <release> API changelog`. Use `2026.8-next` until the snapshot confirms the version.
- Components: Automation Orchestrator, docs-product. Label: `api-changelog`. Workstream: Docs.
- Description: Goal; Scope with **Confirmed API changes**, **Reviewed, no API changelog entry**, and **Pending clarification**; Resources with the query.

Leave the scope lists empty at this point. Fill them in Step 6.

## Step 2. Build the candidate list

**Provisional pass.** Run the engineering query:

```
"Target version[Version picker (multiple versions)]" = "2026.8-next" ORDER BY created DESC
```

If you can't query Jira, ask the writer to paste the issue list.

**Final pass.** Use the snapshot issue list as the scope. Engineering can move tickets from `-next` to a date-stamped target version, so also check:

```
fixVersion = "<snapshot version>"
"Target version[Version picker (multiple versions)]" = "2026.8.<YYYY.MM.DD>"
```

Report the difference between the provisional list and the snapshot: issues added, issues dropped, issues retargeted. Review only the added and changed issues again; carry forward decisions for unchanged ones.

## Step 3. Gather PR evidence for each issue

Find the PR for each issue in this order. Stop at the first source that works, and record which one you used.

1. **Jira Git Pull Request field** (`customfield_10875`). Request it for the whole list in one `searchJiraIssuesUsingJql` call with `fields: ["customfield_10875", "customfield_10783", "customfield_10785"]` and `view: "full"`. The value can be a plain URL, a Markdown link, or an HTML block card, and can name more than one PR. The same call returns the Release Note Text and Release Note Type, which are signals, not filters (rule 5).
2. **Key search in the repository.** This misses PRs that don't carry the key in the title or body, so an empty result does not mean there is no PR:

   ```bash
   gh pr list -R syntara-orchestration/syntara --state all --search "<JIRA-KEY>" --json number,title,state,baseRefName
   ```

3. **Title keywords** from the issue summary.

Flag an issue as having no implementation link only after all three fail. Then read each PR:

```bash
gh pr view <number> -R syntara-orchestration/syntara --json state,baseRefName,mergedAt,isDraft,files,body
gh pr diff <number> -R syntara-orchestration/syntara
```

- Read the full diff for any change to routers, schemas, OpenAPI files, validation, authorization, or error handling. Inspect the repository at the merged revision when the diff alone is unclear.
- When a change adds or removes a permission or role grant, search the repository for every route that uses that permission, and list each endpoint. Batch and bulk endpoints are easy to miss.
- Check `api_changelog/fragments/*.yaml` on `devel`. Engineering writes a fragment for some API changes (title, type, `breaking`, summary, endpoint, migration). A fragment is evidence, not authority: verify it against the code, and add behavior it omits.

**Reverse check.** After the per-issue pass, list the PRs merged to `devel` since the last published release build, and match each to an issue on the list:

```bash
gh pr list -R syntara-orchestration/syntara --state merged --base devel --search "merged:>=<YYYY-MM-DD of the last published build>" --limit 100 --json number,title,mergedAt
```

Engineering can ship a change without setting the target version. For any unmatched PR that touches routers, schemas, OpenAPI files, validation, authorization, or error handling, add a row to the report labelled **Not on the Jira list**.

## Step 4. Decide

Include a change when it affects an API consumer-visible contract or behavior: endpoints or operations; request or response fields, types, defaults, validation, or enums; status codes, errors, authentication, or authorization; observable behavior or data returned by an endpoint; bug fixes that change API output. UI-only, internal, test, and build changes get no entry. A UI-only breaking change does not qualify on that basis alone.

If a PR adds an API field the backend doesn't support, record a mismatch and recommend asking engineering. Don't describe it as supported behavior.

Confirm the HTTP status for each affected endpoint from its handler (`core/error_handlers.py` and the per-domain `error_handlers.py`). Endpoints that share a validator don't necessarily share a status. For example, workflow create and update save a definition with validation issues flagged, while publish returns `409 Conflict`. Don't write that a request is rejected until you know which endpoint rejects it. If you can't confirm a status, say so and list it as an open question.

A PR that is open or draft gets no entry yet. Recommend **Add entry when merged** and name the PR.

## Step 5. Check existing coverage

Fetch the published changelog. `WebFetch` gets a 403 on docs.redhat.com, so use the Red Hat documentation MCP tools: `redhat_docs_fetch` with the page URL (add a `query` to target one entry), or `redhat_docs_search` as a fallback. Search for the endpoint, resource, or field. If the change is already covered, say so and check that the entry matches the merged implementation. Don't propose a duplicate.

Also check for a published entry that the change supersedes or contradicts, for example a field that an earlier release announced and this release removes. Name that entry in the draft's previous behavior.

## Step 6. Report

One row for every issue in scope, with no omissions:

| Jira key | PRs (state, base, source) | Changed files | API evidence | Existing coverage | Recommendation |
|---|---|---|---|---|---|

Give the source of each PR: Jira field, key search, title keywords, or reverse check. Add a row for every PR labelled **Not on the Jira list** from the reverse check.

Recommendation is one of: **Add entry**, **Add entry when merged**, **No entry**, or **Clarify with engineering**. Cite the diff or source for each. List open questions for engineering after the table.

Then draft the story's scope lists from the report: **Add entry** issues under Confirmed API changes, **No entry** issues under Reviewed, no API changelog entry, and **Add entry when merged** and **Clarify** issues under Pending clarification. On the final pass, also draft the story rename to the snapshot version.

## Step 7. Draft entries

Draft the entries in a new tab of the [API changelog review Doc](https://docs.google.com/document/d/1KaMZSJ0VRHInEsKTF_ptlVtQVeLqx0yJt36VAD1UGvU/edit), named for the release version, and copy the layout of the previous tab. The writer creates the tab and transfers the reviewed content to AEM.

For each **Add entry** issue, follow the structure and terms of the current published changelog: a summary table row (change, type, affected endpoints), then a detailed entry with a specific heading, type (**Breaking**, **Enhancement**, or **Bug fix**), affected endpoints, HTTP status changes or "None", previous and new behavior, and remediation (or "No client changes required").

- Use the version from the snapshot. Never publish the provisional `-next` value.
- When the engineering fragment, the PR label, and the Jira Release Note Type disagree on the type (for example Breaking and Bug fix), draft with the type that matches the effect on an API consumer, and tell the writer about the disagreement outside the Doc.
- Keep the Jira key in the working draft only; it does not appear in published output.
- Leave the release date as a placeholder until the release notes table has it.
- No meta text in drafts meant for review: no sources, revision notes, or change summaries.
