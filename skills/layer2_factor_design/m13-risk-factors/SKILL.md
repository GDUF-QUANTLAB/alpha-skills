---
name: m13-risk-factors
description: "风险因子设计. 波动率、Beta、最大回撤、下行风险. Triggers: volatility, beta, drawdown, risk, 波动率, beta, 回撤, risk"
user-invocable: false
---

# Risk Factors

> **Layer 2: Factor Design**

Designing risk-based factors for stock selection and portfolio construction.

## Core Question

**What risk metrics should I use for stock selection and weighting?**

## Core Risk Metrics

### Volatility (波动率)

| Type | Expression | 说明 |
|------|------------|------|
| 历史波动率 | `pct_change(1).rolling_std(n)` | 收益率标准差 |
| 年化波动率 | `vol * sqrt(250)` | 年度化波动 |
| 相对波动率 | `stock_vol / market_vol` | 个股/市场 |

### Beta (系统性风险)

```python
# Stock beta = Cov(stock, market) / Var(market)
# Approximation:
df.with_columns([
    stock_ret=pl.col("close").pct_change(1),
    market_ret=pl.col("index_close").pct_change(1),
    beta=(stock_ret.cov(market_ret) / market_ret.var()).over("code"),
])
```

### Drawdown (回撤)

```python
# Rolling maximum
rolling_max = pl.col("close").rolling_max(60)

# Drawdown
df.with_columns([
    rolling_max=pl.col("close").rolling_max(60),
    drawdown=(pl.col("close") / rolling_max - 1),
])

# Maximum drawdown (over window)
# Note: Polars doesn't have built-in max drawdown, use custom
def max_drawdown(series: pl.Series) -> float:
    peak = series.cummax()
    dd = (series / peak - 1)
    return dd.min()
```

### Downside Risk

```python
# Downside deviation (only negative returns)
df.with_columns([
    ret=pl.col("close").pct_change(1),
    neg_ret=(pl.col("ret").clip(None, 0) ** 2).rolling_mean(20),
    downside_vol=pl.col("neg_ret").sqrt() * (250 ** 0.5),
])

# Sortino ratio
df.with_columns([
    ret_annual=pl.col("ret").mean() * 250,
    downside=pl.col("ret").clip(None, 0).sqrt() * (250 ** 0.5),
    sortino=pl.col("ret_annual") / pl.col("downside"),
])
```

## Implementation Patterns

### Rolling Volatility

```python
# 20-day volatility
df.with_columns([
    pl.col("close").pct_change(1).rolling_std(20).alias("vol_20d"),
])

# Annualized
df.with_columns([
    (pl.col("close").pct_change(1).rolling_std(20) * (250 ** 0.5)).alias("vol_annual"),
])
```

### Volatility Ranking

```python
# Cross-sectional volatility rank
df.with_columns([
    pl.col("vol_20d").rank().over("date"),
])
```

### Risk-Adjusted Factor

```python
# Divide factor by volatility
df.with_columns([
    ret_20d=pl.col("close").pct_change(20),
    vol_20d=pl.col("close").pct_change(1).rolling_std(20),
    (ret_20d / vol_20d).alias("risk_adj_return"),
])
```

## Portfolio Risk Factors

### Idiosyncratic Volatility

```python
# Total vol - systematic vol
df.with_columns([
    total_vol=pl.col("ret").rolling_std(20),
    market_vol=pl.col("market_ret").rolling_std(20),
    beta=pl.col("ret").cov(pl.col("market_ret")) / pl.col("market_ret").var(),
    (pl.col("total_vol") - beta * pl.col("market_vol")).alias("idio_vol"),
])
```

### Correlation

```python
# Stock-market correlation
df.with_columns([
    pl.col("ret").rolling_corr(pl.col("market_ret"), 60).alias("corr_60d"),
])
```

## Volatility-Based Weighting

```python
# Inverse volatility weighting
df.with_columns([
    vol=pl.col("close").pct_change(1).rolling_std(20),
    inv_vol=(1 / pl.col("vol")).fill_null(0),
]).with_columns([
    (pl.col("inv_vol") / pl.col("inv_vol").sum().over("date")).alias("inv_vol_weight"),
])
```

## Factor Construction

### Low Volatility Factor (反向)

```python
# Low volatility = high factor value (for long-only)
df.with_columns([
    (0 - pl.col("vol_20d").rank().over("date")).alias("low_vol_factor"),
])
```

### Volatility Timing

```python
# Volatility regime detection
df.with_columns([
    vol=pl.col("close").pct_change(1).rolling_std(20),
    vol_ma=pl.col("vol").rolling_mean(60),
    (vol / vol_ma - 1).alias("vol_regime"),  # Vol > avg = high regime
])
```

## Common Patterns

### Risk Score Composite

```python
# Combine volatility, beta, drawdown into risk score
df.with_columns([
    vol_rank=pl.col("vol_20d").rank(descending=True).over("date"),
    beta_rank=pl.col("beta").rank(descending=True).over("date"),
    dd_rank=pl.col("max_dd_20d").rank(descending=True).over("date"),
]).with_columns([
    (pl.col("vol_rank") + pl.col("beta_rank") + pl.col("dd_rank")).alias("risk_score"),
])
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Using price instead of returns for vol | Calculate returns first |
| Not annualizing volatility | Multiply by sqrt(250) |
| Ignoring look-ahead in drawdown | Only use historical data |
| Using short window for volatility | Use 20-60 days for stability |

## Trace Down ↓

| Risk Factor | Implementation |
|---------------|----------------|
| Rolling std | m02-factor-expressions |
| Cross-sectional rank | m03-grouping-aggregation |
| Handle NaN | m04-null-handling |

## Related Skills

| When | See |
|------|-----|
| Return calculations | m09-return-factors |
| Rolling operations | m02-factor-expressions |
| Factor combination | m14-factor-combination |
| Portfolio construction | domain-stock-selection |