---
name: ept-wrapup
description: "EPT wrap-up: books measured hours (real time × 1.25, ceil), commits and pushes the work, comments on the YouTrack step issue and closes it when done. Use when an EPT step or task is finished, the day's work on one ends, or hours go on an EPT or PM (Product Management) issue."
---

# EPT wrap-up

STARTER_CHARACTER = ✅

Closes work on an EPT project step (YouTrack project `EPT`, one issue per step under a milestone), or checkpoints it
at the end of a day. The time table is shown before anything is logged.

The same steps apply to PM (Product Management) cards, with two differences: PM has no `Verified` state, so no State
is changed (the user pulls cards), and the user's own time (a meeting, a visit) is logged × 1, not × 1.25.

## 1. Measure the time

Hours are measured, never estimated.

- Sources: the session log `~/.claude/projects/<project>/<session id>.jsonl` (`timestamp` is UTC; the first user
  message is the session's start), `git reflog --date=iso` and commit times, scratchpad and `tasks/*.output` file
  times (`TZ=UTC ls -lT`), CI stage start and finish times. Start = the end of the previous wrap-up, or the first
  action on this work; end = now.
- A resumed session's log rewrites every earlier entry's `timestamp` to the resume time: rebuild the blocks from git
  and file times, and give the start as an estimate to confirm.
- A gap over 15 minutes is out unless the user counts it in: ask about each. Waiting for an external system (CI, a
  hung warehouse, a mail sync) is out; the user's own work in another tool is in.
- List the day's other sessions (`*.jsonl` time spans) and compare with
  `search_issues "work date: <day> work author: me"`: a parallel session is easy to miss, and booked time is booked
  once.
- Split by ticket: project planning → the planning issue, milestone design → the milestone issue, step work → the
  step task; ask when the split is unclear. A forked agent running beside other work is booked in full to its own
  ticket, and the main thread's work in the same block in full to its ticket.
- Logged hours per ticket and day = ceil(real hours × 1.25), whole hours (1.25 is the Claude multiplier; 94 min → 2 h),
  one work item.

Done when every block of the day is either in the table or named as left out, and this table is shown:

| Ticket | Work | Real | × 1.25 | Logged |
|---|---|---|---|---|

## 2. Commit and push

- Stage only this work's files (`git status -s`); scratchpad files, `.DS_Store` and unrelated changes stay out.
- The EPT key in the subject (`EPT-217 Step 0: …`), a short body of what changed and why, the `Co-Authored-By` line
  from the system reminder.
- The repo's CLAUDE.md decides where it goes: plans, docs and notes to the default branch
  (`git symbolic-ref --short refs/remotes/origin/HEAD`), code by the repo's rule (a feature branch and a PR where the
  default branch deploys). Ask when the repo says nothing.

Done when `git status -sb` shows the branch even with its remote.

## 3. YouTrack

For each ticket in the table:

- `log_work`: `durationMinutes` = logged hours × 60, `date` = the work day, `description` = what was done +
  "(<real> min × 1.25, ceil)".
- Step finished: `add_issue_comment` with what was done, results as a table, the effect on the plan, open follow-ups,
  the commit hashes and the check report's repo path; then `update_issue` State → `Verified` (EPT has no Done state).
- Step continues: a progress comment (done items with commits, what is next); State unchanged.
- Planning and milestone tickets get `log_work` only, unless the user closes them.
- `get_issue` and compare the description with the current plan: an `/align` changes scope, and an earlier rewrite
  may not have been saved. Rewrite it to match, and the next step's too if its `/align` already ran.
- The tool cannot edit or delete a work item: add the difference when one is too low; when one is too high, ask the
  user to delete it in YouTrack, then log the right amount.

Done when every ticket in the table has its work item, and every touched step its comment, description and State.

## 4. Verify and report

- `get_issue` on each ticket: `Spent time` grew by the logged hours (a milestone's includes its subtasks), State as
  intended.
- Report one short table: git (branch, commits, pushed), issues (comment, State), hours per ticket and in total; then
  what is still open and the next step's issue key.
