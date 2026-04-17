---
name: domain-stock-selection
description: "选股领域. 股票筛选、权重分配、行业暴露控制. Triggers: 选股, stock selection, 权重, weight, 行业暴露, industry, portfolio, 组合"
user-invocable: false
---

# Stock Selection Domain

> **Layer 3: Domain Constraints**

Domain rules and constraints for stock selection and portfolio construction.

## Core Question

**What are the business rules for stock selection?**

## Domain Rules

### Stock Filters

| Rule | Constraint | Implementation |
|------|------------|----------------|
| 流动性 | 日均成交≥1000万 | `df.filter(pl.col("amount") > 10_000_000)` |
| 价格 | 股价 > 1元 | `df.filter(pl.col("close") > 1)` |
| 停牌 | 仅选择交易日期 | `df.filter(pl.col("volume") > 0)` |
| ST | 排除ST股票 | 需要 `is_st` 字段过滤 |

### Position Limits

| Rule | Constraint |
|------|------------|
| 单票权重 | ≤5% |
| 行业权重 | ≤20% |
| 前10大持仓 | ≤50% |

### Diversification

```
Good portfolio:
- 30-50 stocks
- Industry spread across 5+ sectors
- No single stock > 5%
- No single industry > 20%
```

## Weighting Methods

### Equal Weight

```python
# Each stock gets equal weight
n_stocks = 30
weight = 1 / n_stocks
```

### Factor Weighting

```python
# Weight by factor value (higher factor = higher weight)
# First rank, then normalize to weights
total_rank = pl.col("factor_rank").sum().over("date")
weight = pl.col("factor_rank") / pl.col("total_rank")
```

### Inverse Volatility Weighting

```python
# Lower volatility stocks get higher weight
df.with_columns([
    inv_vol=1 / pl.col("vol_20d"),
]).with_columns([
    total_inv_vol=pl.col("inv_vol").sum().over("date"),
    weight=pl.col("inv_vol") / pl.col("total_inv_vol"),
])
```

### Risk Parity

```python
# Each asset contributes equally to portfolio risk
# Weight = 1 / (vol * correlation)
```

## Industry Constraints

### Industry Neutral

```python
# Target: Industry weight = market cap weight
# Deviation: |portfolio_weight - market_weight| ≤ threshold

# Industry neutralization
df.with_columns([
    industry_weight=pl.col("weight").sum().over(["date", "industry"]),
    market_weight=pl.col("mkt_cap").sum().over(["date", "industry"]) /
                   pl.col("mkt_cap").sum().over("date"),
    (pl.col("industry_weight") - pl.col("market_weight")).alias("industry_dev"),
])
```

### Sector Concentration

```python
# Max 20% in any sector
sector_weights = df.group_by(["date", "sector"]).agg([
    pl.col("weight").sum().alias("sector_weight")
])

sector_weights.filter(pl.col("sector_weight") <= 0.20)
```

## Stock Selection Process

### Step 1: Filter Universe

```python
def filter_universe(df: pl.DataFrame, date: str) -> pl.DataFrame:
    """Filter to tradable stocks."""
    return (
        df.filter(pl.col("date") == date)
        .filter(pl.col("volume") > 0)  # Not suspended
        .filter(pl.col("close") > 1)    # Price > 1
        .filter(pl.col("amount") > 10_000_000)  # Liquid enough
    )
```

### Step 2: Score Stocks

```python
def score_stocks(df: pl.DataFrame) -> pl.DataFrame:
    """Score stocks by factor."""
    return (
        df.with_columns([
            pl.col("factor").rank().over("date").alias("factor_rank"),
        ])
    )
```

### Step 3: Select and Weight

```python
def select_and_weight(df: pl.DataFrame, top_n: int = 30) -> pl.DataFrame:
    """Select top N stocks and assign weights."""
    return (
        df.sort("factor_rank", descending=True)
        .group_by("date")
        .head(top_n)
        .with_columns([
            (pl.col("factor_rank") / pl.col("factor_rank").sum()).alias("weight")
        ])
    )
```

## Common Patterns

### Top N Selection

```python
# Select top 30 stocks by factor
df.sort("factor", descending=True).group_by("date").head(30)
```

### Long-Short Portfolio

```python
# Long top 20%, short bottom 20%
df_with_rank = df.with_columns([
    pl.col("factor").rank().over("date").alias("factor_rank"),
    total_stocks=pl.col("factor_rank").count().over("date"),
])

# Long books
long_stocks = df_with_rank.filter(
    pl.col("factor_rank") > pl.col("total_stocks") * 0.8
).with_columns([
    pl.lit(1.0 / pl.col("long_rank").count()).alias("weight")
])

# Short books
short_stocks = df_with_rank.filter(
    pl.col("factor_rank") < pl.col("total_stocks") * 0.2
).with_columns([
    pl.lit(-1.0 / pl.col("short_rank").count()).alias("weight")
])
```

## Implementation with Alpha Master

```python
from alphamaster.rack import Rack
from alphamaster.polens import FactorAnalyzer

# Load data with Rack
rack = Rack()
rack.load_prices("2023-01-01", "2023-12-31")
rack.set_factor(factor_df)

# Analyze selection
analyzer = FactorAnalyzer(rack.get_data(), group_col="industry")
analyzer.preprocess(periods=[1, 5, 10], quantiles=5)
analyzer.analyze()

# Get IC stats
stats = analyzer.summary_stats()
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Ignoring liquidity | Filter by volume/amount |
| Too concentrated | Set max position limits |
| Look-ahead bias | Use only available data |
| Not rebalancing | Regular rebalance schedule |

## Trace Down ↓

| Domain Step | Implementation |
|-------------|----------------|
| Factor ranking | m03-grouping-aggregation |
| Factor combination | m14-factor-combination |
| Weight calculation | m13-risk-factors |

## Related Skills

| When | See |
|------|-----|
| Factor ranking | m03-grouping-aggregation |
| Risk weighting | m13-risk-factors |
| Factor analysis | domain-factor-research |
| Backtesting | domain-backtest |