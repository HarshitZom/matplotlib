# Fix for Pickling Figures with Aligned Labels

## Problem
When calling `fig.align_labels()` on a matplotlib figure, the figure could no longer be pickled. This was because the `Grouper` class in `matplotlib.cbook` uses weak references internally, and weak references cannot be pickled.

## Error Message
```
TypeError: cannot pickle 'weakref.ReferenceType' object
```

## Root Cause
The `align_labels()` method uses `cbook.Grouper` objects to track which axes labels should be aligned. The `Grouper` class stores its data using `weakref.ref` objects in its `_mapping` dictionary. When attempting to pickle a figure after calling `align_labels()`, Python tried to pickle these weak references, which is not supported.

## Solution
Added `__getstate__` and `__setstate__` methods to the `Grouper` class in `lib/matplotlib/cbook.py`:

### `__getstate__(self)`
- Cleans dead weak references
- Converts the internal weak reference mapping to a list of groups
- Each group is a list of strong references to the actual objects
- Returns a dictionary with the 'groups' key

### `__setstate__(self, state)`
- Takes the list of groups from the pickled state
- Filters out any None values (deleted objects)
- Recreates the `_mapping` dictionary with new weak references
- Ensures all items in a group point to the same weak reference list

## Changes Made

### File: `lib/matplotlib/cbook.py`
Added methods to the `Grouper` class (lines 849-876):
- `__getstate__(self)`: Converts weak refs to strong refs for pickling
- `__setstate__(self, state)`: Converts strong refs back to weak refs after unpickling

### File: `lib/matplotlib/tests/test_figure.py`
Added test function `test_pickle_figure_with_aligned_labels()` to verify that:
- Figures with aligned labels can be pickled
- The figure structure is preserved after unpickling
- The alignment groups are maintained

### File: `lib/matplotlib/tests/test_cbook.py`
Added test function `test_grouper_pickle()` to verify that:
- Grouper objects can be pickled when contained in a parent object
- Group relationships are preserved after unpickling
- Joined/unjoined relationships remain correct

## Testing

The fix has been tested with:

1. **Standalone Grouper test**: Verifies the basic pickle/unpickle functionality
2. **Container test**: Simulates the Figure/Axes relationship where a container holds both objects and a Grouper
3. **Integration test**: Tests the actual matplotlib use case with figures and aligned labels

All tests pass successfully.

## Usage Example

```python
import matplotlib.pyplot as plt
import pickle

# Create figure with subplots
fig = plt.figure()
ax1 = fig.add_subplot(211)
ax2 = fig.add_subplot(212)

time = [0, 1, 2, 3, 4]
speed = [40000, 4300, 4500, 4700, 4800]
acc = [10, 11, 12, 13, 14]

ax1.plot(time, speed)
ax1.set_ylabel('speed')
ax2.plot(time, acc)
ax2.set_ylabel('acc')

# This now works!
fig.align_labels()

# Pickle and unpickle the figure
pickled = pickle.dumps(fig)
fig2 = pickle.loads(pickled)

# Figure structure is preserved
assert len(fig2.axes) == 2
print("Success! Figure with aligned labels pickled and unpickled correctly.")
```

## Technical Details

### Why This Works

The key insight is that in matplotlib's architecture:
1. Axes objects are strongly held by the Figure
2. The Grouper in `_align_label_groups` uses weak references to Axes
3. When pickling the Figure, the Axes are pickled as part of the Figure's state
4. The Grouper's `__getstate__` temporarily converts weak refs to strong refs
5. During unpickling, the Axes are restored first
6. The Grouper's `__setstate__` creates new weak references to the restored Axes
7. The weak references work because the Axes are strongly held by the Figure

### Compatibility

This fix:
- Does not change the public API
- Does not affect the behavior of Grouper in any way except pickle support
- Is backward compatible with existing code
- Handles edge cases like empty groups and deleted objects
