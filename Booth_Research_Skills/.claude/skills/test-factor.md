# Skill: test-factor

## Trigger
When the user asks to test, validate, or verify a factor script — or automatically after `/alpha`
generates new code before submitting to HPC.

## Input
- User provides: factor name or path to factor script (e.g., `code/<factor_name>.py`)
- Auto-fetched: node address from `/connect`

## Workflow

### Step 1: Static analysis
Run locally before touching the HPC:

```bash
# syntax check
python -m py_compile code/<factor_name>.py && echo "Syntax OK"

# import check (catches missing dependencies)
python -c "import ast, sys; ast.parse(open('code/<factor_name>.py').read()); print('AST OK')"
```

Check the source for these common mistakes and flag any found:
- [ ] Hardcoded ticker list (`["000001", ...]`)
- [ ] Missing `shift(1)` before `to_parquet`
- [ ] `sort_index()` called after `shift(1)` (wrong order)
- [ ] Look-ahead: using same-day close to predict same-day return
- [ ] Non-US equity filter missing
- [ ] Hardcoded absolute path strings

### Step 2: Dry run on one month of data
Run the factor on a single recent month with a timeout guard:

```bash
ssh <NODE> "cd <PROJECT_DIR> && timeout 300 python -c \"
import code.<factor_name> as f
result = f.compute_factor('<LATEST_MONTH>')
print('Shape:', result.shape)
print('NaN%:', result.isnull().mean().mean().round(4))
print('Sample:\\n', result.iloc[:3, :5])
\""
```

Pass criteria:
- Exits within 5 minutes
- Output shape is `(trading_days, n_tickers)` — not transposed
- NaN ratio < 30%
- Values are finite (no inf)

### Step 3: Sanity checks on output
```bash
ssh <NODE> "python -c \"
import pandas as pd
df = pd.read_parquet('output/factors/<factor_name>.parquet')

assert df.index.is_monotonic_increasing, 'Index not sorted'
assert not df.index.duplicated().any(), 'Duplicate dates'
assert df.columns.dtype == object, 'Columns should be ticker strings'
import numpy as np
assert not np.isinf(df.values).any(), 'Inf values found'
print('All checks passed')
\""
```

### Step 4: Look-ahead bias check
Verify the factor is shifted correctly — factor on day T must not use data from day T:

```bash
ssh <NODE> "python -c \"
import pandas as pd
df = pd.read_parquet('output/factors/<factor_name>.parquet')
# First row must be NaN (result of shift(1))
assert df.iloc[0].isnull().all(), 'First row not NaN — shift(1) may be missing'
print('Look-ahead check passed')
\""
```

### Step 5: Report result
On all checks passing:
```
✓ Syntax OK
✓ No static issues found
✓ Dry run: shape=(N, M), NaN%=X.X%
✓ Sanity checks passed
✓ Look-ahead bias check passed
→ Ready for full run and /backtest
```

On any failure: show the failing check, the error message, and the exact line in the factor code
to fix. Do not proceed to `/backtest` until all checks pass.

## Error Handling
- Timeout on dry run: kill the job, flag as a performance issue, suggest profiling with `cProfile`
- Import error on HPC: check that the correct Python environment is activated
- Shape transposed `(n_tickers, trading_days)`: remind to use date as index, tickers as columns

## Linked Skills
- All checks pass → trigger `/backtest`
- Static issues found → return to `/alpha` to fix before re-testing
