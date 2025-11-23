# Bug Fix: Colorbar drawedges with extend

## Issue
When creating a matplotlib colorbar with `drawedges=True` and `extend='both'` (or `'min'`/`'max'`), the black edge lines at the boundaries between the main colorbar and the extension triangles were not being drawn.

## Root Cause
In `lib/matplotlib/colorbar.py`, line 655, the code unconditionally used `[1:-1]` slicing to exclude the first and last divider segments. This was correct for `extend='neither'` (outer edges should not be drawn), but incorrect when extensions are present (those edges are at the boundaries with extensions and should be drawn).

## Solution
Modified the `_add_solids` method to conditionally slice segments based on extension type:
- `extend='neither'`: Use `[1:-1]` to exclude both outer edges (original behavior)
- `extend='min'`: Use `[:-1]` to keep first edge (at lower extension), exclude last edge
- `extend='max'`: Use `[1:]` to exclude first edge, keep last edge (at upper extension)
- `extend='both'`: Keep all edges (at both extension boundaries)

The implementation uses the existing `_extend_lower()` and `_extend_upper()` methods which correctly handle orientation, axis inversion, and proper interpretation of 'min'/'max'.

## Changes
1. **lib/matplotlib/colorbar.py** (lines 654-674): Modified `_add_solids` method
2. **lib/matplotlib/tests/test_colorbar.py** (lines 1042-1070): Added `test_colorbar_drawedges_extend()` regression test

## Testing
- Added image comparison test covering all four extend options
- Test ensures edges are correctly drawn at extension boundaries
- Backward compatible: behavior unchanged when `extend='neither'`

## Verification
Run the test:
```bash
pytest lib/matplotlib/tests/test_colorbar.py::test_colorbar_drawedges_extend
```

Example code demonstrating the fix:
```python
import matplotlib as mpl
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import from_levels_and_colors

my_cmap = mpl.cm.viridis
bounds = np.arange(10)
colors = my_cmap(np.linspace(100, 255, len(bounds) + 1).astype(int))
my_cmap, my_norm = from_levels_and_colors(bounds, colors, extend='both')

fig, ax = plt.subplots(figsize=(5, 1))
mpl.colorbar.ColorbarBase(ax, cmap=my_cmap, norm=my_norm,
                          orientation='horizontal', drawedges=True)
plt.show()
```

**Result**: Edges are now visible at all color boundaries including at the extension interfaces.
