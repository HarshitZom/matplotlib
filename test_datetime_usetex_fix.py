"""
Test script to verify the datetime axis usetex spacing fix.

This script creates a simple datetime plot with usetex=True and verifies
that the tick labels are properly formatted with correct spacing.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

import datetime
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Test the _wrap_in_tex function directly
print("=" * 80)
print("Testing _wrap_in_tex function")
print("=" * 80)

from matplotlib.dates import _wrap_in_tex

test_cases = [
    ("Jan 01 1990", r'Jan$\mathdefault{\,01\,1990}$'),
    ("Feb 15", r'Feb$\mathdefault{\,15}$'),
    ("2020", r'$\mathdefault{2020}$'),
    ("00:00", r'$\mathdefault{00:00}$'),
]

all_pass = True
for text, expected in test_cases:
    result = _wrap_in_tex(text)
    passed = result == expected
    all_pass = all_pass and passed
    print(f"{'✓' if passed else '✗'} Input: {text!r:20s} Output: {result}")
    if not passed:
        print(f"   Expected: {expected}")

print(f"\n{'✓ All tests passed!' if all_pass else '✗ Some tests failed!'}")

# Test with AutoDateFormatter
print("\n" + "=" * 80)
print("Testing AutoDateFormatter with usetex=True")
print("=" * 80)

d1 = datetime.datetime(1990, 1, 1)
d2 = d1 + datetime.timedelta(days=30)

locator = mdates.AutoDateLocator(interval_multiples=False)
locator.create_dummy_axis()
locator.axis.set_view_interval(mdates.date2num(d1), mdates.date2num(d2))

formatter = mdates.AutoDateFormatter(locator, usetex=True)
formatted_labels = [formatter(loc) for loc in locator()]

print(f"\nFormatted labels (first 5):")
for i, label in enumerate(formatted_labels[:5]):
    print(f"  {i+1}. {label!r}")

# Check that spaces are properly replaced with \,
has_proper_spacing = any(r'\,' in label for label in formatted_labels)
print(f"\n{'✓' if has_proper_spacing else '✗'} Labels use \\, for spacing: {has_proper_spacing}")

print("\n" + "=" * 80)
print("Fix validation complete!")
print("=" * 80)
