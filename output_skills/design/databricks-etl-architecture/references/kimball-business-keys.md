# Kimball gold layer on business keys

This team uses Kimball star schemas **without surrogate keys**. Dimensions and facts join on business (natural) keys, and history comes from SCD2 validity columns.

## Dimensions

- **Grain**: one row per business key (SCD1), or one row per business key and validity interval (SCD2). State the grain in the table comment.
- **Key**: the source system's business key. When several sources share a dimension, the key is a composite with a source-system column (`source_system, customer_id`). Never invent an integer key.
- **SCD2**: build with AUTO CDC (see [sdp-patterns.md](sdp-patterns.md)) or with a MERGE in a job. Use the `__START_AT` / `__END_AT` columns, or `valid_from` / `valid_to` when the dimension is built in a job. The current row has an open end (`NULL`).
- **Constraints**: declare `PRIMARY KEY (customer_id, __START_AT)` on SCD2 dimensions and `PRIMARY KEY (customer_id)` on SCD1 dimensions. These are informational only; Unity Catalog does not enforce them. Add `RELY` only when a test or expectation guarantees uniqueness, because the optimizer trusts `RELY` and returns wrong results if the data violates it.
- **Unknown members**: there is no `-1` key. A fact row whose business key has no dimension match keeps its key, and the left join yields `NULL` attributes. Report these orphans with a data-quality check rather than hiding them.

## Facts

- **Grain**: one business event or one snapshot period. State it in the table comment, and enforce it with a uniqueness test on the grain columns.
- **Keys**: facts carry the dimension business keys plus the event timestamp needed for point-in-time lookups. Declare informational `FOREIGN KEY` constraints to the SCD1 dimensions.
- **Point-in-time join** to an SCD2 dimension. Put it in a core function and test it, including the boundary timestamps:

  ```python
  def with_customer_at_order_time(facts: DataFrame, dim: DataFrame) -> DataFrame:
      cond = (
          (facts.customer_id == dim.customer_id)
          & (facts.order_ts >= dim["__START_AT"])
          & (dim["__END_AT"].isNull() | (facts.order_ts < dim["__END_AT"]))
      )
      return facts.join(dim, cond, "left").drop(dim.customer_id)
  ```

  Intervals are half-open, `[start, end)`, which means exactly one match per timestamp. A test must cover an event that falls exactly on `__START_AT`.
- **Loading**: MERGE on the grain columns, or `replaceWhere` on the event-date window, so that reruns are idempotent.
- **Measures** are additive, or the table comment marks them semi-additive (balances, snapshots).
- **Shared KPIs** are defined once, in a metric view or a single gold table, and every report reads them from there.
