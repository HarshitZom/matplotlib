#!/usr/bin/env python3
"""
Validation script for the datetime usetex spacing bug fix.

This script reproduces the original bug report scenario and validates
that the fix resolves the issue.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

print("=" * 80)
print("Validating Bug Fix: Datetime axis with usetex spacing")
print("=" * 80)

# Import after setting path
from matplotlib.dates import _wrap_in_tex
import datetime
import matplotlib.dates as mdates

# Part 1: Test _wrap_in_tex function directly
print("\n1. Testing _wrap_in_tex function")
print("-" * 80)

test_cases = [
    # Original bug report cases
    ("Jan 01 1990", r'Jan$\mathdefault{\,01\,1990}$', "Date with month name"),
    ("00:02", r'$\mathdefault{00:02}$', "Time format"),

    # Additional test cases
    ("2020", r'$\mathdefault{2020}$', "Year only"),
    ("Jan-01", r'Jan$\mathdefault{{-}01}$', "Date with dash"),
    ("04:00", r'$\mathdefault{04:00}$', "Hour:minute"),
]

all_pass = True
for text, expected, description in test_cases:
    result = _wrap_in_tex(text)
    passed = result == expected
    all_pass = all_pass and passed

    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {description}")
    print(f"  Input:    {text!r}")
    print(f"  Expected: {expected!r}")
    print(f"  Got:      {result!r}")
    if not passed:
        print(f"  ERROR: Output doesn't match expected!")
    print()

# Part 2: Test with AutoDateFormatter (simulating the bug report)
print("\n2. Testing AutoDateFormatter with usetex=True")
print("-" * 80)

d1 = datetime.datetime(2020, 1, 1, 0, 0, 0)
d2 = datetime.datetime(2020, 1, 1, 0, 10, 0)

locator = mdates.AutoDateLocator(interval_multiples=False)
locator.create_dummy_axis()
locator.axis.set_view_interval(mdates.date2num(d1), mdates.date2num(d2))

formatter = mdates.AutoDateFormatter(locator, usetex=True)

# Get formatted labels
try:
    locs = locator()
    formatted_labels = [formatter(loc) for loc in locs]

    print(f"Generated {len(formatted_labels)} tick labels:")
    for i, label in enumerate(formatted_labels[:5]):  # Show first 5
        print(f"  {i+1}. {label!r}")

    # Check if any labels have proper spacing markers
    has_spacing_fix = any(r'\,' in label for label in formatted_labels if '$' in label)

    if has_spacing_fix:
        print("\n✓ PASS: Labels use \\, for spacing (fix is active)")
    else:
        # Check if labels have spaces at all
        has_spaces = any(' ' in label for label in formatted_labels)
        if has_spaces:
            print("\n✗ FAIL: Labels have spaces but no \\, markers")
            all_pass = False
        else:
            print("\n✓ OK: Labels don't have spaces (no fix needed)")

except Exception as e:
    print(f"\n✗ ERROR: Exception occurred: {e}")
    all_pass = False

# Part 3: Verify test expectations
print("\n3. Verifying test expectations")
print("-" * 80)

# From test_date_formatter_usetex
d1 = datetime.datetime(1990, 1, 1)
d2 = d1 + datetime.timedelta(days=30)

locator = mdates.AutoDateLocator(interval_multiples=False)
locator.create_dummy_axis()
locator.axis.set_view_interval(mdates.date2num(d1), mdates.date2num(d2))

formatter = mdates.AutoDateFormatter(locator, usetex=True)

try:
    locs = locator()
    formatted = [formatter(loc) for loc in locs]

    # Check first few labels match expected pattern
    expected_pattern = r'Jan$\mathdefault{\,'
    matches_pattern = any(expected_pattern in label for label in formatted)

    if matches_pattern:
        print("✓ PASS: Generated labels match expected pattern")
    else:
        print("✗ FAIL: Generated labels don't match expected pattern")
        print(f"  Expected pattern: {expected_pattern}")
        print(f"  First label: {formatted[0] if formatted else 'None'}")
        all_pass = False

except Exception as e:
    print(f"✗ ERROR: Exception occurred: {e}")
    all_pass = False

# Final summary
print("\n" + "=" * 80)
if all_pass:
    print("✓✓✓ ALL VALIDATIONS PASSED ✓✓✓")
    print("\nThe datetime usetex spacing bug has been successfully fixed!")
    print("Labels like 'Jan 01 1990' will now render correctly with proper spacing.")
else:
    print("✗✗✗ SOME VALIDATIONS FAILED ✗✗✗")
    print("\nPlease review the errors above.")
print("=" * 80)

sys.exit(0 if all_pass else 1)
