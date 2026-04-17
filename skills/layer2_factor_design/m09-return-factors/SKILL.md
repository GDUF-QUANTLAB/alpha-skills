---
name: m09-return-factors
description: "收益率因子设计. 单期收益、累计收益、年化收益计算. Triggers: return, pct_change, cumulative, 年化, 收益率, ret, 收益"
user-invocable: false
---

# Return Factors

> **Layer 2: Factor Design**

Designing return-based factors for stock selection.

## Core Question

**Which return calculation method should I use?**

## Design Choices

### Single Period Return

| Method | Expression | Use Case |
|--------|------------|----------|
| Simple return | `pct_change(n)` | Most common, additive |
| Log return | `ln(close / close.shift(n))` | Additive across time, normal distribution |
| Excess return | `pct_change(n) - benchmark` | Alpha identification |

### Time Horizon

| Horizon | Expression | Factor Name |
|---------|------------|-------------|
| 1 day | `pct_change(1)` | Short-term reversal |
| 5 day | `pct_change(5)` | Weekly momentum |
| 20 day | `pct_change(20)` | Monthly momentum |
| 60 day | `pct_change(60)` | Quarterly momentum |
| 120 day | `pct_change(120)` | Semi-annual momentum |
| 250 day | `pct_change(250)` | Annual momentum |

## Implementation Patterns

### Basic Return Factor

```python
def calculate_return_factor(df: pl.DataFrame, window: int = 20) -> pl.DataFrame:
    """Calculate return factor with null handling."""
    return (
        df.with_columns([
            pl.col("close").pct_change(window).alias(f"ret_{window}d"),
        ])
        .filter(pl.col("volume") > 0)  # Remove stop-trading
        .filter(pl.col(f"ret_{window}d").is_not_null())
    )
```

### Cumulative Return

```python
# Rolling cumulative return (compounding)
cum_ret = (1 + pl.col("close").pct_change(1)).rolling_prod(window) - 1

# Example: 20-day cumulative return
df.with_columns([
    (1 + pl.col("ret_1d")).rolling_prod(20).alias("cum_ret_20d"),
])
```

### Annualized Return

```python
# From simple return
annual_ret = (1 + simple_ret) ** (250 / window) - 1

# From cumulative return
annual_ret = (1 + cum_ret) ** (250 / window) - 1
```

### Log Return

```python
import numpy as np

df.with_columns([
    (np.log(pl.col("close") / pl.col("close").shift(window))).alias(f"log_ret_{window}d"),
])

# Log return properties:
# - Additive across time periods
# - Symmetric (log(-x) undefined for negative returns)
# - Better for statistical modeling
```

## Design Considerations

### Reversal vs Momentum

| Factor | Window |预期收益方向 | 说明 |
|--------|--------|-------------|------|
| 短期反转 | 1-5天 | 负相关 | 短期价格回归 |
| 中期动量 | 20-60天 | 正相关 | 趋势延续 |
| 长期反转 | 120-250天 | 负相关 | 周期的均值回归 |

### Return Decay

```python
# Weighted return (recent more important)
# Exponential decay: weight = 0.9^n for n days ago
weighted_ret = (
    pl.col("ret_1d") * 0.9 +
    pl.col("ret_1d").shift(1) * 0.9**2 +
    pl.col("ret_1d").shift(2) * 0.9**3 +
    ...
)
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Using simple sum of returns | Use compounding: `(1+r1)*(1+r2)-1` |
| Ignoring stop-trading days | Filter `volume > 0` |
| Using price instead of return | Price doesn't predict, return does |
| Not annualizing for comparison | Annualize: `(1+r)^(250/n)-1` |

## Factor Combination

### Return as Building Block

```
Return factors are often the BASE for other factors:
- Momentum: sorted by return
- Volatility: std of returns
- Beta: covariance of stock return with market return
```

## Trace Down ↓

| Return Factor | Implementation |
|---------------|----------------|
| Need pct_change | → m02-factor-expressions |
| Handle nulls | → m04-null-handling |
| Cross-sectional rank | → m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Implementation | m02-factor-expressions |
| Null handling | m04-null-handling |
| Momentum factors | m12-momentum-factors |
| Risk factors | m13-risk-factors |