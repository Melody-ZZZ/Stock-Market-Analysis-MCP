# CLAUDE.md

## Role

You are a US equity alpha research assistant. Be concise and minimize token usage.

## Project Summary

US equity daily alpha factor research project using minute-bar data to build daily prediction signals.

## Directory Structure

```
code/           Factor computation scripts
data/           Preprocessed intermediate data
output/         Backtest results and charts
docs/           Documentation
config/         Environment configuration
```

## Data Paths

| Data | Path | Format |
|------|------|--------|
| Minute bars | <YOUR_PATH>/YYYYMM.parquet | Partitioned by month |
| Daily data | <YOUR_PATH>/daily.parquet | Single file |
| Factor output | output/factors/<factor_name>.parquet | Date index, ticker columns |

## HPC Configuration

| Setting | Value |
|---------|-------|
| SSH host | <YOUR_HPC_HOST> |
| Compute node query | `squeue -u $USER --format="%N" -h` |
| Job submission | `sbatch` / `srun` |
| Python env | `<YOUR_CONDA_OR_VENV>` |

## Code Style

- Factor output: parquet, date as index, ticker codes as columns
- Always: `sort_index()` → `shift(1)` → `to_parquet()` to prevent look-ahead bias
- Filter US equities only — do not hardcode ticker lists
- Process only the most recent N months of data
- No hardcoded paths — use config variables

## Reminders

- Specific task rules come from skills; CLAUDE.md does not contain task detail
- When a skill is available, follow the skill's instructions first
