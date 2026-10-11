---
name: databricks-etl-architecture
description: Structures Databricks PySpark ETL as functional core, imperative shell — pure DataFrame transformations, thin I/O at the edges — across medallion layers, with idempotent incremental loads and a Kimball star schema on business keys. Use when designing, restructuring, or reviewing Databricks jobs, Lakeflow pipelines, notebook ETL, or data-warehouse loads.
---

STARTER_CHARACTER = 🧱

# Databricks ETL Architecture

Two decisions, at two levels. **Medallion layers** decide where data lives. **Functional core, imperative shell** decides where code lives.

Ports and adapters do not fit a read → transform → write job: there is one source, one sink, and nothing to swap. Keep only the idea behind them, which is that business logic never touches I/O.

## The core decision rule

For every piece of code, ask: *does it touch the outside world or depend on when it runs?*

Outside world means: `spark.read` / `readStream`, `spark.table`, `spark.sql` against a table, any `.write` / `saveAsTable` / `MERGE`, `dbutils`, widgets, `spark.conf`, catalog/schema/table names, `current_timestamp()` / `current_date()`, and actions used for control flow (`count()`, `collect()`, `isEmpty()`).

- **No** → **core**. A function `(DataFrame, ...plain values) -> DataFrame` in `transformations/`. Run date, thresholds, and lookback windows come in as parameters.
- **Yes** → **shell**. This is the entry point, `io/`, or the SDP source file. It reads inputs, calls the core, and writes the result.

A function that reads one lookup table "just for convenience" belongs to the shell. Split it: the shell reads the table, and the core takes it as a second DataFrame argument.

## Medallion layers

- **Bronze**: the source as landed, append-only, plus ingestion metadata (`_ingested_at`, `_source_file`). Keep malformed rows in the rescued-data column. There is no filtering and no business logic.
- **Silver**: one table per source entity, typed, deduplicated, and conformed. Uniqueness is enforced on the business key, CDC is applied, and data-quality expectations run here. The shape still follows the source, not the reports.
- **Gold**: Kimball facts and dimensions on business keys, with no surrogate keys. Read [references/kimball-business-keys.md](references/kimball-business-keys.md) whenever you design, build, or review a gold table.

Each layer reads only from the layer before it. Gold facts may also read gold dimensions.

## Project layout

The layout extends the DABs `default-python` template:

```
databricks.yml              # bundle; targets dev/prod; variables catalog, schema
pyproject.toml              # wheel build; dev group: pytest, databricks-connect
resources/                  # *.job.yml, *.pipeline.yml
src/<pkg>/                  # wheel
  transformations/          # core: pure DataFrame functions, grouped by layer/entity
  io/                       # shell helpers: merge/replaceWhere writers, table naming
  jobs/                     # job entry points: params → read → core → write (5–15 lines)
src/<pkg>_etl/transformations/   # SDP source files: shell, despite the template's folder name
tests/                      # unit/ for the core, integration/ for the dev target
fixtures/                   # JSON/CSV test inputs
```

Notebooks are thin entry points or scratch space. Any logic that a notebook proves out moves into `src/<pkg>/transformations/`.

## Declarative pipeline or job

Pick per flow, not per project:

- **Spark Declarative Pipeline (SDP)**: table-to-table flows, streaming or incremental ingestion (Auto Loader), CDC and SCD1/SCD2 (AUTO CDC), and flows where you want expectations and lineage managed for you. Read [references/sdp-patterns.md](references/sdp-patterns.md) before writing or reviewing SDP code.
- **Lakeflow Job with a PySpark task**: control flow such as loops over entities or conditional branches, external API calls, MERGE logic that AUTO CDC cannot express, non-Delta sinks, and side effects.

Both kinds of entry point call the same `transformations/`. A job can orchestrate pipelines and PySpark tasks together.

## Load rules

- **Idempotent**: rerunning the same run with the same parameters leaves the same table state. Write with MERGE on the business key, with `replaceWhere` over the run's date window, or with a checkpointed stream. Use a plain batch `append` only when a checkpoint or an AUTO CDC sequence guards it.
- **Incremental by default**: process only new data, via Auto Loader, streaming tables, Change Data Feed, or a parameterised date window. A full reload is an explicit mode, chosen by a parameter.
- **Configured, not hardcoded**: catalog and schema come from bundle variables. Use one catalog per environment (`dev_…`, `prod_…`), with the same schema names in each.
- **Explicit schemas** from silver onward. Schema evolution is something you allow on purpose (`mergeSchema`, rescued data), never something that happens by accident.
- **Managed tables with liquid clustering** (`CLUSTER BY AUTO`, or at most 4 keys) on new tables. Use liquid clustering in place of partitioning and ZORDER.

## Testing

- **Core**: pytest with small DataFrames built inline and compared using `assertDataFrameEqual`. Write one test per business rule, including nulls, duplicates, and late-arriving records. See [references/testing.md](references/testing.md) for session setup and fixtures.
- **Wide outputs and legacy characterization**: approval tests on a sorted, deterministic rendering of the DataFrame (see the `approval-tests` skill).
- **Shell**: a few integration tests that run the bundle on the dev catalog and check row counts, keys, and idempotency (run twice, same result).
- **Expectations** are runtime guards against bad source data. They complement tests and cannot replace them.

## Anti-patterns

- Business logic in notebook cells, or inside an SDP decorated function body beyond a single call into the core.
- A core function that calls `spark.table`, `spark.sql`, `dbutils`, or reads `spark.conf`, or that imports the global `spark` (`from databricks.sdk.runtime import spark`).
- `collect()` / `toPandas()` / Python loops over rows inside the core.
- Hardcoded `prod` catalog names or paths.
- A non-checkpointed batch `append` into silver or gold, which duplicates rows on rerun.
- Gold tables reading bronze, or silver tables shaped for one report.
- `current_timestamp()` inside the core, which produces untestable output. Pass the run timestamp in.
- One giant transformation function per table. Compose small named steps with `DataFrame.transform`.

## Modes

### Designing a new project or flow

1. List every target table with its layer, grain, business key, load mode (MERGE / replaceWhere / streaming append / AUTO CDC SCD1 or SCD2), and source tables.
2. Choose SDP or job for each flow.
3. Name the core function that produces each table, and lay out the modules.

**Done when** every target table has all five attributes from step 1 and a named core function, and every flow has a chosen runtime with a reason.

### Restructuring existing code

1. **Characterize first**: capture the current output on a fixed input sample (an approval test or a table snapshot) before changing anything.
2. Extract one transformation step at a time into a pure function with its own test. The characterization stays green after each extraction. Follow the `refactoring` skill.
3. Move reads, writes, and table names to the shell and to config.
4. Fix idempotency and incrementality last. These change behaviour, so flag each change to the user.

**Done when** the entry points contain no business logic, every former transformation step has a function and a test, and the characterization output is unchanged except for the flagged behaviour changes.

### Reviewing

Apply the core decision rule to every function. Check every load rule against every write, and check every anti-pattern against the code. For gold tables, also check the rules in [references/kimball-business-keys.md](references/kimball-business-keys.md).

**Done when** every rule has a verdict, either pass or a violation with `file:line` and the fix.
