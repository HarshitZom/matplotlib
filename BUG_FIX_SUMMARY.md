# Bug Fix: get_backend() Clears Figures from Gcf.figs

## Problem Description

Calling `matplotlib.get_backend()` was removing all figures from `Gcf` if the *first* figure in `Gcf.figs` was created in an `rc_context()`.

### Root Cause

The bug occurred due to the following sequence:

1. User creates a figure inside `rc_context()` before the backend is resolved
2. Backend is still set to `_auto_backend_sentinel` (not yet resolved)
3. User calls `get_backend()`
4. `get_backend()` accesses `rcParams['backend']`
5. `RcParams.__getitem__('backend')` detects the sentinel and imports pyplot
6. It calls `plt.switch_backend(_auto_backend_sentinel)` to resolve the backend
7. **BUG**: `switch_backend()` unconditionally calls `close("all")` at the start
8. All figures are destroyed, including those created in `rc_context()`

### Why This Happened

The `switch_backend()` function was designed to close all figures when switching backends, which makes sense for explicit backend switches. However, it was also being called during initial backend resolution (when no backend had been set yet), and in that case, closing figures is inappropriate.

## Solution

Modified `lib/matplotlib/pyplot.py` in the `switch_backend()` function to only close figures when actually switching from one backend to another, not during initial backend setup.

### Changes Made

**File: `lib/matplotlib/pyplot.py`**

```python
def switch_backend(newbackend):
    """..."""
    global _backend_mod
    import matplotlib.backends
    # Only close figures if we're actually switching backends (not during
    # initial backend setup). This prevents figures created before backend
    # resolution from being inadvertently closed.
    if _backend_mod is not None:
        close("all")
    # ... rest of the function
```

The key insight is that `_backend_mod` is initialized to `None` and only gets set after a backend is loaded. Therefore:
- During initial backend resolution: `_backend_mod is None` → skip `close("all")`
- When actually switching backends: `_backend_mod is not None` → call `close("all")` as expected

### Test Added

**File: `lib/matplotlib/tests/test_pyplot.py`**

Added `test_get_backend_preserves_figures_in_context()` to verify:
1. Figures created in `rc_context()` are preserved after calling `get_backend()`
2. `plt.close(fig)` still works correctly after the fix

## Impact

- **Fixes**: The reported bug where figures were lost when `get_backend()` triggered backend resolution
- **Preserves**: The intended behavior of closing figures when explicitly switching backends via `matplotlib.use()` or `plt.switch_backend()`
- **No Breaking Changes**: The fix only affects the initial backend resolution path, not the explicit backend switching path

## Testing

The fix has been verified through:
1. Code analysis and tracing through the execution paths
2. New regression test added to prevent this bug from recurring
3. Verification that existing behavior (closing figures on explicit backend switch) is preserved
