---
name: alpha-coding-standards
description: "Alpha Lab编码规范. 代码风格、命名约定、最佳实践. Triggers: style, format, naming, convention, 代码规范, 命名, best practice"
user-invocable: true
---

# Alpha Lab Coding Standards

> **Core: Coding Conventions**

Coding conventions and best practices for Alpha Lab factor development.

## Naming Conventions

### Variables

| Type | Convention | Example |
|------|------------|---------|
| DataFrame | `df` or descriptive | `price_df`, `factor_df` |
| Series | `col_name` pattern | `close`, `ret_5d` |
| List | plural or `_list` | `codes`, `date_list` |
| Scalar | descriptive | `start_date`, `threshold` |

### Functions

| Type | Convention | Example |
|------|------------|---------|
| Factor calculation | `calculate_<factor>` | `calculate_momentum()` |
| Data loading | `load_<data>` | `load_price_data()` |
| Analysis | `analyze_<subject>` | `analyze_ic()` |
| Transform | `<verb>_<noun>` | `fill_nulls()`, `filter_stocks()` |

### Polars Expressions

```python
# GOOD: Clear, descriptive
(
    df.with_columns([
        pl.col("close").pct_change(5).alias("ret_5d"),
        pl.col("volume").rolling_mean(20).alias("vol_ma20"),
    ])
)

# BAD: Unclear abbreviations
(
    df.with_columns([
        pl.col("c").pct_change(5).alias("r5"),
        pl.col("v").rolling_mean(20).alias("vm20"),
    ])
)
```

## Code Structure

### Recommended: Chain Expressions

```python
# GOOD: Chained expressions for readability
factor_df = (
    df.with_columns([
        ret_1d=pl.col("close").pct_change(1),
        ret_5d=pl.col("close").pct_change(5),
        ret_20d=pl.col("close").pct_change(20),
    ])
    .filter(pl.col("volume") > 0)  # Remove stop-trading days
    .with_columns([
        rank_5d=pl.col("ret_5d").rank(),
        rank_20d=pl.col("ret_20d").rank(),
    ])
    .select(["date", "code", "rank_5d", "rank_20d"])
)
```

### Avoid: Intermediate Variables

```python
# GOOD: Single chain
result = (df.with_columns(...).filter(...).select(...))

# AVOID: Too many intermediate variables
temp1 = df.with_columns(...)
temp2 = temp1.filter(...)
temp3 = temp2.select(...)
result = temp3
```

## Factor Expression Patterns

### Return Calculation

```python
# Single period return
pl.col("close").pct_change(n)  # n-day return

# Cumulative return (window)
(1 + pl.col("ret_1d")).rolling_prod(n) - 1

# Annualized return
((1 + cum_ret) ** (250 / n) - 1)
```

### Grouped Operations

```python
# Group by stock, calculate within group
df.with_columns([
    ret_5d=pl.col("close").pct_change(5).over("code"),
])

# Rank within group
df.with_columns([
    rank_ret=pl.col("ret_5d").rank().over("date"),
])
```

### Null Handling

```python
# Filter out nulls
df.filter(pl.col("ret_5d").is_not_null())

# Fill with forward value
df.with_columns([
    close_filled=pl.col("close").forward_fill(),
])

# Fill with specific value
df.with_columns([
    volume_filled=pl.col("volume").fill_null(0),
])
```

## File Organization

```
project/
├── factors/
│   ├── __init__.py
│   ├── momentum.py      # Momentum factors
│   ├── quality.py       # Quality factors
│   └── risk.py          # Risk factors
├── analysis/
│   ├── __init__.py
│   ├── ic.py            # IC analysis
│   └── backtest.py      # Backtest utilities
├── data/
│   ├── __init__.py
│   ├── loader.py        # Data loading functions
│   └── processor.py     # Data processing
└── config.py            # Configuration
```

## Documentation

### Docstring Format

```python
def calculate_momentum(df: pl.DataFrame, window: int = 20) -> pl.DataFrame:
    """Calculate momentum factor.

    Args:
        df: Price data with 'date', 'code', 'close' columns
        window: Lookback period in days

    Returns:
        DataFrame with 'ret_{window}d' column

    Example:
        >>> df = calculate_momentum(price_df, window=20)
        >>> df.head()
    """
    return df.with_columns([
        pl.col("close").pct_change(window).alias(f"ret_{window}d")
    ])
```

## Performance Tips

### Use Lazy Evaluation

```python
# GOOD: Use lazy when possible
result = (
    df.lazy()
    .with_columns([...])
    .filter(...)
    .collect()
)

# Only when needed: collect early
# AVOID: df.lazy().filter(...).collect().with_columns([...])
```

### Avoid Collect in Loop

```python
# BAD: Collect in loop
for date in dates:
    result = df.filter(pl.col("date") == date).collect()  # Slow!

# GOOD: Filter first, then collect once
result = df.filter(pl.col("date").is_in(dates)).collect()
```

## Error Handling

### Validate Input

```python
def calculate_factor(df: pl.DataFrame, window: int) -> pl.DataFrame:
    # Validate
    if window < 1:
        raise ValueError(f"window must be >= 1, got {window}")

    required_cols = {"date", "code", "close"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    # Implementation
    return df.with_columns([...])
```

## Related Skills

| When | See |
|------|-----|
| Actual factor calculations | m02-factor-expressions |
| Handle null values | m04-null-handling |
| Grouped operations | m03-grouping-aggregation |