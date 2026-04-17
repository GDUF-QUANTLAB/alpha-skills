---
name: m11-quality-factors
description: "质量因子设计. PE, PB, ROE, 财务质量, 估值因子. Triggers: pe, pb, roe, debt, financial, quality, 质量, 估值, 财务"
user-invocable: false
---

# Quality Factors

> **Layer 2: Factor Design**

Designing quality/fundamental factors for stock selection.

## Core Question

**What fundamental metrics predict outperformance?**

## Quality Metric Categories

### Valuation Metrics (估值)

| Factor | Expression | 说明 |
|--------|------------|------|
| 市盈率 (PE) | `price / earnings` | 价格/每股收益 |
| 市净率 (PB) | `price / book_value` | 价格/每股净资产 |
| 市销率 (PS) | `price / revenue` | 价格/销售收入 |
| PEG | `PE / growth_rate` | PE/G增长率 |

### Profitability Metrics (盈利)

| Factor | 说明 |
|--------|------|
| ROE | 净资产收益率 = 净利润 / 净资产 |
| ROA | 资产收益率 = 净利润 / 总资产 |
| 毛利率 | 毛利润 / 营业收入 |
| 净利率 | 净利润 / 营业收入 |

### Leverage Metrics (杠杆)

| Factor | 说明 |
|--------|------|
| 资产负债率 | 总负债 / 总资产 |
| 流动比率 | 流动资产 / 流动负债 |
| 长期负债/总资产 | 长期负债占比 |

### Efficiency Metrics (效率)

| Factor | 说明 |
|--------|------|
| 存货周转率 | 营业收入 / 平均存货 |
| 应收账款周转率 | 营业收入 / 平均应收账款 |
| 总资产周转率 | 营业收入 / 平均总资产 |

## Implementation Patterns

### Valuation Factors

```python
# Assuming financial data columns: pe, pb, ps
df.with_columns([
    pl.col("pe").clip(0, 100),  # Clip extreme values
    pl.col("pb").clip(0, 20),
])

# Inverse metrics (lower is better)
# PE inverse: earnings yield = 1/PE
df.with_columns([
    (1 / pl.col("pe").fill_null(100)).clip(0, 0.5).alias("earnings_yield"),
])
```

### Profitability Factors

```python
# ROE-based factor
df.with_columns([
    pl.col("roe").clip(-1, 1),  # Clip extreme values
])

# Quality score combining multiple metrics
df.with_columns([
    roe_norm=(pl.col("roe") - pl.col("roe").mean().over("date")) / pl.col("roe").std().over("date"),
    roa_norm=(pl.col("roa") - pl.col("roa").mean().over("date")) / pl.col("roa").std().over("date"),
]).with_columns([
    (pl.col("roe_norm") + pl.col("roa_norm")).alias("quality_score"),
])
```

## Cross-sectional Standardization

```python
# Z-score within date
df.with_columns([
    ((pl.col("pe") - pl.col("pe").mean().over("date")) /
     pl.col("pe").std().over("date")).alias("pe_zscore"),
])
```

## Design Considerations

### Inverse Metrics (Value)

```
Positive signal when value is LOW:
- Low PE → cheap stock
- Low PB → cheap stock
- Low PS → cheap stock

Usually expressed as inverse: 1/PE, 1/PB
```

### Growth Metrics

```
Positive signal when growth is HIGH:
- High earnings growth
- High revenue growth
- High momentum in fundamentals

Often combined with quality: Quality + Growth
```

## Common Patterns

### Value Factor (Inverse PE/PB)

```python
# Value factor: low valuation
df.with_columns([
    (1 / pl.col("pe").clip(1, 100)).fill_null(0).alias("value_factor"),
])
```

### Quality Filter

```python
# Filter stocks by quality
df.filter(
    (pl.col("roe") > 0.05) &  # ROE > 5%
    (pl.col("debt_ratio") < 0.7)  # Debt < 70%
)
```

### Combined Quality-Value

```python
# Quality + Value composite
df.with_columns([
    value_score=(1 / pl.col("pe")).rank().over("date"),
    quality_score=pl.col("roe").rank().over("date"),
]).with_columns([
    (pl.col("value_score") + pl.col("quality_score")).alias("qv_score"),
])
```

## Data Sources

```python
# From datacenter
import datacenter as dc

# Get financial data
financial = dc.jy.financial(date="2023-12-31")
# Contains: pe, pb, roe, debt_ratio, etc.

# Get valuation data
valuation = dc.jy.valuation(date="2023-12-31")
```

## Common Mistakes

| Mistake | Correct Approach |
|---------|------------------|
| Using raw PE without clipping | Clip extreme values (0, 100) |
| Ignoring negative values | Handle loss-making stocks (PE < 0) |
| Not standardizing across market | Use cross-sectional z-score |
| Using outdated financial data | Ensure data is recent enough |

## Trace Down ↓

| Quality Factor | Implementation |
|---------------|----------------|
| Cross-sectional rank | m03-grouping-aggregation |
| Handle missing values | m04-null-handling |
| Factor combination | m14-factor-combination |

## Related Skills

| When | See |
|------|-----|
| Factor combination | m14-factor-combination |
| Cross-sectional rank | m03-grouping-aggregation |
| Null handling | m04-null-handling |
| Stock selection | domain-stock-selection |