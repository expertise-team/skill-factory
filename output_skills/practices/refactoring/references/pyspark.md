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
   a schema read in a loop. Cause not obvious → [Find the cause](#find-the-cause). Try another
   shape; if the slower one is the right design, ask the user and take a new baseline.
   A slowdown on a refactor that cannot change the plan (comments, names) is the machine: retake the baseline on
   HEAD under the same load (`git stash` → baseline → `git stash pop` → current) instead of reverting.
5. **Final evaluation:** the whole suite once; report the narrow set's total before and after.

## Find the cause

Only for a slowdown that step 4 confirmed; the gate stays the test times. Measure in the mode the tests use:
classic analyses incrementally, Connect analyses the whole tree on every request.

1. **Which phase?** Per output frame on Connect, time `df.schema` (analysis), `explain` (+ optimisation and physical
   planning) and `collect` (+ execution). Classic: `df._jdf.queryExecution().tracker().phases()`. On Databricks,
   `system.query.history` splits `compilation_duration_ms` from `execution_duration_ms`.
2. **Duplicated plan?** Count how often the main source table appears in the analysed plan
   (`SubqueryAlias <table>`), before and after the refactor.
3. **Which optimizer rule?** `RuleExecutor.resetMetrics()`, run the query, `RuleExecutor.dumpTimeSpent()`, via py4j:
   `SparkContext._active_spark_context._jvm.org.apache.spark.sql.catalyst.rules.RuleExecutor`. Works on classic and
   on a Connect server this Python process started (`remote("local[*]")`), not on a remote one.
   `spark.sql.planChangeLog.level=WARN` (+ `planChangeLog.rules`) shows what the rule rewrites; a JVM profiler
   on the driver shows the hot method.
4. **Confirm** with a small synthetic query (10, 20, 40 chained steps) before rewriting production code around it.

Then shrink the most-reused input first: every later step reads it again. Re-measure before touching those steps.

## Costly shapes beyond the skill's §1–2

- **Several subsets of one input, recombined** (union, semi/anti joins between them): compute one flag column per
  row in a single pass, then filter once per output.
- **One error frame per check on the chain so far** (`errors_i = valid_{i-1} anti ref_i`): k checks copy the input
  k times. Cheap only while the input's plan is small.
- **Own aggregate joined back:** a window over the key avoids the second copy of the plan. The join never matches
  null keys, the window groups them: set the window value to null where a key is null.
- **Long chains of LEFT/INNER joins over local data:** in Spark 3.5 `OptimizeOneRowPlan` costs about 2^(joins)
  (24 left joins 1.4 s, 26 took 5 s). LEFT SEMI/ANTI chains stay flat, so don't turn existence checks into left
  joins with a found flag.
- **Very deep plans:** the pyspark 3.5 Connect client renders the plan as text on every execute and hits Python's
  recursion limit at a depth of about 247 (`df._plan.to_proto(client)`). Each `withColumn`, `drop` and `select`
  adds a level: one `withColumns({...})` instead of several `withColumn`s.
