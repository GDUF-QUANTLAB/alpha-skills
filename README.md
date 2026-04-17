# Alpha Skills

AI coding skills for quantitative factor research in Alpha Lab.

## Overview

Alpha Skills is a meta-cognition based skill system designed for Alpha Lab factor research, providing structured knowledge indexing and best practice guidance. Inspired by [rust-skills](https://github.com/actionbook/rust-skills).

## Meta-Cognition Framework

```
Layer 3: Domain Constraints (WHY - Business Constraints)
├── Stock Selection: Selection logic, weight allocation
├── Factor Research: IC, IR,分层收益
└── Backtest: Backtest logic, sparse rebalancing

Layer 2: Factor Design (WHAT - Factor Design)
├── Return Factors: Return calculation methods
├── Volume Factors: Volume factor design
└── Combination: Factor combination methods

Layer 1: Data Mechanics (HOW - Polars Implementation)
├── Polars Basics: DataFrame operations
├── Factor Expressions: pct_change, rolling, rank
├── Grouping Aggregation: group_by, over
└── Null Handling: is_null, fill, drop
```

## Directory Structure

```
alpha-skills/
├── .opencode/instructions/     # OpenCode entry point
│   └── alpha-skills.md          # Main entry file
├── skills/                     # Skill collection
│   ├── core/                   # Core skills
│   ├── layer1_data_mechanics/  # Layer 1: Data processing
│   ├── layer2_factor_design/   # Layer 2: Factor design
│   ├── layer3_domain/          # Layer 3: Domain constraints
│   └── utility/                # Utility skills
├── agents/                     # Background research agents
├── references/                 # Reference documentation
├── templates/                  # Code templates
└── metadata.json               # Project metadata
```

## Quick Start

### Installation

```bash
git clone https://github.com/quant-lab/alpha-skills.git ~/alpha-skills
```

Edit `~/.config/opencode/opencode.json`:

```json
{
  "instructions": [
    "~/alpha-skills/.opencode/instructions/alpha-skills.md"
  ]
}
```

### Usage

When you encounter problems in Alpha Lab:

1. **Factor calculation** → Use `m02-factor-expressions`
2. **Null handling** → Use `m04-null-handling`
3. **Factor combination** → Use `m14-factor-combination`
4. **IC analysis** → Use `domain-factor-research` or `polens-usage`

## Skill List

### Core Skills

| Skill | Description | Triggers |
|-------|-------------|----------|
| `alpha-router` | Main router | alpha, factor, rack |
| `alpha-data-guide` | Data query guide | datacenter, get_tradingdays |
| `alpha-coding-standards` | Coding standards | style, naming |

### Layer 1: Data Mechanics

| Skill | Description |
|-------|-------------|
| `m01-polars-basics` | Polars basics |
| `m02-factor-expressions` | Factor expression writing |
| `m03-grouping-aggregation` | Grouping and aggregation |
| `m04-null-handling` | Null handling |

### Layer 2: Factor Design

| Skill | Description |
|-------|-------------|
| `m09-return-factors` | Return factors |
| `m10-volume-factors` | Volume factors |
| `m11-quality-factors` | Quality factors |
| `m12-momentum-factors` | Momentum factors |
| `m13-risk-factors` | Risk factors |
| `m14-factor-combination` | Factor combination |

### Layer 3: Domain Constraints

| Skill | Description |
|-------|-------------|
| `domain-stock-selection` | Stock selection domain |
| `domain-factor-research` | Factor research |
| `domain-backtest` | Backtest domain |

### Utility Skills

| Skill | Description |
|-------|-------------|
| `rack-usage` | Rack usage |
| `polens-usage` | Polens usage |
| `ptrader-usage` | Ptrader usage |

## Related Projects

- [Alpha Lab](https://github.com/quant-lab/alpha-lab) - Quantitative factor research framework
- [rust-skills](https://github.com/actionbook/rust-skills) - Rust development assistant (design reference)

## License

MIT License