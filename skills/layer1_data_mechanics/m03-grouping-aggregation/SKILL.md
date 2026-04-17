---
name: m03-grouping-aggregation
description: "分组聚合操作. group_by, agg, over, 窗口函数. Triggers: group_by, agg, over, partition, 分组, 聚合, 窗口"
user-invocable: false
---

# Grouping and Aggregation

> **Layer 1: Data Mechanics**

Polars grouping and window functions for cross-sectional and time-series calculations.

## Core Question

**How do I perform calculations within groups (stocks, dates)?**

## group_by + agg

### Basic Grouping

```python
# Count stocks per date
df.group_by("date").agg([
    pl.col("code").count().alias("stock_count"),
])

# Sum volume per date
df.group_by("date").agg([
    pl.col("volume").sum().alias("total_volume"),
])
```

### Multiple Aggregations

```python
df.group_by("date").agg([
    pl.col("close").mean().alias("mean_close"),
    pl.col("close").std().alias("std_close"),
    pl.col("volume").sum().alias("total_volume"),
    pl.col("code").count().alias("count"),
])
```

### Group by Multiple Columns

```python
# Industry daily stats
df.group_by(["date", "industry"]).agg([
    pl.col("ret_5d").mean().alias("industry_ret"),
])
```

## Over (Window Functions)

### Cross-sectional (within date)

```python
# Rank stocks by return within each date
df.with_columns([
    pl.col("ret_5d").rank().over("date").alias("rank_in_date"),
])

# Z-score within date
df.with_columns([
    ((pl.col("ret_5d") - pl.col("ret_5d").mean().over("date")) /
     pl.col("ret_5d").std().over("date")).alias("ret_zscore"),
])
```

### Within Stock (time series)

```python
# 20-day return for each stock (no over needed, natural time series)
df.with_columns([
    pl.col("close").pct_change(20).alias("ret_20d"),
])

# Cumulative return per stock
df.with_columns([
    (1 + pl.col("ret_1d")).cum_prod().over("code") - 1
]).alias("cum_ret")
```

### Combined Over

```python
# Rank within industry on each date
df.with_columns([
    pl.col("ret_5d").rank().over(["date", "industry"]).alias("rank_in_industry"),
])
```

## Common Patterns

### Cross-sectional Rank

```python
# Long-short portfolio: top 20% vs bottom 20%
df.with_columns([
    pl.col("factor").rank().over("date").alias("factor_rank"),
    pl.col("factor").quantile(0.2).over("date").alias("q20"),
    pl.col("factor").quantile(0.8).over("date").alias("q80"),
]).filter(
    (pl.col("factor_rank") >= pl.col("q80")) |
    (pl.col("factor_rank") <= pl.col("q20"))
)
```

### Within-Group Standardization

```python
# Z-score within date
df.with_columns([
    (pl.col("ret_5d") - pl.col("ret_5d").mean().over("date")) /
    pl.col("ret_5d").std().over("date")
]).with_columns([
    pl.col("ret_5d").fill_null(0)  # Handle NaN from std=0
])
```

### Cumulative by Group

```python
# Cumulative return per stock
df.sort(["code", "date"]).with_columns([
    (1 + pl.col("ret_1d")).cum_prod().over("code").alias("cum_ret"),
])
```

## Filtering Within Groups

### Top N Per Group

```python
# Top 10 stocks by volume per date
df.sort("volume", descending=True).group_by("date").head(10)
```

### Bottom N Per Group

```python
# Bottom 10 stocks by volume per date
df.sort("volume").group_by("date").head(10)
```

## Aggregation Functions

| Function | Description |
|----------|-------------|
| `sum()` | Sum |
| `mean()` | Average |
| `std()` | Standard deviation |
| `min()` | Minimum |
| `max()` | Maximum |
| `count()` | Count |
| `n_unique()` | Unique count |
| `first()` | First value |
| `last()` | Last value |
| `median()` | Median |
| `quantile(p)` | Percentile |

## Over vs group_by

| Scenario | Use |
|----------|-----|
| Add column to each row (same group value) | `over()` |
| Aggregate to fewer rows | `group_by().agg()` |
| Need to filter groups | `group_by().filter()` |
| Running calculation within group | `over()` + cumulative functions |

## Common Errors

### Need Sort Before Over

```python
# Error: Results may be wrong without sorting
df.with_columns([
    pl.col("close").pct_change(1).over("code").alias("ret"),
])

# Fix: Sort first
df.sort(["code", "date"]).with_columns([
    pl.col("close").pct_change(1).over("code").alias("ret"),
])
```

### Empty Groups

```python
# When group has only 1 row, std() = null
df.with_columns([
    pl.col("ret").std().over("date")  # May produce nulls
])
```

## Trace Up ↑

| Grouping Issue | Trace To |
|----------------|----------|
| "How to calculate industry neutralized factor?" | m14-factor-combination |
| "Need to rank within industry" | domain-stock-selection |
| "Group stats are wrong" | m04-null-handling (nulls affect aggregation) |

## Related Skills

| When | See |
|------|-----|
| Factor combination | m14-factor-combination |
| Null handling | m04-null-handling |
| Stock selection | domain-stock-selection |