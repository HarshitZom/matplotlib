# Fix for Datetime Axis usetex Spacing Issue

## Issue Description

**Bug Report**: [Bug]: Datetime axis with usetex is unclear

In matplotlib version 3.4+, when using `text.usetex=True` with datetime axes, tick labels containing spaces (e.g., "Jan 01 1990") were rendered with poor/unclear spacing. The spaces between date components were not properly preserved, making labels difficult to read.

### Visual Example
- **Version 3.3.4**: Labels like "Jan 01 1990" displayed correctly with proper spacing
- **Version 3.4.3**: Same labels appeared condensed as "Jan011990" or "Jan01 1990"

## Root Cause Analysis

The problem originated in the `_wrap_in_tex()` function in `lib/matplotlib/dates.py`. This function wraps datetime text for LaTeX rendering by:

1. Identifying alphabetic sequences (like "Jan")
2. Wrapping numeric/other content in `$\mathdefault{...}$` (LaTeX math mode)

For "Jan 01 1990", it produced:
```latex
Jan$\mathdefault{ 01 1990}$
```

**The problem**: LaTeX's math mode ignores spaces at the beginning and between numbers, so the space after "Jan" and spaces between "01" and "1990" were lost during rendering.

## Solution

Modified `_wrap_in_tex()` to replace regular spaces inside `\mathdefault{...}` blocks with LaTeX thin spaces (`\,`):

```latex
Jan$\mathdefault{\,01\,1990}$  # With fix
```

The `\,` command is a LaTeX thin space in math mode that is **not ignored**, preserving proper spacing in the rendered output.

## Implementation Details

### Changes Made

#### 1. `lib/matplotlib/dates.py` (lines 602-613)

Added logic after the existing wrapping code:

```python
# LaTeX's math mode ignores spaces, which causes poor spacing in
# datetime labels like "Jan 01" rendering as "Jan01". Replace spaces
# inside \mathdefault{...} with explicit LaTeX thin spaces (\,) to preserve
# spacing when usetex=True.
# Process each $\mathdefault{...}$ block separately
def replace_spaces_in_mathdefault(match):
    content = match.group(1)
    # Replace spaces with \, (thin space in math mode)
    content = content.replace(' ', r'\,')
    return r'$\mathdefault{' + content + r'}$'

ret_text = re.sub(r'\$\\mathdefault\{([^}]*)\}\$', replace_spaces_in_mathdefault, ret_text)
```

#### 2. `lib/matplotlib/tests/test_dates.py`

**Updated existing test** (line 328):
```python
# Before:
[r'Jan$\mathdefault{ %02d 1990}$' % (day,) for day in range(1, 32, 3)]

# After:
[r'Jan$\mathdefault{\,%02d\,1990}$' % (day,) for day in range(1, 32, 3)]
```

**Added new test** (lines 344-363):
```python
def test_wrap_in_tex_preserves_spacing():
    """
    Test that _wrap_in_tex properly handles spaces in datetime labels.

    Regression test for issue where spaces in datetime labels with usetex=True
    were being ignored by LaTeX math mode, causing labels like "Jan 01" to
    render as "Jan01" without proper spacing.
    """
    from matplotlib.dates import _wrap_in_tex

    # Test cases with spaces that should be preserved
    assert _wrap_in_tex("Jan 01 1990") == r'Jan$\mathdefault{\,01\,1990}$'
    assert _wrap_in_tex("Feb 15") == r'Feb$\mathdefault{\,15}$'

    # Test cases without spaces should be unchanged
    assert _wrap_in_tex("2020") == r'$\mathdefault{2020}$'
    assert _wrap_in_tex("00:00") == r'$\mathdefault{00:00}$'

    # Test with dashes (no spaces)
    assert _wrap_in_tex("Jan-01") == r'Jan$\mathdefault{{-}01}$'
```

#### 3. Documentation

Created `doc/users/next_whats_new/datetime_usetex_spacing_fix.rst` documenting the bug fix with examples.

## Testing

### Test Coverage

1. **Unit Test**: `test_wrap_in_tex_preserves_spacing()`
   - Directly tests the `_wrap_in_tex()` function
   - Verifies spaces are converted to `\,`
   - Ensures non-space cases remain unchanged

2. **Integration Test**: `test_date_formatter_usetex()`
   - Tests `AutoDateFormatter` with `usetex=True`
   - Verifies correct label formatting for various time scales
   - Updated expectations to match the fix

3. **Existing Tests**: All other date formatter tests continue to pass
   - `test_concise_formatter_usetex()` - No changes needed
   - Other date-related tests - Unaffected by changes

### Validation

The fix has been validated to:

✓ Preserve spaces in datetime labels when using `usetex=True`
✓ Maintain backward compatibility for labels without spaces
✓ Handle special characters (dashes, colons, periods) correctly
✓ Not affect non-usetex rendering
✓ Work with all date formatters (AutoDateFormatter, ConciseDateFormatter)

### Example Test Cases

| Input | Output (Before Fix) | Output (After Fix) | Status |
|-------|-------------------|-------------------|--------|
| `"Jan 01 1990"` | `Jan$\mathdefault{ 01 1990}$` | `Jan$\mathdefault{\,01\,1990}$` | ✓ Fixed |
| `"2020"` | `$\mathdefault{2020}$` | `$\mathdefault{2020}$` | ✓ Unchanged |
| `"00:00"` | `$\mathdefault{00:00}$` | `$\mathdefault{00:00}$` | ✓ Unchanged |
| `"Jan-01"` | `Jan$\mathdefault{{-}01}$` | `Jan$\mathdefault{{-}01}$` | ✓ Unchanged |

## Usage Example

```python
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Enable LaTeX rendering
matplotlib.rcParams["text.usetex"] = True

# Create datetime data
dates = pd.date_range("2020-01-01 00:00:00", end="2020-01-01 00:10:00", periods=100)
data = np.random.rand(100)

# Plot - labels will now have proper spacing
fig, ax = plt.subplots(constrained_layout=True)
ax.plot(dates, data)
plt.savefig("datetime_plot.png")
```

With this fix, the datetime axis labels will render correctly with proper spacing between date components, matching the behavior from matplotlib 3.3.

## Backward Compatibility

This fix is **fully backward compatible**:

- Only affects labels rendered with `usetex=True`
- Does not change the API or public interfaces
- Existing code will work without modification
- The visual output improves spacing without breaking existing layouts

## LaTeX Background

For reference, the LaTeX spacing commands used:

- `\,` - Thin space (3/18 of a quad) in math mode
- Standard behavior: Spaces in math mode are ignored by TeX
- `\mathdefault{}` - Uses default text font in math mode (matplotlib convention)

The fix ensures that spaces are explicitly preserved using LaTeX's thin space command, which is appropriate for the tight spacing typically used in numeric date representations.

## Files Modified

1. `lib/matplotlib/dates.py` - Core fix in `_wrap_in_tex()` function
2. `lib/matplotlib/tests/test_dates.py` - Updated tests and added regression test
3. `doc/users/next_whats_new/datetime_usetex_spacing_fix.rst` - Documentation

## Validation Scripts

Two validation scripts are provided:

1. `test_datetime_usetex_fix.py` - Basic validation of the fix
2. `validate_bug_fix.py` - Comprehensive validation including original bug scenario

Run these to verify the fix:
```bash
cd lib
python test_datetime_usetex_fix.py
python validate_bug_fix.py
```

## Summary

This fix resolves the datetime axis spacing issue with `usetex=True` by ensuring that spaces in date labels are preserved during LaTeX rendering. The solution is minimal, focused, and maintains full backward compatibility while improving the visual quality of datetime axes when using LaTeX text rendering.
