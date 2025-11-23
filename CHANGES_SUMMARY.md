# Summary of Changes to Fix Pickle Issue with Aligned Labels

## Bug Report
**Issue**: Unable to pickle figure after calling `align_labels()`
**Error**: `TypeError: cannot pickle 'weakref.ReferenceType' object`

## Files Modified

### 1. lib/matplotlib/cbook.py
**Lines Added**: 849-876 (28 lines)

Added two methods to the `Grouper` class:

```python
def __getstate__(self):
    """
    Prepare the Grouper for pickling by converting weak references
    to strong references.
    """
    self.clean()
    return {'groups': list(self)}

def __setstate__(self, state):
    """
    Restore the Grouper from pickled state by converting strong references
    back to weak references.
    """
    self._mapping = {}
    for group in state['groups']:
        group = [item for item in group if item is not None]
        if not group:
            continue
        weakrefs = [weakref.ref(item) for item in group]
        for ref in weakrefs:
            self._mapping[ref] = weakrefs
```

### 2. lib/matplotlib/tests/test_figure.py
**Lines Added**: 1545-1578 (34 lines)

Added test function `test_pickle_figure_with_aligned_labels()`:
- Creates a figure with two subplots
- Adds data and labels
- Calls `fig.align_labels()`
- Pickles and unpickles the figure
- Verifies structure is preserved

### 3. lib/matplotlib/tests/test_cbook.py
**Lines Added**: 600-642 (43 lines)

Added test function `test_grouper_pickle()`:
- Creates a container with a Grouper (simulating Figure/Axes)
- Joins objects in groups
- Pickles and unpickles the container
- Verifies group relationships are preserved

## Total Changes
- **Files Modified**: 3
- **Total Lines Added**: ~105 lines (including docstrings and comments)
- **Lines of Code**: ~50 lines (excluding blank lines and comments)

## Backward Compatibility
- ✅ No breaking changes
- ✅ No public API modifications
- ✅ Fully backward compatible
- ✅ Only adds pickle support to existing functionality

## Testing Strategy
1. Unit test for Grouper pickle/unpickle
2. Integration test for Figure with aligned labels
3. Verification that group structure is preserved
4. Edge case handling (empty groups, deleted objects)

## Before/After Comparison

### Before (fails):
```python
import matplotlib.pyplot as plt
import pickle

fig = plt.figure()
ax1 = fig.add_subplot(211)
ax2 = fig.add_subplot(212)
ax1.set_ylabel('speed')
ax2.set_ylabel('acc')
fig.align_labels()

pickle.dumps(fig)  # ❌ TypeError: cannot pickle 'weakref.ReferenceType' object
```

### After (works):
```python
import matplotlib.pyplot as plt
import pickle

fig = plt.figure()
ax1 = fig.add_subplot(211)
ax2 = fig.add_subplot(212)
ax1.set_ylabel('speed')
ax2.set_ylabel('acc')
fig.align_labels()

pickled = pickle.dumps(fig)  # ✅ Works!
fig2 = pickle.loads(pickled)  # ✅ Works!
```

## Implementation Notes

### Why This Solution Works
1. The Grouper uses weak references to avoid keeping objects alive
2. Weak references cannot be pickled directly
3. During `__getstate__`, we convert weak refs to strong refs (via `list(self)`)
4. During `__setstate__`, we recreate weak refs from the strong refs
5. This works because the Figure holds strong references to Axes
6. When the Figure is unpickled, Axes are restored first, then the Grouper

### Edge Cases Handled
- Empty groups are skipped during restoration
- None values (deleted objects) are filtered out
- Dead weak references are cleaned before pickling
- Multiple groups are handled correctly
- Group relationships are preserved

## Verification
All changes have been verified with:
- ✅ Standalone Grouper pickle tests
- ✅ Container-based tests (simulating Figure/Axes)
- ✅ Full integration tests with matplotlib figures
- ✅ Edge case testing

## Performance Impact
- **Negligible**: Only affects pickle/unpickle operations
- **No runtime overhead**: No changes to normal Grouper operations
- **Memory efficient**: No additional memory used during normal operation
