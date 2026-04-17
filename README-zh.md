# Alpha Lab Skill System

专为 Alpha Lab 量化因子研究设计的 AI Coding Skills。

## 概述

Alpha Skills 是一套基于元认知框架的 Skill 系统，参考 [rust-skills](https://github.com/actionbook/rust-skills) 的设计理念，为 Alpha Lab 因子研究提供结构化的知识索引和最佳实践指导。

## 元认知框架

```
Layer 3: 领域约束 (WHY - 业务约束)
├── 选股领域: 选股逻辑、权重分配
├── 因子研究: IC、IR、分层收益
└── 回测领域: 回测逻辑、稀疏调仓
    ↓
Layer 2: 因子设计 (WHAT - 因子设计)
├── 收益率因子: 收益率计算方式
├── 成交量因子: 成交量因子设计
└── 因子组合: 因子复合方法
    ↓
Layer 1: 数据处理 (HOW - Polars实现)
├── Polars 基础: DataFrame 操作
├── 因子表达式: pct_change, rolling, rank
├── 分组聚合: group_by, over
└── 空值处理: is_null, fill, drop
```

## 目录结构

```
alpha-skills/
├── .opencode/instructions/     # OpenCode 入口
│   └── alpha-skills.md          # 主入口文件
├── skills/                     # Skill 集合
│   ├── core/                   # 核心技能
│   ├── layer1_data_mechanics/  # Layer 1: 数据处理
│   ├── layer2_factor_design/   # Layer 2: 因子设计
│   ├── layer3_domain/          # Layer 3: 领域约束
│   └── utility/                # 工具技能
├── agents/                     # 后台研究 Agent
├── references/                 # 参考文档
├── templates/                  # 代码模板
└── metadata.json               # 元数据
```

## 快速开始

### 安装

```bash
git clone https://github.com/quant-lab/alpha-skills.git ~/alpha-skills
```

编辑 `~/.config/opencode/opencode.json`:

```json
{
  "instructions": [
    "~/alpha-skills/.opencode/instructions/alpha-skills.md"
  ]
}
```

### 使用

当你在 Alpha Lab 项目中遇到问题时：

1. **因子计算问题** → 使用 `m02-factor-expressions`
2. **空值处理问题** → 使用 `m04-null-handling`
3. **因子组合问题** → 使用 `m14-factor-combination`
4. **IC 分析问题** → 使用 `domain-factor-research` 或 `polens-usage`

## Skill 列表

### 核心技能 (Core)

| Skill | 说明 | 触发词 |
|-------|------|--------|
| `alpha-router` | 主路由器 | alpha, factor, rack |
| `alpha-data-guide` | 数据查询指南 | datacenter, get_tradingdays |
| `alpha-coding-standards` | 编码规范 | style, naming |

### Layer 1: 数据处理

| Skill | 说明 |
|-------|------|
| `m01-polars-basics` | Polars 基础操作 |
| `m02-factor-expressions` | 因子表达式编写 |
| `m03-grouping-aggregation` | 分组聚合 |
| `m04-null-handling` | 空值处理 |

### Layer 2: 因子设计

| Skill | 说明 |
|-------|------|
| `m09-return-factors` | 收益率因子 |
| `m10-volume-factors` | 成交量因子 |
| `m11-quality-factors` | 质量因子 |
| `m12-momentum-factors` | 动量因子 |
| `m13-risk-factors` | 风险因子 |
| `m14-factor-combination` | 因子组合 |

### Layer 3: 领域约束

| Skill | 说明 |
|-------|------|
| `domain-stock-selection` | 选股领域 |
| `domain-factor-research` | 因子研究 |
| `domain-backtest` | 回测领域 |

### 工具技能

| Skill | 说明 |
|-------|------|
| `rack-usage` | Rack 使用 |
| `polens-usage` | Polens 使用 |
| `ptrader-usage` | Ptrader 使用 |

## 相关项目

- [Alpha Lab](https://github.com/quant-lab/alpha-lab) - 量化因子研究框架
- [rust-skills](https://github.com/actionbook/rust-skills) - Rust 开发助手（本项目的设计参考）

## 许可证

MIT License