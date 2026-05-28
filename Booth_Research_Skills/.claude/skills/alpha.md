# Skill: alpha

## Trigger
When the user describes a new factor idea or asks to write/develop/compute a factor.

## Input
- User provides: natural language description of the factor idea
- Auto-fetched: current node address (run `/connect` first if unknown)

## Workflow

### Step 1: Clarify factor logic
Summarize the factor computation in precise terms. Confirm with the user before writing code.

### Step 2: Check for duplicates
Before coding, run `/factor-query` to verify this factor hasn't been studied before.

### Step 3: Write factor code
Create `code/<factor_name>.py` following this structure:

```python
import pandas as pd
from pathlib import Path

DATA_DIR = Path("<YOUR_DATA_PATH>")
OUT_DIR  = Path("output/factors")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MONTHS_TO_PROCESS = 12  # only recent N months

def compute_factor(month: str) -> pd.DataFrame:
    """
    Args:
        month: YYYYMM string
    Returns:
        DataFrame with date index, ticker columns, factor values
    """
    df = pd.read_parquet(DATA_DIR / f"{month}.parquet")
    # --- factor logic here ---
    factor = ...
    return factor

def main():
    months = sorted([p.stem for p in DATA_DIR.glob("*.parquet")])[-MONTHS_TO_PROCESS:]
    results = [compute_factor(m) for m in months]
    out = pd.concat(results).sort_index()
    out = out.shift(1)  # prevent look-ahead bias
    out.to_parquet(OUT_DIR / "<factor_name>.parquet")

if __name__ == "__main__":
    main()
```

**Rules:**
- Never hardcode ticker lists
- Filter US equities using the standard identifier column
- Always `sort_index()` → `shift(1)` → `to_parquet()`

### Step 4: Submit to HPC
Run remotely in background:
```bash
ssh <NODE> "cd <PROJECT_DIR> && nohup python code/<factor_name>.py > output/logs/<factor_name>.log 2>&1 &"
```

### Step 5: Monitor
Check logs every 30 seconds until complete or timeout (5 min per month = error):
```bash
ssh <NODE> "tail -20 output/logs/<factor_name>.log"
```

### Step 6: Validate output
```bash
ssh <NODE> "python -c \"import pandas as pd; df = pd.read_parquet('output/factors/<factor_name>.parquet'); print(df.shape, df.isnull().mean().mean())\""
```

## Error Handling
- Import errors: fix dependencies, re-run
- Timeout (>5 min/month): stop job, profile bottleneck, vectorize with numpy/numba
- NaN ratio > 30%: warn user, check filtering logic

## Linked Skills
- On success: automatically trigger `/backtest`
