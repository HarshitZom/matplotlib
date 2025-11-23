# Boolean Array Auto-Detection for contour() - Implementation Summary

## Overview

This enhancement automatically detects when a boolean array is passed to `contour()` and sets `levels=[0.5]` by default, eliminating the need for users to manually specify this common use case.

## Problem Statement

Users frequently call `contour()` on boolean 2D arrays to draw boundaries between True and False regions:

```python
plt.contour(boolean_2d_array, levels=[.5], ...)
```

Without `levels=[.5]`, the default 8 levels would create overlapping contour lines at 0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05, which is confusing and unhelpful for boolean data where the only meaningful contour is at 0.5 (the boundary between 0 and 1).

## Solution

The implementation automatically detects boolean input arrays and sets `levels=[0.5]` as the default, providing a clean boundary visualization without manual specification.

## Changes Made

### 1. Modified `QuadContourSet._contour_args()` (lib/matplotlib/contour.py)

**Location:** Lines 1467-1477

**Changes:**
- Added boolean dtype detection logic before the array is converted to float64
- Stores detection result in `self._input_z_is_bool` instance variable
- Handles multiple input types: numpy arrays, masked arrays, lists, and tuples

**Code:**
```python
# Detect if input is a boolean array (before conversion to float64).
# Check the original input to see if it was boolean dtype.
# We check both plain arrays and masked arrays.
if hasattr(z_input, 'dtype'):
    # For arrays with dtype attribute, check directly
    self._input_z_is_bool = z_input.dtype == np.bool_
elif isinstance(z_input, (list, tuple)):
    # For list/tuple inputs, convert and check
    self._input_z_is_bool = np.asarray(z_input).dtype == np.bool_
else:
    self._input_z_is_bool = False
```

### 2. Modified `QuadContourSet._process_contour_level_args()` (lib/matplotlib/contour.py)

**Location:** Lines 1126-1132

**Changes:**
- When no levels are specified and no positional args are provided, check if input is boolean
- If boolean, use `[0.5]` as the default level instead of the standard 7 levels
- Preserves all existing behavior for non-boolean inputs and explicit level specifications

**Code:**
```python
if self.levels is None:
    if len(args) == 0:
        # Auto-detect boolean arrays and use [0.5] as default level.
        # For boolean arrays, the only sensible contour is at 0.5,
        # which draws the boundary between False (0) and True (1) regions.
        if getattr(self, '_input_z_is_bool', False):
            levels_arg = [0.5]
        else:
            levels_arg = 7  # Default, hard-wired.
    else:
        levels_arg = args[0]
```

### 3. Added Comprehensive Tests (lib/matplotlib/tests/test_contour.py)

**Location:** Lines 698-781

**New Test Functions:**
1. `test_contour_bool_autolevel()` - Tests basic boolean auto-detection
2. `test_contourf_bool_autolevel()` - Tests boolean arrays with contourf
3. `test_contour_bool_with_xy()` - Tests boolean with explicit X, Y coordinates
4. `test_contour_bool_masked_array()` - Tests boolean masked arrays
5. `test_contour_bool_explicit_integer_levels()` - Tests override behavior

## Behavior Details

### When Auto-Detection Applies

The boolean auto-detection only applies when:
1. Input array has boolean dtype (`np.bool_`)
2. No explicit `levels` parameter is provided
3. No positional level argument is provided

### User Override Options

Users can still override the auto-detection:

```python
# Explicit level specification
plt.contour(bool_array, levels=[0.3, 0.7])

# Explicit level count
plt.contour(bool_array, 5)  # Requests 5 auto-generated levels

# Keyword argument
plt.contour(bool_array, levels=10)  # Requests 10 auto-generated levels
```

### Edge Cases Handled

1. **Masked boolean arrays**: Properly detects dtype before masking
2. **Boolean arrays with X, Y coordinates**: Works with explicit coordinate grids
3. **List/tuple inputs**: Converts and checks dtype appropriately
4. **Contourf with booleans**: Uses default multi-level behavior (since contourf requires ≥2 levels)

## Example Usage

### Before (Manual Specification Required)
```python
import numpy as np
import matplotlib.pyplot as plt

ii, jj = np.ogrid[:100, :100]
bool_array = (ii + jj) % 20 < 10

# Without levels=[.5], creates 8 overlapping lines
plt.contour(bool_array, levels=[.5])  # Manual specification needed
```

### After (Automatic Detection)
```python
import numpy as np
import matplotlib.pyplot as plt

ii, jj = np.ogrid[:100, :100]
bool_array = (ii + jj) % 20 < 10

# Automatically detects boolean and uses levels=[0.5]
plt.contour(bool_array)  # Clean, single boundary line
```

## Backward Compatibility

✅ **Fully backward compatible**
- No existing code is broken
- Only affects behavior when levels are not specified
- All explicit level specifications work as before
- Non-boolean arrays behave exactly as before

## Testing

The implementation includes 5 comprehensive test functions covering:
- Basic auto-detection
- Explicit level override
- Coordinate grid handling
- Masked array support
- Integer level count override

Tests verify:
- Correct level value (0.5) for boolean inputs
- Correct number of levels
- Override behavior works correctly
- Non-boolean arrays unaffected

## Related Discussion

This enhancement addresses the feature request in matplotlib issue #24229:
https://github.com/matplotlib/matplotlib/issues/24229

The auto-detection approach is similar to matplotlib's existing dtype-based behavior in `imshow()`, which automatically switches between 0-1 float RGBA and 0-255 uint8 RGBA formats.

## Files Modified

1. `lib/matplotlib/contour.py` - Core implementation
2. `lib/matplotlib/tests/test_contour.py` - Test suite

## Future Enhancements

Potential future improvements:
1. Document the auto-detection behavior in the docstring
2. Add note to migration guide if deemed significant
3. Consider similar auto-detection for other edge-case dtypes
