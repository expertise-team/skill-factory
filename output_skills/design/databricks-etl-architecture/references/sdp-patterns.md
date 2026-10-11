# Spark Declarative Pipeline patterns

How to keep SDP code inside the functional core, imperative shell split. API as of 2026; check `databricks-pipelines` or the docs when something fails.

## API

- Import with `from pyspark import pipelines as dp`. This replaces `import dlt`, which still works but is legacy. Migrate as you go:
  - `@dlt.table` → `@dp.table` (streaming table)
  - `@dlt.view` → `@dp.temporary_view`
  - `dlt.apply_changes` → `dp.create_auto_cdc_flow`
- Choose the dataset type:
  - `@dp.table`: append-only or incremental sources.
  - `@dp.materialized_view`: joins, aggregates, and sources with updates or deletes.
  - `@dp.temporary_view`: intermediate steps.
- Read upstream datasets with `spark.read.table(...)` / `spark.readStream.table(...)`.
- Configuration lives in the pipeline `configuration:` map in `resources/*.pipeline.yml` and is read with `spark.conf.get("<pipeline>.<key>")`. Only the SDP source file reads it; the core gets plain values.
- Catalog and schema come from the pipeline's `catalog: ${var.catalog}` / `schema: ${var.schema}`, so write unqualified table names.

## The source file is the shell

The DABs template puts SDP sources in `src/<pkg>_etl/transformations/`. Despite the folder name, those files are **shell**. Each decorated function reads its inputs, makes one call into the core package, and returns the result:

```python
from pyspark import pipelines as dp
from my_pkg.transformations.orders import clean_orders

@dp.table(comment="Silver orders, one row per order_id")
@dp.expect_or_drop("valid_order_id", "order_id IS NOT NULL")
@dp.expect("non_negative_amount", "amount >= 0")
def silver_orders():
    return clean_orders(spark.readStream.table("bronze_orders"))
```

The core package (`src/<pkg>/`) is built as a wheel. The pipeline gets it through `environment.dependencies: ["--editable ${workspace.file_path}"]`, or through the wheel artifact.

## Expectations

Expectations are data-quality guards on rows that come from the source:

- `expect`: track only.
- `expect_or_drop`: drop rows that fail.
- `expect_or_fail`: stop the update.
- `expect_all*`: apply several expectations at once.

Put them on the silver tables.

## AUTO CDC (SCD1 / SCD2)

```python
dp.create_streaming_table("dim_customer")
dp.create_auto_cdc_flow(
    target="dim_customer",
    source="silver_customer_changes",
    keys=["customer_id"],                    # business key
    sequence_by=col("effective_ts"),         # business-effective time
    apply_as_deletes=expr("op = 'DELETE'"),
    except_column_list=["op"],
    stored_as_scd_type="2",
    track_history_except_column_list=["last_login"],
)
```

- SCD2 adds the `__START_AT` / `__END_AT` columns, and the current row has `__END_AT IS NULL`. Both columns take the type of `sequence_by`, so use a business-effective timestamp there, not an ingestion sequence number. This is what makes point-in-time joins correct.
- Prepare the source view (deduplication, typing, the `op` column) as a core function.
- Identity columns are not supported on AUTO CDC targets. That fits the business-key approach.

## Testing SDP code

Unit-test the core functions with pytest (see [testing.md](testing.md)). The in-editor `pyspark.pipelines.testing.TestPipeline` is Beta, needs DBR 18.1+, and cannot run from local pytest through Databricks Connect. Treat it as an optional integration check, not the main test suite.
