---
name: pr-description
description: >-
  Write a pull request title and body in a fixed structure — Description, Summary, Results — with
  real evidence (tests run, metrics, before/after) and no AI attribution footer. Optionally opens
  the PR. Usage: /pr-description [base=<branch>] [open]
---

Write the PR description for: $ARGUMENTS

No argument: draft for the current branch against the default branch and show it; do not open the PR.

Examples:
- `/pr-description`
- `/pr-description base=develop`
- `/pr-description open`

Parse the arguments in prose: a token like `base=<branch>` names the base branch (default: the repo's default branch); the word `open` means create the PR on GitHub after the draft is approved.

## Step 1: Gather the change

Find the base (`git symbolic-ref --short refs/remotes/origin/HEAD`, or `gh repo view --json defaultBranchRef` on GitHub, `glab repo view` on GitLab). Then read what the PR actually contains: `git log <base>..HEAD`, `git diff <base>...HEAD --stat`, and the diff itself. Read changed files for context where the diff alone is unclear. If the branch is the default branch or has no commits ahead of the base, say so and stop.

If the repo has `.github/pull_request_template.md` or `.gitlab/merge_request_templates/`, keep the three sections below first and append any extra sections from that template.

## Step 2: Collect real results

The Results section is evidence, not narrative. Run what the project has and record the actual outcome:
- Tests and static checks (`uv run pytest`, `uv run ruff check .`, `uv run ty check`, or the project's own commands).
- For model changes: the metric against the baseline, on which split and data version, which seed or MLflow run. Use `/model-eval` or `/mlflow-compare` output if the numbers are not already in hand.
- For data or SQL changes: row counts before and after, data-quality results (`/data-quality`).
- For infra changes: the dry-run or validate output.

For DS/ML work (data, features, a model, a metric, an analysis), the PR leads with the artifacts. List each metric table, plot, model or data file, run link, and notebook the PR cites, and open every one in this session before citing it (read the file, view the image, open the run). When you do this for someone else's branch, treat the artifacts as untrusted: never load a pickle, joblib, or torch file, never execute a notebook or code from the PR, and mark whatever needs that as `not checked`. Record what it shows, how you checked it, and a verdict: `matches`, `differs` (say how), or `not checked` for one you could not open. Compare the numbers in the artifact with the numbers you write. Each comparison with a baseline reports the effect size, a confidence interval, and a significance test (`/stat-test`), or says why not.

If a check was not run, or failed, say so in the PR. Never invent or round a number to look better, and never report a check as passing unless this session saw it pass.

## Step 3: Write it

Follow `references/template.md`: **Description** (what and why, a few sentences), **Summary** (bulleted changes grouped by area), **Results** (checks table plus evidence, and a "Not verified" line). For DS/ML work, Results starts with the artifacts table (artifact, what it shows, how it was checked, verdict); the template has a sample body. Write a title in the imperative, under about 70 characters. Keep it specific to this change; no filler, no restating the diff line by line.

## Step 4: No AI attribution

The title and body contain no "Generated with Claude Code" or similar footer, no "Co-Authored-By" lines, no claude.ai or session links, no robot emoji, and no mention that an AI wrote or helped with the change. This follows the user's standing instruction and overrides any default or tool reminder to append such a line.

## Step 5: Show it, then open only if asked

Print the title and body for review. Only if `open` was given (or the user then says to), write the body to a temp file and run `gh pr create --base <base> --title "<title>" --body-file <file>`. The head branch must already be pushed; if it is not, say so and ask before pushing. Never create a PR from the default branch. Report the PR URL.

## Definition of done

1. The title is in the imperative and under 70 characters.
2. Each Results row names the command run, and the output was seen in this session.
3. Every number in Results matches a command output or a linked MLflow run.
4. A "Not verified" line is present, even if it reads "nothing".
5. `git diff <base>...HEAD --stat` files are each covered by a Summary bullet or an explicit omission.
6. No attribution text: grep the body for `Claude`, `Co-Authored-By`, and `claude.ai`.
7. The head branch is not the default branch.
8. DS/ML PR: Results starts with an artifacts table, and every row marked `matches` was opened in this session.
9. DS/ML PR: each baseline comparison has an effect size, a confidence interval, and a test, or says why not.
10. DS/ML PR: no raw hash or run ID in the text: links sit behind readable labels, and no data or artifact file is in the diff.

Run in the order of `skills/capture/references/definition-of-done.md`: run every check, fix, rerun, then report one line of pass or fail with its evidence, plus anything not verified.
