---
name: pyspark-dataframe-functions
description: Rules for PySpark code that builds DataFrames, so it stays fast on Spark Connect (Databricks serverless, Databricks Connect, local Connect) and correct. Use when writing or reviewing a DataFrame function, and when a Spark change made tests slower.
---

# PySpark DataFrame functions

STARTER_CHARACTER = ⚡

On Spark Connect the client builds an unresolved plan and sends the whole plan with every action and every
schema request; the server analyses it again each time. With small or moderate data the cost of a slow function
is usually the **size of its plan**, not the number of rows. Sources: Apache Spark "Spark Connect gotchas",
Databricks "Compare Spark Connect to Spark Classic", the Palantir PySpark style guide, and measurements in a
production project (quoted below). Project-specific traps live in the project's CLAUDE.md: read them too.

## 1. Plan shape (performance)

- **A DataFrame used twice is sent and analysed twice.** The logical plan does not merge identical subtrees. A
  frame derived from `events` and joined back to `events` doubles the plan; three such frames made a booking test
  suite 1.5–2× slower, and replacing them by **one aggregate per key, joined back once** halved the full run
  (17:43 → 8:35).
- **Many columns: one `select` over a list of Column expressions**, not a long `withColumn` chain or a
  `withColumn` loop.
- **No `df.columns` / `df.schema` in a loop**: each is an analysis round trip. Read once, keep names in Python.
- **Helpers take and return `Column`** for per-row logic; a helper takes a `DataFrame` only when it changes rows
  (filter, join, aggregate). Column helpers compose without growing the plan.
- **Windows:** one spec per partitioning, reused for all its columns; an explicit frame; never an empty
  `partitionBy()` (all rows in one partition).
- **Broadcast** only small reference frames.
- **A temp view is only a plan**: every `spark.sql` over it re-runs its sources; a replaced temp view changes
  every DataFrame that names it (use unique names).

## 2. `collect()` and `toPandas()`

- **Only for a small, bounded final result going to Python** (rows of a report, a list of addresses). State the
  bound in a comment when it is not obvious.
- **Never to cut a growing plan or reuse an intermediate**: the driver holds every row, and the result grows with
  the data. Fix the plan shape (section 1) instead.
- **`cache()`/`persist()` does not cut the plan on Spark Connect**: execution is saved, but the plan is still sent
  and analysed for every output (measured on Databricks serverless: no cut 466 s, `cache()` 375 s, `collect()`
  189 s). `checkpoint()` and `CACHE TABLE` are not supported on serverless.
- An intermediate that several outputs need is a **table the job writes** (a pipeline dataset, a task's output).

## 3. Joins (Palantir)

- Always `how=` explicitly, also for `inner`. No `right` joins: swap the frames.
- Drop or rename overlapping columns **before** the join; resolve every ambiguous column before returning.
- `dropDuplicates()`/`distinct()` only with a stated reason, never to hide a join that multiplies rows.
- Prefer `F.col("x")` over `df["x"]`: a column bound to a frame cannot be reused in a helper.

## 4. Values and output

- No Python UDFs: built-in functions only.
- An empty column is `F.lit(None).cast(<type>)`, never `""`.
- `F.first`/`F.last` with `ignorenulls=True`; state null ordering (`asc_nulls_last`) where it matters.
- The function's last step is a `select` naming its output columns: the output contract.

## 5. Correctness traps

- Array index under ANSI mode: `col[0]` and `element_at` can throw even for rows a filter removes (the optimizer
  may move the projection first): use `F.try_element_at`.
- Naive local timestamps against a UTC session (`current_timestamp()`): convert to one zone before comparing.
- `MERGE … DELETE` plus an append is not atomic: the append's source must be a subset of the delete's, or every
  run duplicates.
- Lazy evaluation: an output computed from the tables a step writes must be collected or written before the
  first write, or it sees the new state.

## 6. Size (Palantir, as guidance)

A function under ~70 lines, a chain of at most ~5 steps, at most three conditions in one expression; past that,
extract a function with a domain name.
