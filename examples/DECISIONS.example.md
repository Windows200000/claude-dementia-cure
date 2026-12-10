# DECISION STORE (example)

<!-- Kit: https://github.com/Windows200000/claude-dementia-cure (public repo; fixes go there, see its MAINTAINING.md) -->

This is what a store looks like after a few weeks. The content is made up.

<!-- INDEX:START -->
D-001 Commit messages in English [workflow, style]
D-002 Never touch the production database directly [safety, all]
D-003 Short answers by default [style, all]
D-004 Release notes before every release [workflow]
<!-- INDEX:END -->

## Entries

## D-001 Commit messages in English
- Date: 2026-03-02
- Author: owner
- Scope: all projects
- Status: active
- Topics: workflow, style
- Keywords: git, commit, message, language
- Words: "write the commit messages in English, even if we talk in German"
- Summary: Commit messages are always in English, whatever language the chat is in.

## D-002 Never touch the production database directly
- Date: 2026-03-09
- Author: owner
- Scope: project shop
- Status: active
- Topics: safety, all
- Keywords: database, production, migration, sql
- Words: "never run anything against the production database yourself, give me the SQL and I run it"
- Summary: Do not run any statement against production. Write the SQL out for the owner to run.

## D-003 Short answers by default
- Date: 2026-03-11
- Author: owner
- Scope: all
- Status: active
- Topics: style, all
- Keywords: answers, length, brief, verbose
- Words: "keep answers short unless I ask for detail"
- Summary: Answer briefly. Give detail only when asked.

## D-004 Release notes before every release
- Date: 2026-03-15
- Author: owner
- Scope: project shop
- Status: active
- Topics: workflow
- Keywords: release, changelog, notes
- Words: "there must be release notes in the changelog before every release"
- Summary: Before tagging a release, write the release notes into CHANGELOG.md.

<!-- Example of an entry that changes an owner decision: it waits for confirmation.

## D-005 Commit messages: German for the docs repo
- Date: 2026-04-01
- Author: assistant
- Scope: project docs
- Status: proposed (waits for the owner's confirmation; replaces D-001 for this project)
- Topics: workflow, style
- Keywords: git, commit, message, language
- Words: "the docs repo is for the German team"
- Summary: Use German commit messages in the docs repo only.
- Links: replaces D-001
-->
