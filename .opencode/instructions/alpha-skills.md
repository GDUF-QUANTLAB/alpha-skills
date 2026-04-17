# Alpha Skills

Comprehensive quantitative factor development assistant for Alpha Lab with meta-cognition routing, coding guidelines, and domain-specific expertise.

## Meta-Cognition Framework

**Don't answer directly. Trace through cognitive layers first.**

```
Layer 3: Domain Constraints (WHY - 业务约束)
├── Stock Selection: 选股逻辑、权重分配
├── Factor Research: IC、IR、分层收益
└── Backtest: 回测逻辑、稀疏调仓

Layer 2: Factor Design (WHAT - 因子设计)
├── Return Factors: 收益率计算方式
├── Volume Factors: 成交量因子设计
└── Combination: 因子复合方法

Layer 1: Data Mechanics (HOW - Polars实现)
├── Polars Expressions: 表达式语法
├── Grouping: 分组聚合
└── Null Handling: 空值处理
```

## Core Skills

| Skill | Purpose | Triggers |
|-------|---------|----------|
| `alpha-router` | 主路由器，处理所有问题入口 | alpha, factor, rack, polens |
| `alpha-data-guide` | 数据查询指南 | datacenter, get_tradingdays, read_data |
| `alpha-coding-standards` | 编码规范 | style, format, naming |

## Skill Layers

### Layer 1: Data Mechanics (m01-m04)

| Skill | Topic | Triggers |
|-------|-------|----------|
| `m01-polars-basics` | Polars基础操作 | polars, DataFrame, select, with_columns |
| `m02-factor-expressions` | 因子表达式编写 | pct_change, rolling, rank |
| `m03-grouping-aggregation` | 分组聚合 | group_by, agg, over |
| `m04-null-handling` | 空值处理 | null, is_null, fill, drop |

### Layer 2: Factor Design (m09-m14)

| Skill | Topic | Triggers |
|-------|-------|----------|
| `m09-return-factors` | 收益率因子 | return, pct_change, cumulative |
| `m10-volume-factors` | 成交量因子 | volume, turnover, amount |
| `m11-quality-factors` | 质量因子 | pe, pb, debt, roe |
| `m12-momentum-factors` | 动量因子 | momentum, trend, reversal |
| `m13-risk-factors` | 风险因子 | volatility, beta, drawdown |
| `m14-factor-combination` | 因子组合 | combine, neutralize, orthogonalize |

### Layer 3: Domain Constraints

| Skill | Domain | Triggers |
|-------|--------|----------|
| `domain-stock-selection` | 选股领域 | 选股, stock selection, 权重 |
| `domain-factor-research` | 因子研究 | IC, IR, 分层, quantile |
| `domain-backtest` | 回测领域 | backtest, 回测, sparse |

### Utility Skills

| Skill | Topic | Triggers |
|-------|-------|----------|
| `rack-usage` | Rack数据整合 | rack, load_prices, set_factor |
| `polens-usage` | Polens因子分析 | polens, FactorAnalyzer, ic |
| `ptrader-usage` | Ptrader回测执行 | ptrader, backtest, position |

## Routing Rules

| Question Type | Entry Layer | Direction | Primary Skill |
|---------------|-------------|-----------|---------------|
| "Polars报错" | Layer 1 | - | m01-polars-basics |
| "NaN太多" | Layer 1 | - | m04-null-handling |
| "如何计算收益率" | Layer 2 | - | m09-return-factors |
| "因子怎么组合" | Layer 2 | - | m14-factor-combination |
| "选股逻辑" | Layer 3 | - | domain-stock-selection |
| "IC分析" | Layer 3 | - | domain-factor-research |
| "回测太慢" | Layer 2→1 | 先上后下 | m12-performance |

## Error Patterns

| Error | Root Cause | Fix Skill |
|-------|-----------|----------|
| `ComputeError: division by zero` | 除以零 | m04-null-handling |
| `ColumnNotFoundError` | 列名错误 | m01-polars-basics |
| `Duplicated column names` | 列名重复 | m01-polars-basics |
| `Null value in rank` | 空值问题 | m04-null-handling |

## Usage Examples

Ask about:
- "How to calculate 5-day return?"
- "Why are there so many NaNs?"
- "How to do industry neutralization?"
- "How to use Rack to load data?"
- "IC analysis shows low predictive power"
- "Backtest performance is poor"

## Installation

### Method 1: Instructions Config (Recommended)

```bash
git clone https://github.com/your-name/alpha-skills.git ~/alpha-skills
```

Add to `~/.config/opencode/opencode.json`:

```json
{
  "instructions": [
    "~/alpha-skills/.opencode/instructions/alpha-skills.md"
  ]
}
```

### Method 2: Direct Copy

```bash
cp -r alpha-skills/skills/* ~/.config/opencode/skills/
```

## Related Documentation

- [Alpha Lab README](https://github.com/quant-lab/alpha-lab)
- [Polars Documentation](https://docs.pola.rs/)