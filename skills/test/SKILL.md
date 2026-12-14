---
name: test
description: Generate tests for a file, function, or recently modified code
---

Generate tests for: $ARGUMENTS

No argument: generate tests for the file written or modified most recently in this session.

Examples:
- `/test`
- `/test src/churn/features/build.py`
- `/test add_tenure_features`

If $ARGUMENTS is a file path, generate tests for all exported functions/classes in that file.
If $ARGUMENTS is a function name, generate tests for that specific function.

## Step 1: Detect project type and test framework

- `pyproject.toml` with `pytest` → Python/pytest
- `package.json` with `vitest` in devDependencies → TypeScript/Vitest
- `package.json` with `jest` in devDependencies → TypeScript/Jest
- Default TypeScript to Vitest if unclear

## Step 2: Python projects — pytest

### File conventions
- Place test file in `tests/` at the project root.
- Name: `test_<module_name>.py` mirroring `src/<pkg>/<module_name>.py`.
- Import the way the project's existing tests do, usually `from <pkg>.<module> import <target>`. Never add `sys.path` edits.

### Test structure
```python
"""Tests for <pkg>/<module_name>.py"""
import pytest
import pandas as pd
import numpy as np

from <pkg>.<module_name> import <TargetClass>


class Test<TargetClass>:
    """Tests for <TargetClass>."""

    @pytest.fixture
    def instance(self):
        """Create a standard test instance."""
        return <TargetClass>(...)

    def test_<method>_happy_path(self, instance):
        """Test <method> with valid input."""
        result = instance.<method>(valid_input)
        assert result == expected

    def test_<method>_empty_input(self, instance):
        """Test <method> with empty/zero input."""
        ...

    def test_<method>_raises_on_invalid(self, instance):
        """Test <method> raises ValueError on invalid input."""
        with pytest.raises(ValueError, match="expected message"):
            instance.<method>(invalid_input)

    @pytest.mark.parametrize("input,expected", [
        (case1_input, case1_expected),
        (case2_input, case2_expected),
    ])
    def test_<method>_parametrized(self, instance, input, expected):
        """Test <method> with multiple input/output pairs."""
        assert instance.<method>(input) == expected
```

### Coverage requirements for each function:
1. Happy path with typical valid input
2. Edge cases: empty input, None, zero, boundary values, empty DataFrame/array
3. Error cases: should raise the expected exception type
4. For ML/data science: test with small synthetic DataFrames (3-5 rows), not production data

### ML/DS-specific patterns

**DataFrame-in / DataFrame-out functions**: assert schema explicitly:
```python
def test_transform_output_schema(instance):
    result = instance.transform(sample_df)
    assert result.columns.tolist() == ["col_a", "col_b", "label"]
    assert result["label"].dtype == "int64"
```

**Seed fixture** (add to `conftest.py` when ML code uses randomness):
```python
@pytest.fixture(autouse=True)
def fix_random_seed():
    import random, numpy as np
    random.seed(42)
    np.random.seed(42)
    try:
        import torch
        torch.manual_seed(42)
    except ImportError:
        pass
```

**Synthetic data factory** (prefer over loading real files in tests):
```python
@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "feature_a": [1.0, 2.0, 3.0],
        "feature_b": ["x", "y", "z"],
        "target": [0, 1, 0],
    })
```

**Slow tests**: mark long-running training tests so CI can skip them:
```python
@pytest.mark.slow
def test_model_trains_to_convergence(sample_df):
    ...
```
Add to `pyproject.toml`:
```toml
[tool.pytest.ini_options]
markers = ["slow: marks tests as slow (deselect with '-m \"not slow\"')"]
```

## Step 3: TypeScript projects — Vitest or Jest

### File conventions
- Co-locate: `<file>.test.ts` next to `<file>.ts`, OR place in `__tests__/` if that pattern exists.
- Import using the same path aliases configured in tsconfig.

### Test structure (Vitest)
```typescript
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { functionUnderTest } from './<module>'

vi.mock('@supabase/supabase-js', () => ({ ... }))

describe('<ModuleName>', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('<functionName>', () => {
    it('returns expected result for valid input', async () => {
      const result = await functionUnderTest(validInput)
      expect(result).toEqual(expected)
    })

    it('throws on invalid input', async () => {
      await expect(functionUnderTest(null)).rejects.toThrow('expected message')
    })
  })
})
```

### Coverage requirements:
1. Success path
2. Error path (throws / rejects)
3. Mock verification: assert mocked dependencies were called with expected args
4. For Next.js Route Handlers and Server Actions: call the exported function with a `Request` or `FormData`, not via HTTP
5. For React components: test logic/state, not DOM structure unless using @testing-library/react

## Step 4: Run the tests and fix failures

After writing the test file, run it:
- Python: `uv run pytest tests/<new_test_file>.py -v`
- TypeScript: `npx vitest run <new_test_file>`

If tests fail, fix them. Do not leave failing tests behind.

## Step 5: Report

Summarize:
- Which functions/classes were tested
- Total test count and coverage of cases (happy path / edge / error)
- Test run results
