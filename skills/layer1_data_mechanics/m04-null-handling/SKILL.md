---
name: m04-null-handling
description: "空值处理. is_null, fill, drop, forward_fill, NaN处理. Triggers: null, nan, is_null, fill, drop, 空值, NaN, forward_fill"
user-invocable: false
---

# Null Handling

> **Layer 1: Data Mechanics**

Handling missing values in Polars DataFrames for financial time series.

## Core Question

**How do I handle missing/null values in factor calculations?**

## Understanding Nulls in Financial Data

### When Nulls Occur

1. **Stop trading days**: Stock paused trading, no price data
2. **Holidays**: No trading data for any stock
3. **Data gaps**: Missing records in source data
4. **Calculation results**: Division by zero, empty windows

### Why They Matter

- `pct_change`: Zero in denominator → infinite or null
- `rolling_mean`: Window with nulls → null result
- `rank`: Null values → unpredictable ordering

## Detection

```python
# Check for nulls
df.select([
    pl.col("close").is_null().sum().alias("null_count"),
    pl.col("volume").is_null().sum().alias("vol_null_count"),
])

# Show rows with nulls
df.filter(pl.col("close").is_null())

# Count nulls per column
df.null_count()
```

## Filtering Nulls

### Remove Rows with Nulls

```python
# Drop rows where close is null
df.filter(pl.col("close").is_not_null())

# Drop rows where ANY column is null
df.drop_nulls()

# Drop rows where SPECIFIC columns are null
df.drop_nulls(subset=["close", "volume"])
```

### Filter Context: Stop Trading Days

```python
# Most common: remove stop-trading days
df.filter(pl.col("volume") > 0)  # Volume = 0 means no trading

# Or explicitly check price
df.filter(pl.col("close").is_not_null())
```

## Filling Nulls

### Fill with Specific Value

```python
# Fill with zero (common for volume)
df.with_columns([
    pl.col("volume").fill_null(0),
])

# Fill with mean
df.with_columns([
    pl.col("volume").fill_null(pl.col("volume").mean()),
])
```

### Forward Fill (Last Known Value)

```python
# Forward fill (carry last value forward)
df.with_columns([
    pl.col("close").forward_fill(),
])

# Forward fill within groups (per stock)
df.with_columns([
    pl.col("close").forward_fill().over("code"),
])
```

### Backward Fill

```python
# Backward fill (carry next value backward)
df.with_columns([
    pl.col("close").backward_fill(),
])
```

### Fill with Interpolation

```python
# Linear interpolation
df.with_columns([
    pl.col("close").interpolate(method="linear"),
])
```

## Handling Division by Zero

### pct_change with Zero Prices

```python
# Problem: Stock with price=0 gives inf or null
# Solution: Filter first
(df.filter(pl.col("close") > 0)
   .with_columns([
       pl.col("close").pct_change(5).alias("ret_5d"),
   ]))

# Alternative: Use clip to handle near-zero
df.with_columns([
    pl.col("close").clip(lower=0.01),  # Avoid division by zero
]).with_columns([
    pl.col("close").pct_change(5).alias("ret_5d"),
])
```

### Safe Division Pattern

```python
# Safe return calculation
df.with_columns([
    (pl.col("close") / pl.col("close").shift(1) - 1).fill_null(0)
])

# Or using pct_change which handles some cases
df.with_columns([
    pl.col("close").pct_change(5).fill_null(0)
])
```

## Rolling Window Nulls

### Window with Minimum Observations

```python
# Only compute if at least N observations
pl.col("close").rolling_mean(window_size=20, min_samples=10)
```

### Fill Before Rolling

```python
# Forward fill then compute rolling mean
df.with_columns([
    pl.col("close").forward_fill().rolling_mean(20),
])
```

## Null-Safe Expressions

```python
# When you expect many nulls, use safe operations
df.with_columns([
    pl.col("ret_5d").fill_null(0).clip(-1, 1),  # Clip extreme values
])
```

## Common Patterns

### Pattern 1: Price Data with Stops

```python
def calculate_returns(price_df: pl.DataFrame) -> pl.DataFrame:
    """Calculate returns, handling stop-trading days."""
    return (
        price_df
        .filter(pl.col("volume") > 0)  # Remove stop-trading days
        .with_columns([
            pl.col("close").pct_change(1).alias("ret_1d"),
            pl.col("close").pct_change(5).alias("ret_5d"),
        ])
        .filter(pl.col("ret_5d").is_not_null())  # Remove calculation nulls
    )
```

### Pattern 2: Factor with Null Handling

```python
def calculate_momentum(df: pl.DataFrame) -> pl.DataFrame:
    """Calculate momentum with robust null handling."""
    return (
        df.with_columns([
            pl.col("close").pct_change(20).alias("raw_momentum"),
        ])
        # Handle infinite values from division
        .with_columns([
            pl.col("raw_momentum").replace(float('inf'), None),
            pl.col("raw_momentum").replace(float('-inf'), None),
        ])
        # Fill with 0 (neutral momentum)
        .with_columns([
            pl.col("raw_momentum").fill_null(0),
        ])
        # Clip extreme values
        .with_columns([
            pl.col("raw_momentum").clip(-1, 1).alias("momentum"),
        ])
    )
```

### Pattern 3: Cross-sectional Rank with Nulls

```python
# Rank only non-null values, nulls get null rank
df.with_columns([
    pl.col("factor").rank().over("date").fill_null(0),  # Nulls become 0
])
```

## Error Patterns

| Error | Cause | Fix |
|-------|-------|-----|
| `ComputeError: division by zero` | pct_change with 0 | Filter `volume > 0` first |
| `Null value in rank` | Nulls in column | Fill or filter nulls first |
| All NaN after rolling | Window all nulls | Use `min_samples` parameter |
| Strange values after fill | Forward fill propagation | Check if fill strategy is appropriate |

## Null Check Workflow

```python
# Before factor calculation
1. df.null_count()  # See where nulls are
2. Understand WHY nulls exist (stop trading? holiday?)
3. Decide: filter OR fill
4. If fill: choose method (zero/forward/mean)
5. Validate: check for remaining nulls
```

## Trace Up ↑

| Null Issue | Trace To |
|------------|----------|
| "Still getting division errors" | m02-factor-expressions (use safe patterns) |
| "Forward fill creates look-ahead bias" | domain-backtest (avoid in backtest) |
| "Nulls in rank break everything" | m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Factor expressions | m02-factor-expressions |
| Grouped aggregation | m03-grouping-aggregation |
| Stock selection filter | domain-stock-selection |