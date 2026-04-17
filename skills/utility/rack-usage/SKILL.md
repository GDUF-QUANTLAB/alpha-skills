---
name: rack-usage
description: "Rack数据整合. load_prices, set_factor, 数据缓存. Triggers: rack, load_prices, set_factor, 行情数据, data loader"
user-invocable: true
---

# Rack Usage

> **Utility: Data Integration**

Using Rack to load and integrate price data with factors.

## Core Question

**How do I use Rack to manage price data and factor integration?**

## Rack Overview

```python
from alphamaster.rack import Rack

# Initialize
rack = Rack()

# Load price data
rack.load_prices(start_date, end_date)

# Set factor
rack.set_factor(factor_df)

# Get combined data
data = rack.get_data()
```

## Core Operations

### Load Price Data

```python
from alphamaster.rack import Rack

rack = Rack()

# Load trading data
rack.load_prices("2023-01-01", "2023-12-31")

# Check loaded data
print(rack.get_data().schema)
# Columns: date, code, open, high, low, close, volume, amount
```

### Set Factor

```python
# Your factor DataFrame
factor_df = pl.DataFrame({
    "date": ["2023-01-03", "2023-01-03"],
    "code": ["000001", "000002"],
    "factor_value": [0.5, 0.8],
})

# Set factor
rack.set_factor(factor_df)

# Get combined data
combined = rack.get_data()
# Contains: price columns + factor_value column
```

### Data Caching

```python
# Rack caches price data automatically
# Changing factor doesn't reload prices

# Clear cache if needed
rack.clear_cache()

# Reload with new date range
rack.load_prices("2024-01-01", "2024-12-31")
```

## Common Patterns

### Basic Factor Loading

```python
from alphamaster.rack import Rack

def load_factor_data(start_date: str, end_date: str, factor_df: pl.DataFrame):
    """Load price data and set factor."""
    rack = Rack()
    rack.load_prices(start_date, end_date)
    rack.set_factor(factor_df)
    return rack.get_data()
```

### Multi-Factor Integration

```python
# Add multiple factors
rack.load_prices("2023-01-01", "2023-12-31")

# Set first factor
rack.set_factor(factor1_df, name="factor1")

# Add second factor
rack.add_factor(factor2_df, name="factor2")

# Get all data
all_data = rack.get_data()
```

### Factor Alignment

```python
# Rack automatically aligns factor to price dates
# Only factor values for dates in price data are kept

# If factor has dates not in price data: ignored
# If price data missing factor dates: factor = null for those dates
```

## Rack Methods

### load_prices

```python
def load_prices(self, start_date: str, end_date: str, force: bool = False):
    """Load price data.

    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        force: Force reload even if cached
    """
```

### set_factor

```python
def set_factor(self, factor_df: pl.DataFrame, name: str = "factor"):
    """Set factor DataFrame.

    Args:
        factor_df: DataFrame with date, code columns + factor value
        name: Factor name for column
    """
```

### get_data

```python
def get_data(self) -> pl.DataFrame:
    """Get combined price + factor data."""
```

## Error Handling

| Issue | Solution |
|-------|----------|
| "No data for date range" | Check date format (YYYY-MM-DD) |
| "Columns not found" | Ensure factor_df has date, code columns |
| "Factor not aligned" | Use rack's automatic alignment |

## Trace Up ↑

| Task | Rack Usage |
|------|------------|
| Factor analysis | Use with polens-usage |
| Backtesting | Use with domain-backtest |

## Trace Down ↓

| Rack Operation | Implementation |
|---------------|----------------|
| Factor calculation | m02-factor-expressions |
| Null handling | m04-null-handling |

## Related Skills

| When | See |
|------|-----|
| Data loading | alpha-data-guide |
| Factor calculation | m02-factor-expressions |
| Factor analysis | polens-usage |
| Backtesting | domain-backtest |