---
name: m12-momentum-factors
description: "动量因子设计. 趋势跟踪、均值回归、动量反转. Triggers: momentum, trend, reversal, 动量, 趋势, 反转, momentum"
user-invocable: false
---

# Momentum Factors

> **Layer 2: Factor Design**

Designing momentum and reversal factors for stock selection.

## Core Question

**Should I follow the trend or fade it?**

## Momentum vs Reversal

| Type | Timeframe | Expected | 说明 |
|------|-----------|----------|------|
| 短期反转 | 1-5天 | 负相关 | 价格回归 |
| 中期动量 | 20-60天 | 正相关 | 趋势延续 |
| 长期反转 | 120-250天 | 负相关 | 周期回归 |

## Design Patterns

### Price Momentum

```python
# Classic momentum: cumulative return over window
def calculate_momentum(df: pl.DataFrame, window: int = 20) -> pl.DataFrame:
    return df.with_columns([
        pl.col("close").pct_change(window).alias(f"momentum_{window}d"),
    ])
```

### Relative Strength

```python
# Stock return relative to index/market
df.with_columns([
    stock_ret=pl.col("close").pct_change(20),
    market_ret=pl.col("index_close").pct_change(20),
    (pl.col("stock_ret") - pl.col("market_ret")).alias("relative_strength"),
])
```

### Moving Average Crossover

```python
# Price vs moving average
df.with_columns([
    ma20=pl.col("close").rolling_mean(20),
    ma60=pl.col("close").rolling_mean(60),
    (pl.col("close") / pl.col("ma20") - 1).alias("price_ma20_ratio"),
    (pl.col("ma20") / pl.col("ma60") - 1).alias("ma_cross"),
])
```

### Price Channel

```python
# Position within range
df.with_columns([
    high_20=pl.col("high").rolling_max(20),
    low_20=pl.col("low").rolling_min(20),
    (pl.col("close") - low_20) / (high_20 - low_20).alias("price_channel_position"),
])
```

## Acceleration Factors

```python
# Momentum change (momentum of momentum)
df.with_columns([
    ret_5d=pl.col("close").pct_change(5),
    ret_20d=pl.col("close").pct_change(20),
    ret_5d_ago=pl.col("close").pct_change(5).shift(20),
    (pl.col("ret_5d") - pl.col("ret_5d_ago")).alias("momentum_acceleration"),
])
```

## Reversal Factors

### Short-term Reversal

```python
# Recent returns (1-5 days)
df.with_columns([
    (0 - pl.col("close").pct_change(5)).alias("reversal_5d"),
])
```

### Mean Reversion

```python
# Distance from moving average
df.with_columns([
    ma=pl.col("close").rolling_mean(60),
    (pl.col("close") / ma - 1).alias("ma_distance"),
])
# Negative distance = below average (potential rebound)
```

## Time-Series Momentum

```python
# Rolling cumulative return (trend indicator)
df.with_columns([
    cum_ret=(1 + pl.col("close").pct_change(1)).rolling_prod(20) - 1,
])

# Momentum with volatility adjustment
df.with_columns([
    ret=pl.col("close").pct_change(20),
    vol=pl.col("close").pct_change(1).rolling_std(20),
    (ret / vol).alias("ret_per_vol"),  # Sharpe-like ratio
])
```

## Cross-sectional Momentum

```python
# Rank within date
df.with_columns([
    pl.col("momentum_20d").rank().over("date").alias("mom_rank"),
])
```

## Dual Momentum

```python
# Combine absolute + relative momentum
df.with_columns([
    abs_mom=pl.col("close").pct_change(60).rank().over("date"),
    rel_mom=(pl.col("close").pct_change(60) - pl.col("index").pct_change(60)).rank().over("date"),
]).with_columns([
    (pl.col("abs_mom") * 0.6 + pl.col("rel_mom") * 0.4).alias("dual_momentum"),
])
```

## Design Considerations

| Horizon | Factor Type | Signal |
|---------|-------------|--------|
| 1-5天 | 短期反转 | 跌多了买，涨多了卖 |
| 20-60天 | 中期动量 | 趋势跟踪 |
| 120-250天 | 长期反转 | 周期均值回归 |

## Common Patterns

### Momentum with Volatility Scaling

```python
# Risk-adjusted momentum
df.with_columns([
    ret_20d=pl.col("close").pct_change(20),
    vol_20d=pl.col("close").pct_change(1).rolling_std(20),
    (ret_20d / vol_20d * (252**0.5)).alias("momentum_sharpe"),
])
```

### Moving Average Crossover System

```python
# Golden cross / death cross
df.with_columns([
    ma10=pl.col("close").rolling_mean(10),
    ma60=pl.col("close").rolling_mean(60),
    signal=(pl.col("ma10") > pl.col("ma60")).cast(pl.Int64),
])
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Not distinguishing momentum horizons | Match factor to trading horizon |
| Ignoring transaction costs | Ensure factor edge > costs |
| Using price without volume confirmation | Add volume filter |
| Mean reversion on wrong timeframe | Test multiple windows |

## Trace Down ↓

| Momentum Factor | Implementation |
|---------------|----------------|
| Return calculation | m09-return-factors |
| Rolling statistics | m02-factor-expressions |
| Cross-sectional rank | m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Return calculations | m09-return-factors |
| Rolling operations | m02-factor-expressions |
| Factor combination | m14-factor-combination |
| Stock selection | domain-stock-selection |