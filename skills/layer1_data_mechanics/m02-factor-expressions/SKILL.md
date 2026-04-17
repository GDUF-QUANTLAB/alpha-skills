---
name: m02-factor-expressions
description: "因子表达式编写. pct_change, rolling, rank, 因子计算表达式. Triggers: pct_change, rolling, rank, expression, factor, 因子, 滚动计算"
user-invocable: false
---

# Factor Expressions

> **Layer 1: Data Mechanics**

Writing Polars expressions for factor calculations.

## Core Question

**How do I write factor calculation expressions?**

## Return Calculations

### Single Period Return

```python
# n-day return (most common)
pl.col("close").pct_change(n)

# Example: 5-day return
ret_5d = pl.col("close").pct_change(5)
```

### Cumulative Return

```python
# Rolling cumulative return
(1 + pl.col("close").pct_change(1)).rolling_prod(window) - 1

# Example: 20-day cumulative return
cum_ret_20d = (1 + pl.col("close").pct_change(1)).rolling_prod(20) - 1
```

### Annualized Return

```python
# From cumulative return
annual_ret = (1 + cum_ret) ** (250 / window) - 1

# Example: 20-day return annualized
ret_20d_annual = (1 + pl.col("close").pct_change(20)) ** (250 / 20) - 1
```

## Rolling Window Functions

```python
# Rolling mean
pl.col("close").rolling_mean(window=20)

# Rolling std
pl.col("close").rolling_std(window=20)

# Rolling sum
pl.col("volume").rolling_sum(window=5)

# Rolling max/min
pl.col("high").rolling_max(window=10)
pl.col("low").rolling_min(window=10)
```

### Rolling Median

```python
pl.col("close").rolling_median(window=20)
```

## Ranking

### Within Group

```python
# Rank by value (ascending, so highest value = highest rank)
pl.col("ret_5d").rank()

# Rank descending (highest value = rank 1)
pl.col("ret_5d").rank(descending=True)

# Percent rank (0-1)
pl.col("ret_5d").rank(pct=True)
```

### Cross-sectional Rank

```python
# Rank within date (all stocks on same day)
df.with_columns([
    pl.col("ret_5d").rank().over("date"),  # Higher return = higher rank
])
```

### Group Rank

```python
# Rank within industry on each date
df.with_columns([
    pl.col("ret_5d").rank().over(["date", "industry"]),
])
```

## Time Series Operations

### Shift

```python
# Lag (shift down)
pl.col("close").shift(1)  # Yesterday's close

# Lead (shift up)
pl.col("close").shift(-1)  # Tomorrow's close

# Use case: Calculate return from open to close
(df.with_columns([
    (pl.col("close") / pl.col("open") - 1).alias("intraday_return"),
]))
```

### Difference

```python
# First difference
pl.col("close").diff()

# n-th difference
pl.col("close").diff(n)
```

## Factor Expression Patterns

### Momentum Factor

```python
# Classic momentum: 20-day return
momentum_20d = pl.col("close").pct_change(20)

# With rank (normalized momentum)
(df.with_columns([
    pl.col("close").pct_change(20).rank().over("date").alias("momentum_rank"),
]))
```

### Mean Reversion Factor

```python
# Distance from moving average
(df.with_columns([
    (pl.col("close") / pl.col("close").rolling_mean(20) - 1).alias("ma_distance"),
]))
```

### Volatility Factor

```python
# Rolling std of returns
vol_20d = pl.col("close").pct_change(1).rolling_std(window=20)

# Annualized volatility
vol_annual = vol_20d * (250 ** 0.5)
```

## Common Patterns

### Chain Multiple Calculations

```python
factor_df = (
    df.with_columns([
        # Returns
        ret_1d=pl.col("close").pct_change(1),
        ret_5d=pl.col("close").pct_change(5),
        ret_20d=pl.col("close").pct_change(20),
    ])
    .with_columns([
        # Rolling statistics
        vol_20d=pl.col("ret_1d").rolling_std(20),
        vol_60d=pl.col("ret_1d").rolling_std(60),
    ])
    .with_columns([
        # Ranks
        rank_5d=pl.col("ret_5d").rank().over("date"),
        rank_20d=pl.col("ret_20d").rank().over("date"),
    ])
)
```

### Over Partition

```python
# Calculate within each stock
df.with_columns([
    pl.col("close").pct_change(20).over("code").alias("ret_20d_by_stock"),
])

# Calculate within date (cross-sectional)
df.with_columns([
    pl.col("ret_20d").rank().over("date").alias("rank_in_date"),
])
```

## Error Patterns

| Error | Cause | Fix |
|-------|-------|-----|
| `ComputeError: division by zero` | pct_change with 0 in denominator | Use m04-null-handling first |
| `Null in rank` | Nulls in column being ranked | Filter or fill nulls first |
| Wrong results with shift(1) | Not sorting by date first | Sort by ["code", "date"] first |

## Trace Up ↑

| Expression Issue | Trace To |
|-----------------|----------|
| "pct_change gives wrong results" | m09-return-factors (which return type?) |
| "rolling mean is NaN" | m04-null-handling (need to handle nulls) |
| "rank is wrong" | m03-grouping (should use over?) |

## Related Skills

| When | See |
|------|-----|
| Return factor design | m09-return-factors |
| Null handling | m04-null-handling |
| Grouped operations | m03-grouping-aggregation |