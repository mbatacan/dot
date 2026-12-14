---
name: release
description: >-
  Prepare a release: choose the version bump, update every file that carries the version, write the
  changelog entry in plain words, then tag and publish on GitHub or GitLab. Proposes first and
  applies only on approval. Usage: /release [patch | minor | major]
disable-model-invocation: true
---

Prepare a release: $ARGUMENTS

No argument: propose the bump from the changes since the last tag.

Examples:
- `/release`
- `/release minor`

The first token forces the bump.

## 1. Gather
- The last release tag (`git describe --tags --abbrev=0`; none yet means first release) and the merged changes since: `git log <tag>..HEAD --merges --format='%s'`, plus the PR or MR descriptions for the ones that matter.
- Every file carrying the version: grep for the current version string (`pyproject.toml`, `package.json`, `plugin.json`, a `__version__`). `uv.lock` follows from `uv lock`.
- The host: `git remote get-url origin`. A `github.com` host uses `gh` and "pull request"; a GitLab host uses `glab` and "merge request". Anything else: stop after the tag and say so.

## 2. Propose
Show, then wait for approval:
- **Bump**: patch for fixes and doc/tooling changes, minor for new capability, major for a breaking change. Say which merged change drove it.
- **Changelog entry** for `CHANGELOG.md` (Keep a Changelog: Added, Changed, Fixed, Removed), newest on top, one plain line per user-visible change, per `rules/concise.md`. Move `Unreleased` items under the new version and date.
- **Files to edit**, with old and new version.

## 3. Apply (after approval)
1. Edit the version files and `CHANGELOG.md`; run `uv lock` if a lock file exists.
2. Run the tests; stop on a failure.
3. Commit on a branch (never the default branch), open the PR or MR with `/pr-description`.
4. After it merges, and only then: tag `vX.Y.Z` on the default branch, push the tag, and create the release with the changelog entry: `gh release create vX.Y.Z --notes-file <entry>` or `glab release create vX.Y.Z --notes-file <entry>`.

Tagging and publishing are outward-facing: confirm before step 4. Report what was changed and what was not verified.
