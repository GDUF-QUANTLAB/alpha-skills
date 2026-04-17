---
name: m01-polars-basics
description: "Polars基础操作. DataFrame操作、列选择、表达式构建. Triggers: polars, dataframe, select, with_columns, schema, dtypes, error, 报错, 列"
user-invocable: false
---

# Polars Basics

> **Layer 1: Data Mechanics**

Core Polars operations for financial time series data manipulation.

## Core Question

**How do I manipulate DataFrame columns and expressions?**

## Essential Operations

### 1. Select Columns

```python
import polars as pl

# Select specific columns
df.select(["date", "code", "close"])

# Select with pl.col
df.select([
    pl.col("date"),
    pl.col("code"),
    pl.col("close"),
])

# Select all columns except some
df.drop("amount", "open")
```

### 2. Add/Modify Columns

```python
# Add new column
df.with_columns([
    pl.col("close").alias("price"),
])

# Modify existing
df.with_columns([
    pl.col("close").round(2),  # Round to 2 decimals
])

# Multiple at once
df.with_columns([
    pl.col("close").alias("price"),
    pl.col("volume").alias("vol"),
    (pl.col("close") * 1.0).alias("price_copy"),
])
```

### 3. Filter Rows

```python
# Filter by condition
df.filter(pl.col("volume") > 0)

# Multiple conditions
df.filter(
    (pl.col("volume") > 0) &
    (pl.col("close") > 10)
)

# Filter by date range
df.filter(
    pl.col("date").is_between("2023-01-01", "2023-12-31")
)

# Filter by list
df.filter(pl.col("code").is_in(["000001", "000002"]))
```

### 4. Sort

```python
# Sort by column
df.sort("date")

# Sort by multiple
df.sort(["date", "code"])

# Descending sort
df.sort("close", descending=True)
```

## Expression Basics

### Arithmetic

```python
df.with_columns([
    (pl.col("high") - pl.col("low")).alias("range"),
    (pl.col("close") / pl.col("open") - 1).alias("open_close_return"),
])
```

### Comparisons

```python
df.with_columns([
    (pl.col("close") > pl.col("open")).alias("is_up"),
    (pl.col("volume") >= pl.col("volume").mean()).alias("high_volume"),
])
```

### Aggregations (Row-level)

```python
df.with_columns([
    pl.col(["open", "high", "low", "close"]).mean().alias("avg_price"),
    pl.col(["high", "low"]).max().alias("max_price"),
])
```

## Common Errors

### ColumnNotFoundError

```python
# Error: Column 'Close' not found (case sensitive)
df.select(["Close"])  # Wrong case

# Fix: Use correct column name
df.select(["close"])  # Or use pl.col("Close")

# Check schema first
print(df.schema)  # Shows all column names and types
```

### Duplicated Column Names

```python
# Error: After with_columns, if you use same alias twice
df.with_columns([
    pl.col("close").alias("price"),
    pl.col("open").alias("price"),  # Duplicate!
])

# Fix: Use unique aliases
df.with_columns([
    pl.col("close").alias("close_price"),
    pl.col("open").alias("open_price"),
])
```

### Type Mismatch

```python
# Error: Cannot compare String with Int
df.filter(pl.col("code") == 000001)  # code is String, 000001 is Int

# Fix: Use correct types
df.filter(pl.col("code") == "000001")

# Or cast if needed
df.filter(pl.col("code") == pl.lit("000001").cast(pl.Int64))
```

## Schema Operations

```python
# View schema
print(df.schema)

# Rename columns
df.rename({"close": "price", "volume": "vol"})

# Cast types
df.with_columns([
    pl.col("date").str.to_date(),
    pl.col("volume").cast(pl.Float64),
])
```

## Trace to Other Skills

| Issue | Skill |
|-------|-------|
| Need to calculate factor values | m02-factor-expressions |
| Need to handle NaN/null values | m04-null-handling |
| Need to group by stock | m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Factor expressions | m02-factor-expressions |
| Grouped operations | m03-grouping-aggregation |
| Null handling | m04-null-handling |