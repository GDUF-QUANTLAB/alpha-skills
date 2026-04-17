# Alpha Skills Commands

Command-line utilities for Alpha Skills.

## Available Commands

### alpha-info

Display information about Alpha Skills and Alpha Lab.

```bash
alpha-info
```

### factor-template

Generate a new factor file from template.

```bash
alpha-factor-template --name momentum_20d --type return
```

### backtest-template

Generate a new backtest configuration file.

```bash
alpha-backtest-template --name my_backtest
```

### polens-report

Generate a factor analysis report using Polens.

```bash
alpha-polens-report --factor ret_20d --start 2023-01-01
```

### rack-status

Check Rack data status and available datasets.

```bash
alpha-rack-status
```