---
name: m14-factor-combination
description: "因子组合方法. 中性化、正交化、合成、权重分配. Triggers: combine, neutralize, orthogonalize, IC, IR, weight, 组合, 中性化, 正交"
user-invocable: false
---

# Factor Combination

> **Layer 2: Factor Design**

How to combine multiple factors into a composite factor.

## Core Question

**How do I combine factors to reduce redundancy and improve predictive power?**

## Combination Methods

### 1. Equal Weighting

```python
# Simple average of ranks
df.with_columns([
    rank1=pl.col("factor1").rank().over("date"),
    rank2=pl.col("factor2").rank().over("date"),
    (pl.col("rank1") + pl.col("rank2") / 2).alias("composite"),
])
```

### 2. Weighted Average (IC-based)

```python
# Weight by IC (information coefficient)
# IC_1 = 0.05, IC_2 = 0.03, IC_3 = 0.04
# Weight = IC / sum(IC)
ic_weights = [0.05, 0.03, 0.04]
weights = [w / sum(ic_weights) for w in ic_weights]  # [0.417, 0.25, 0.333]

df.with_columns([
    (pl.col("factor1") * 0.417 +
     pl.col("factor2") * 0.25 +
     pl.col("factor3") * 0.333).alias("weighted_composite"),
])
```

### 3. Rank Average

```python
# Average of cross-sectional ranks
df.with_columns([
    (pl.col("factor1").rank().over("date") +
     pl.col("factor2").rank().over("date") +
     pl.col("factor3").rank().over("date")) / 3.alias("rank_avg"),
])
```

## Neutralization (中性化)

### Industry Neutralization

```python
# Subtract industry mean
df.with_columns([
    industry_mean=pl.col("factor").mean().over(["date", "industry"]),
    (pl.col("factor") - pl.col("industry_mean")).alias("factor_neutral"),
])
```

### Market Neutralization

```python
# Subtract market mean
df.with_columns([
    market_mean=pl.col("factor").mean().over("date"),
    (pl.col("factor") - pl.col("market_mean")).alias("market_neutral_factor"),
])
```

### Beta Neutralization

```python
# Regress factor on beta, use residuals
# Simplified: factor - beta * avg_factor
df.with_columns([
    avg_factor=pl.col("factor").mean().over("date"),
    avg_beta=pl.col("beta").mean().over("date"),
    (pl.col("factor") - pl.col("beta") / pl.col("avg_beta") * pl.col("avg_factor")).alias("beta_neutral"),
])
```

## Orthogonalization (正交化)

### Gram-Schmidt Process (Simplified)

```python
# Remove correlation with first factor
# f2_ortho = f2 - corr(f1, f2) * f1
df.with_columns([
    f1_mean=pl.col("f1").mean().over("date"),
    f2_mean=pl.col("f2").mean().over("date"),
    cov=(pl.col("f1") - f1_mean).cov(pl.col("f2") - f2_mean),
    var_f1=(pl.col("f1") - f1_mean).var(),
    (pl.col("f2") - f2_mean - (cov / var_f1) * (pl.col("f1") - f1_mean)).alias("f2_ortho"),
])
```

### Sequential Orthogonalization

```python
# Orthogonalize factor2 to factor1
df = orthogonalize_to_factor(df, "factor2", "factor1")

# Then orthogonalize factor3 to both
df = orthogonalize_to_factor(df, "factor3", "factor1")
df = orthogonalize_to_factor(df, "factor3", "factor2")
```

## Z-Score Standardization

```python
# Cross-sectional z-score
df.with_columns([
    (pl.col("factor") - pl.col("factor").mean().over("date")) /
    pl.col("factor").std().over("date")
])
```

### Clip Extreme Values

```python
# Clip z-score to [-3, 3]
df.with_columns([
    pl.col("factor_zscore").clip(-3, 3),
])
```

## IC/IR Analysis for Combination

### Factor Correlation Matrix

```python
# Cross-sectional correlation of factors
factor_corr = factor_df.select(["factor1", "factor2", "factor3"]).to_pandas().corr()
```

### IC Decay Analysis

```python
# Test IC over different horizons
for horizon in [1, 5, 10, 20]:
    ic = calculate_ic(factor_df, "factor", horizon)
    print(f"IC@{horizon}: {ic:.4f}")
```

## Step-by-step Combination Process

```python
def combine_factors(df, factor_list, method="rank_avg"):
    """Combine multiple factors."""
    # Step 1: Rank each factor cross-sectionally
    for f in factor_list:
        df = df.with_columns([
            pl.col(f).rank().over("date").alias(f"{f}_rank"),
        ])

    # Step 2: Combine
    if method == "rank_avg":
        rank_cols = [f"{f}_rank" for f in factor_list]
        df = df.with_columns([
            pl.concat_list(rank_cols).list.mean().alias("composite")
        ])

    # Step 3: Z-score
    df = df.with_columns([
        (pl.col("composite") - pl.col("composite").mean().over("date")) /
        pl.col("composite").std().over("date")
    ])

    return df
```

## Common Patterns

### Quality + Value + Momentum

```python
# QVM combination
df.with_columns([
    quality=pl.col("roe").rank().over("date"),
    value=pl.col("pe").rank(descending=True).over("date"),  # Low PE = high rank
    momentum=pl.col("ret_20d").rank().over("date"),
]).with_columns([
    (pl.col("quality") * 0.3 + pl.col("value") * 0.3 + pl.col("momentum") * 0.4).alias("qvm"),
])
```

### Risk-adjusted Combination

```python
# Weight by IC/IR
ir_scores = {"quality": 1.2, "value": 0.8, "momentum": 1.5}
total_ir = sum(ir_scores.values())

df.with_columns([
    (pl.col("quality") * 1.2 / total_ir +
     pl.col("value") * 0.8 / total_ir +
     pl.col("momentum") * 1.5 / total_ir).alias("ir_weighted"),
])
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Not checking factor correlation | Remove highly correlated factors |
| Ignoring sector differences | Do sector-neutral weighting |
| Adding too many factors | Diminishing returns after 5-7 factors |
| Not z-scoring before combining | Different scales distort weights |

## Trace Down ↓

| Combination Step | Implementation |
|-----------------|----------------|
| Cross-sectional rank | m03-grouping-aggregation |
| Z-score | m03-grouping-aggregation |
| Neutralization | m03-grouping-aggregation |

## Related Skills

| When | See |
|------|-----|
| Cross-sectional operations | m03-grouping-aggregation |
| Factor IC analysis | domain-factor-research |
| Stock selection | domain-stock-selection |