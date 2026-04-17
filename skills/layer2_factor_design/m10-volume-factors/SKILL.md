---
name: m10-volume-factors
description: "成交量因子设计. 换手率、量比、成交量变化率. Triggers: volume, turnover, amount, 成交量, 换手率, 量比, vol"
user-invocable: false
---

# Volume Factors

> **Layer 2: Factor Design**

Designing volume-based factors for stock selection.

## Core Question

**What volume patterns predict future returns?**

## Design Choices

### Basic Volume Metrics

| Factor | Expression | 说明 |
|--------|------------|------|
| 绝对成交量 | `volume` | 原始成交股数 |
| 成交额 | `amount` | 原始成交金额 |
| 换手率 | `volume / shares_outstanding` | 相对shares |
| 标准化换手率 | `volume / shares_outstanding / avg_volume` | 相对于历史 |

### Volume Ratio Patterns

```python
# Volume relative to historical average
vol_ratio = pl.col("volume") / pl.col("volume").rolling_mean(20)

# Example: High volume relative to last 20 days
df.with_columns([
    pl.col("volume").alias("vol"),
    pl.col("volume").rolling_mean(20).alias("vol_ma20"),
    (pl.col("volume") / pl.col("volume").rolling_mean(20)).alias("vol_ratio"),
])
```

## Implementation Patterns

### Turnover Rate (换手率)

```python
# Assuming shares_outstanding is available
df.with_columns([
    (pl.col("volume") / pl.col("shares_outstanding") * 100).alias("turnover_pct"),
])

# If no shares data, use price-based proxy
df.with_columns([
    (pl.col("amount") / pl.col("close") / 1e8).alias("vol_proxy"),  # 亿元
])
```

### Volume Momentum

```python
# Volume increasing trend
vol_momentum = pl.col("volume").pct_change(20)

# Volume vs price divergence
df.with_columns([
    vol_ret=pl.col("volume").pct_change(20),
    price_ret=pl.col("close").pct_change(20),
]).with_columns([
    (pl.col("vol_ret") - pl.col("price_ret")).alias("vol_price_divergence"),
])
```

### Volume Volatility

```python
# Volume standard deviation
vol_vol = pl.col("volume").rolling_std(20)

# Coefficient of variation (relative volatility)
df.with_columns([
    vol_std=pl.col("volume").rolling_std(20),
    vol_mean=pl.col("volume").rolling_mean(20),
    (vol_std / vol_mean).alias("vol_cv"),
])
```

## Volume-Based Signals

### High Volume Signals

| Pattern | Condition | Expected |
|---------|-----------|----------|
| Volume burst | vol_ratio > 3 | 可能反转 |
| Volume持续增加 | vol_momentum > 0.5 | 趋势确认 |
| Low volume | vol_ratio < 0.3 | 盘整 |

### Volume-Price Relationship

```python
# On-balance volume (simplified)
df.with_columns([
    (pl.col("close") > pl.col("open")).cast(pl.Int64).alias("direction"),
]).with_columns([
    (pl.col("direction") * pl.col("volume")).cum_sum().over("code").alias("obv"),
])
```

## Common Patterns

### Volume Ranking (Cross-sectional)

```python
# Rank stocks by volume on each date
df.with_columns([
    pl.col("vol_ratio").rank(descending=True).over("date"),
])
```

### Volume Threshold Filter

```python
# Filter by minimum volume
df.filter(pl.col("volume") > 1_000_000)  # 100万股
```

## Design Considerations

| Aspect | Choice |
|--------|--------|
| 短期交易 | 用日成交量绝对值 |
| 选股因子 | 用换手率或量比 |
| 趋势确认 | 用成交量变化率 |
| 波动率 | 用成交量标准差 |

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Using raw volume across stocks | Use relative metrics (turnover, ratio) |
| Ignoring price differences | Normalize by price or shares |
| Not handling stop-trading | Filter volume > 0 |

## Trace Down ↓

| Volume Factor | Implementation |
|---------------|----------------|
| Rolling calculations | m02-factor-expressions |
| Volume ratio | m04-null-handling (handle zeros) |
| Cross-sectional rank | m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Rolling calculations | m02-factor-expressions |
| Null handling | m04-null-handling |
| Momentum factors | m12-momentum-factors |
| Stock selection | domain-stock-selection |