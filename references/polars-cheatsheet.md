# Polars Cheatsheet

Quick reference for Polars operations used in Alpha Lab.

## Import

```python
import polars as pl
```

## DataFrame Creation

```python
df = pl.DataFrame({
    "date": ["2023-01-01", "2023-01-02"],
    "code": ["000001", "000002"],
    "close": [10.0, 20.0],
})
```

## Column Operations

### Add/Modify

```python
df.with_columns([
    pl.col("close").alias("price"),
    pl.col("close") * 1.1,
])
```

### Select

```python
df.select(["date", "code", "close"])
df.select(pl.all().exclude("amount"))
```

## Filtering

```python
df.filter(pl.col("volume") > 0)
df.filter(
    (pl.col("date") >= "2023-01-01") &
    (pl.col("date") <= "2023-12-31")
)
```

## Sorting

```python
df.sort("date")
df.sort(["date", "code"], descending=[True, False])
```

## Group By + Agg

```python
df.group_by("date").agg([
    pl.col("close").mean().alias("avg_close"),
    pl.col("volume").sum().alias("total_vol"),
])
```

## Window Functions (over)

```python
df.with_columns([
    pl.col("close").rank().over("date"),  # Cross-sectional rank
    pl.col("close").pct_change().over("code"),  # Time-series return
])
```

## Expressions

### pct_change

```python
pl.col("close").pct_change(n)  # n-period return
```

### Rolling

```python
pl.col("close").rolling_mean(20)
pl.col("close").rolling_std(20)
pl.col("close").rolling_max(20)
pl.col("close").rolling_min(20)
```

### Rank

```python
pl.col("value").rank()  # Ascending (small = low rank)
pl.col("value").rank(descending=True)  # Descending
pl.col("value").rank(pct=True)  # Percent rank
```

### Shift

```python
pl.col("close").shift(1)   # Lag
pl.col("close").shift(-1)  # Lead
```

## Null Handling

```python
df.filter(pl.col("x").is_not_null())
df.with_columns(pl.col("x").fill_null(0))
df.with_columns(pl.col("x").forward_fill())
df.with_columns(pl.col("x").fill_null(strategy="interpolate"))
```

## Schema

```python
df.schema  # View types
df.cast({"col": pl.Float64})  # Cast column
```

## Common Patterns

### Return Calculation

```python
df.with_columns([
    pl.col("close").pct_change(1).alias("ret_1d"),
    pl.col("close").pct_change(5).alias("ret_5d"),
])
```

### Cross-sectional Z-score

```python
df.with_columns([
    (pl.col("factor") - pl.col("factor").mean().over("date")) /
    pl.col("factor").std().over("date")
])
```

### Cumulative by Group

```python
df.sort(["code", "date"]).with_columns([
    (1 + pl.col("ret")).cum_prod().over("code").alias("cum_ret"),
])
```