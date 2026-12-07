# PySpark refactoring: watch the run times

Tests only say the result is still right. On Spark Connect a refactor can keep the result and double the plan
(three frames derived from one input and joined back made a test suite 1.5–2× slower). So every refactor step
also compares test run times; the code rules are in the `pyspark-dataframe-functions` skill.

## Narrow test set and runner

- Take the tests that exercise the files in scope; the project's CLAUDE.md names the runner and the set per
  module. Run them **serially** (no `-n`), so the times compare.
- Write JUnit XML with the test's own time: `-o junit_duration_report=call --junitxml=<ignored dir>/<name>.xml`.
- **Baseline and every comparison on the same runner and machine.** Docker with local Spark Connect equals CI
  and was also the faster loop when measured (a native venv took 1.5–2.5× as long on an Intel Mac); time both once
  on a new machine; Databricks Connect against serverless is not for these tests (a network round
  trip per call, auth, cost); what only Databricks can show belongs in workspace tests.

## Loop

1. **Baseline:** run the set twice, keep the second (the first warms up) as `baseline.xml`.
2. Each refactor: run the set to `current.xml`, then
   `python3 <this skill>/scripts/compare_durations.py baseline.xml current.xml`. It exits 1 on a slower or failed
   test: gate the commit on that exit code, and don't pipe its output (`| tail` hides the code without `pipefail`).
3. **Green and no test slower than +30 % and +3 s** → commit (`- r …`). Keep the baseline, so a slow drift over
   many commits shows.
4. **Over the threshold** → run once more (noise); still over → revert and check the change against
   `pyspark-dataframe-functions` §1–2: a frame reused or joined back, a `withColumn` loop, a temp view read twice,
   a schema read in a loop. Try another shape; if the slower one is the right design, ask the user and take a new
   baseline.
   A slowdown on a refactor that cannot change the plan (comments, names) is the machine: retake the baseline on
   HEAD under the same load (`git stash` → baseline → `git stash pop` → current) instead of reverting.
5. **Final evaluation:** the whole suite once; report the narrow set's total before and after.
