---
name: domain-factor-research
description: "因子研究领域. IC分析、分层回测、因子评估. Triggers: IC, IR, 分层, quantile, factor analysis, 因子分析, 预测能力"
user-invocable: false
---

# Factor Research Domain

> **Layer 3: Domain Constraints**

Domain rules for factor research and evaluation.

## Core Question

**How do I evaluate if a factor is any good?**

## Factor Evaluation Metrics

### IC (Information Coefficient)

| IC Range | Interpretation |
|----------|----------------|
| > 0.05 | Strong factor |
| 0.02-0.05 | Moderate factor |
| 0-0.02 | Weak factor |
| < 0 | No predictive power |

### IC Computation

```python
def calculate_ic(factor_df: pl.DataFrame, factor_col: str, ret_col: str = "ret_1d") -> pl.DataFrame:
    """Calculate cross-sectional IC for each date."""
    return (
        factor_df.group_by("date").agg([
            pl.corr(pl.col(factor_col), pl.col(ret_col)).alias("ic"),
        ])
    )
```

### IR (Information Ratio)

```python
def calculate_ir(ic_series: pl.Series) -> float:
    """Calculate IR = mean(IC) / std(IC)"""
    return ic_series.mean() / ic_series.std()

# Annualized IR
annualized_ir = ir * (250 ** 0.5)
```

### IC Decay

```python
# IC at different horizons
for horizon in [1, 5, 10, 20]:
    ic_horizon = calculate_ic(factor_df, "factor", f"ret_{horizon}d")
    print(f"IC@{horizon}: {ic_horizon['ic'].mean():.4f}")
```

## Layered Return Analysis (分层回测)

### Quantile Analysis

```python
from alphamaster.polens import FactorAnalyzer

# Create analyzer
analyzer = FactorAnalyzer(
    rack.get_data(),
    group_col="industry"  # Group by industry for neutral analysis
)

# Preprocess with quantiles
analyzer.preprocess(periods=[1, 5, 10], quantiles=5)

# Analyze
analyzer.analyze()

# Get quantile returns
quantile_returns = analyzer.quantile_returns()
# Shows: top quantile vs bottom quantile spread
```

### Long-Short Spread

```python
# Top 20% vs Bottom 20%
spread = analyzer.quantile_returns().select([
    pl.col("ret_Q5") - pl.col("ret_Q1")  # Q5 - Q1 spread
])
```

## Factor Decay Analysis

### IC over Time

```python
# Rolling IC (e.g., 20-day)
ic_df = calculate_ic(factor_df, "factor", "ret_1d")
ic_df.with_columns([
    pl.col("ic").rolling_mean(20).alias("ic_ma20"),
])
```

### Turnover Analysis

```python
# Stock turnover between rebalancing periods
def calculate_turnover(weight_df: pl.DataFrame, prev_weight_df: pl.DataFrame) -> pl.DataFrame:
    merged = weight_df.join(
        prev_weight_df,
        on=["date", "code"],
        how="outer",
        suffix=["_curr", "_prev"]
    ).with_columns([
        pl.col("weight_curr").fill_null(0),
        pl.col("weight_prev").fill_null(0),
    ])

    return merged.with_columns([
        (pl.col("weight_curr") - pl.col("weight_prev").abs()).sum().over("date").alias("turnover")
    ])
```

## Factor Quality Indicators

### Stability

| Indicator | Good | Bad |
|-----------|------|-----|
| IC t-stat | > 2.0 | < 1.0 |
| IC decayed correlation | > 0.8 | < 0.5 |
| Rank IC | Stable | Jittery |

### Predictive Horizon

```
IC@1 > IC@20: Factor works best at short horizons (reversal)
IC@20 > IC@1: Factor has predictive power over month (momentum)
```

## Common Patterns

### Factor Research Workflow

```python
from alphamaster.rack import Rack
from alphamaster.polens import FactorAnalyzer

def research_factor(factor_df: pl.DataFrame, factor_name: str = "factor"):
    """Full factor research workflow."""

    # 1. Setup Rack
    rack = Rack()
    rack.load_prices("2023-01-01", "2023-12-31")
    rack.set_factor(factor_df)

    # 2. Analyze
    analyzer = FactorAnalyzer(rack.get_data(), group_col="industry")
    analyzer.preprocess(periods=[1, 5, 10, 20], quantiles=5)
    analyzer.analyze()

    # 3. Get statistics
    stats = analyzer.summary_stats()
    print(f"IC Mean: {stats['ic_mean']:.4f}")
    print(f"IC IR: {stats['ic_ir']:.4f}")

    # 4. Visualize
    analyzer.plot("ic_ts")          # IC time series
    analyzer.plot("quantile_cum")  # Cumulative quantile returns

    return analyzer
```

### IC Visualization

```python
# IC time series
analyzer.plot("ic_ts")

# IC distribution
analyzer.plot("ic_dist")

# Quantile cumulative returns
analyzer.plot("quantile_cum")
```

## Factor Diagnostic Checklist

- [ ] IC Mean > 0.02
- [ ] IC IR > 0.5
- [ ] IC is stable over time
- [ ] Top quantile outperforms bottom
- [ ] Turnover is reasonable (< 100%)
- [ ] Works across different market regimes

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Only looking at IC mean | Also check IC stability (IR) |
| Ignoring turnover | High turnover = high transaction costs |
| Not checking decay | IC@5 vs IC@20 tells about horizon |
| Not checking by market regime | Bull vs bear market performance |

## Trace Down ↓

| Research Step | Implementation |
|---------------|----------------|
| IC calculation | Use polens-usage |
| Cross-sectional rank | m03-grouping-aggregation |
| Factor combination | m14-factor-combination |

## Related Skills

| When | See |
|------|-----|
| Polens usage | polens-usage |
| Factor ranking | m03-grouping-aggregation |
| Factor combination | m14-factor-combination |
| Backtesting | domain-backtest |