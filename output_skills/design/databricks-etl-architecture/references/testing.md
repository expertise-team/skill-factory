# Testing setup

This setup follows the DABs `default-python` template. Run the tests with `uv sync --dev`, then `uv run pytest`.

## Dependencies

The `pyproject.toml` dev group needs `pytest` and `databricks-connect`. Pin `databricks-connect` to the target compute's DBR/serverless version (for example `>=16.4,<16.5`). A mismatch causes confusing runtime errors.

## Spark session

```python
# tests/conftest.py
import os, pytest
from databricks.connect import DatabricksSession

@pytest.fixture(scope="session")
def spark():
    os.environ.setdefault("DATABRICKS_SERVERLESS_COMPUTE_ID", "auto")
    return DatabricksSession.builder.getOrCreate()
```

A local `SparkSession` (`pip install pyspark`) gives sub-second, offline feedback for the core. This works only while the core sticks to open-source PySpark APIs, which a pure core does anyway. Choose one per project and keep it in `conftest.py`.

Core functions take DataFrames and plain values as arguments. They never import the global `spark` (`from databricks.sdk.runtime import spark`, which the template's sample code does). Only tests and the shell create the session.

## Core unit test

```python
from pyspark.testing import assertDataFrameEqual
from my_pkg.transformations.orders import clean_orders

def test_duplicate_orders_keep_latest(spark):
    raw = spark.createDataFrame(
        [("o1", 10.0, "2026-01-01 10:00"), ("o1", 12.0, "2026-01-01 11:00")],
        "order_id string, amount double, updated_at string",
    )
    expected = spark.createDataFrame([("o1", 12.0)], "order_id string, amount double")
    assertDataFrameEqual(clean_orders(raw).select("order_id", "amount"), expected)
```

- Build inputs inline with an explicit DDL schema string. This keeps every test readable on its own.
- Put larger inputs in `fixtures/*.json|csv` and load them with a fixture.
- `assertDataFrameEqual` ignores row order by default. Use `assertSchemaEqual` when the output schema itself is part of the contract.
- Cover these cases for every rule: nulls in keys, duplicates, late or out-of-order records, the empty input, and SCD2 interval boundaries.

## Approval tests for wide outputs

For wide gold tables or legacy characterization, render the DataFrame deterministically, then verify it with the `approval-tests` skill. A deterministic rendering means sorted columns and sorted rows, with timestamps formatted as text:

```python
def render(df):
    cols = sorted(df.columns)
    return "\n".join(str(r) for r in df.select(cols).orderBy(cols).collect())
```

`collect()` is fine here because this is test code, not core.

## Integration tests

- Deploy to the `dev` target (a per-developer schema) and run with `databricks bundle run <resource>`.
- Assert row counts, key uniqueness, and **idempotency**: a second run with the same parameters must leave the same table state.
