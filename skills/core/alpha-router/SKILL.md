---
name: alpha-router
description: "Alpha Lab主路由器. 处理所有alpha-lab相关问题. Triggers: alpha, factor, polars, rack, polens, backtest, datacenter, 因子, 选股, 回测, IC, IR, m01, m02, m09, domain"
user-invocable: true
---

# Alpha Lab Router

> **Layer 0: Entry Point**

Master router for ALL Alpha Lab and quantitative factor development questions. This skill identifies the entry layer and routes to the appropriate specialized skill.

## Core Question

**What is this question really asking about?**

Before providing an answer, identify:
1. Is this a Polars syntax issue (Layer 1)?
2. Is this a factor design choice (Layer 2)?
3. Is this a domain/business constraint (Layer 3)?
4. Is this a tool usage question (Utility)?

## Routing Matrix

| User Query Pattern | Entry Layer | Primary Skill | Also Consider |
|---------------------|-------------|---------------|---------------|
| "Polars报错", "ColumnNotFound", "ComputeError" | Layer 1 | m01-polars-basics | m04-null-handling |
| "NaN太多", "空值", "fillna" | Layer 1 | m04-null-handling | m01-polars-basics |
| "pct_change", "rolling", "rank" | Layer 1 | m02-factor-expressions | m03-grouping |
| "group by", "agg", "over" | Layer 1 | m03-grouping-aggregation | - |
| "收益率", "return", "累计收益" | Layer 2 | m09-return-factors | m12-momentum |
| "成交量", "volume", "换手率" | Layer 2 | m10-volume-factors | - |
| "pe", "pb", "roe", "质量" | Layer 2 | m11-quality-factors | - |
| "动量", "momentum", "趋势" | Layer 2 | m12-momentum-factors | m09-return |
| "波动率", "beta", "风险" | Layer 2 | m13-risk-factors | m09-return |
| "因子组合", "中性化", "正交" | Layer 2 | m14-factor-combination | domain-stock |
| "选股", "权重", "行业暴露" | Layer 3 | domain-stock-selection | m14-factor |
| "IC", "IR", "分层", "quantile" | Layer 3 | domain-factor-research | polens-usage |
| "回测", "backtest", "绩效" | Layer 3 | domain-backtest | ptrader-usage |
| "load_prices", "set_factor" | Utility | rack-usage | m01-polars |
| "FactorAnalyzer", "IC分析" | Utility | polens-usage | domain-factor |
| "datacenter", "get_tradingdays" | Utility | alpha-data-guide | - |
| "代码规范", "naming", "style" | Core | alpha-coding-standards | - |

## Error → Skill Mapping

| Error Type | Root Cause | Primary Skill |
|------------|------------|---------------|
| `ComputeError: division by zero` | Division by zero in expression | m04-null-handling |
| `ColumnNotFoundError: 'xxx'` | Wrong column name or case | m01-polars-basics |
| `Duplicated column name` | Multiple columns with same name | m01-polars-basics |
| `Null value in rank` | Nulls not handled before ranking | m04-null-handling |
| `DateFormatError` | Incorrect date string format | alpha-data-guide |
| `No rows after filter` | Filter removed all rows | m04-null-handling |

## Question Type Detection

### Layer 1: Data Mechanics Questions
```
Keywords: polars, dataframe, column, select, with_columns, null, nan,
         group_by, agg, rolling, expression, error
Pattern: "How to do X in Polars?", "Why is X not working?", "X报错"
```

### Layer 2: Factor Design Questions
```
Keywords: factor, return, volume, momentum, quality, risk, combine,
         neutral*, orthogonal*, IC, IR, weight
Pattern: "How to calculate X factor?", "What is the best Y factor?",
         "How to combine factors?"
```

### Layer 3: Domain Questions
```
Keywords: 选股, stock selection, portfolio, backtest, trading,
         industry, sector, hedge, long/short
Pattern: "How to build a stock picker?", "Why is backtest not working?",
         "How to do industry neutralization?"
```

### Utility Questions
```
Keywords: rack, polens, ptrader, datacenter, load, save, config
Pattern: "How to use Rack?", "How to run FactorAnalyzer?"
```

## Meta-Cognition Traces

### Trace UP ↑ (Problem → Design)

When Layer 1 solutions don't work, trace to Layer 2:

```
"m01: pct_change gives wrong results"
    ↑ Ask: What factor design are you trying to implement?
    ↑ Check: m09-return-factors (is this return factor?)
    ↑ Check: m12-momentum-factors (is this momentum factor?)

"m04: too many NaNs after filter"
    ↑ Ask: What business constraint requires this filter?
    ↑ Check: domain-stock-selection (are you filtering stocks?)
```

### Trace DOWN ↓ (Design → Implementation)

When discussing factor design, trace to implementation:

```
"m09: Use 20-day return as momentum factor"
    ↓ Implementation: m01-polars-basics for pct_change(20)
    ↓ Data: alpha-data-guide for loading price data
    ↓ Validation: m04-null-handling for stop trading stocks

"domain-stock-selection: Industry neutralization"
    ↓ Factor design: m14-factor-combination for neutralization method
    ↓ Implementation: m03-grouping-aggregation for group operations
```

## Multi-Skill Loading

For complex questions, load multiple skills:

```typescript
// "How to build a momentum factor with industry neutralization?"
load_skills: ["m12-momentum-factors", "m14-factor-combination", "m03-grouping-aggregation"]
```

## Skill Index

| Skill | Layer | Core Question |
|-------|-------|--------------|
| alpha-router | 0 | "What is this about?" |
| m01-polars-basics | 1 | "How do I manipulate data?" |
| m02-factor-expressions | 1 | "How do I write factor expressions?" |
| m03-grouping-aggregation | 1 | "How do I group and aggregate?" |
| m04-null-handling | 1 | "How do I handle missing data?" |
| m09-return-factors | 2 | "Which return factor to use?" |
| m10-volume-factors | 2 | "Which volume factor to use?" |
| m11-quality-factors | 2 | "Which quality factor to use?" |
| m12-momentum-factors | 2 | "Which momentum factor to use?" |
| m13-risk-factors | 2 | "Which risk factor to use?" |
| m14-factor-combination | 2 | "How to combine factors?" |
| domain-stock-selection | 3 | "What are the stock selection rules?" |
| domain-factor-research | 3 | "How to evaluate factor quality?" |
| domain-backtest | 3 | "How to backtest properly?" |
| rack-usage | U | "How to use Rack?" |
| polens-usage | U | "How to analyze factors?" |
| ptrader-usage | U | "How to run backtest?" |
| alpha-data-guide | U | "How to get data?" |

## Default Recommendations

If unsure what skill to use, start with:

1. **Unknown Polars error** → m01-polars-basics + m04-null-handling
2. **Unknown factor question** → m09-return-factors (most common)
3. **Unknown domain question** → alpha-data-guide (always useful)
4. **Tool usage question** → rack-usage (most common utility)