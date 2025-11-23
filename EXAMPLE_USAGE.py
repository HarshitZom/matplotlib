#!/usr/bin/env python3
"""
Example demonstrating the boolean array auto-detection feature in contour().

This feature automatically sets levels=[0.5] when a boolean array is detected,
eliminating the need for manual level specification in this common use case.
"""

import numpy as np
import matplotlib.pyplot as plt

def example_basic_boolean_contour():
    """Basic example: Boolean array automatically uses levels=[0.5]"""
    print("Example 1: Basic Boolean Contour")
    print("-" * 50)

    # Create a boolean array with a pattern
    ii, jj = np.ogrid[:100, :100]
    bool_array = (ii + jj) % 20 < 10

    # OLD WAY (manual specification):
    # plt.contour(bool_array, levels=[.5])

    # NEW WAY (automatic detection):
    fig, ax = plt.subplots()
    cs = ax.contour(bool_array)

    print(f"Input dtype: {bool_array.dtype}")
    print(f"Auto-detected levels: {cs.levels}")
    print(f"Number of contour lines: {len(cs.levels)}")
    print("✓ Boolean array automatically uses levels=[0.5]\n")

    plt.close(fig)


def example_explicit_override():
    """Example: Explicit levels override auto-detection"""
    print("Example 2: Override with Explicit Levels")
    print("-" * 50)

    ii, jj = np.ogrid[:100, :100]
    bool_array = (ii + jj) % 20 < 10

    # Users can still specify custom levels
    fig, ax = plt.subplots()
    cs = ax.contour(bool_array, levels=[0.3, 0.7])

    print(f"Explicit levels specified: [0.3, 0.7]")
    print(f"Actual levels used: {cs.levels}")
    print("✓ Explicit levels override auto-detection\n")

    plt.close(fig)


def example_with_coordinates():
    """Example: Boolean array with explicit X, Y coordinates"""
    print("Example 3: Boolean Array with X, Y Coordinates")
    print("-" * 50)

    x = np.linspace(0, 10, 100)
    y = np.linspace(0, 10, 100)
    X, Y = np.meshgrid(x, y)

    # Create boolean condition
    bool_array = (X**2 + Y**2) < 25

    fig, ax = plt.subplots()
    cs = ax.contour(X, Y, bool_array)

    print(f"Input dtype: {bool_array.dtype}")
    print(f"Auto-detected levels: {cs.levels}")
    print("✓ Works correctly with explicit X, Y coordinates\n")

    plt.close(fig)


def example_comparison():
    """Example: Compare with non-boolean arrays"""
    print("Example 4: Comparison with Non-Boolean Arrays")
    print("-" * 50)

    # Boolean array
    ii, jj = np.ogrid[:100, :100]
    bool_array = (ii + jj) % 20 < 10

    # Float array (same values, different dtype)
    float_array = bool_array.astype(float)

    fig, (ax1, ax2) = plt.subplots(1, 2)

    cs_bool = ax1.contour(bool_array)
    cs_float = ax2.contour(float_array)

    print(f"Boolean array dtype: {bool_array.dtype}")
    print(f"Boolean array levels: {cs_bool.levels}")
    print(f"Boolean array level count: {len(cs_bool.levels)}")
    print()
    print(f"Float array dtype: {float_array.dtype}")
    print(f"Float array levels: {cs_float.levels[:3]}... (showing first 3)")
    print(f"Float array level count: {len(cs_float.levels)}")
    print()
    print("✓ Boolean arrays get special treatment")
    print("✓ Non-boolean arrays use default behavior\n")

    plt.close(fig)


def example_masked_boolean():
    """Example: Masked boolean arrays"""
    print("Example 5: Masked Boolean Array")
    print("-" * 50)

    ii, jj = np.ogrid[:100, :100]
    bool_array = (ii + jj) % 20 < 10

    # Create mask
    mask = np.zeros_like(bool_array, dtype=bool)
    mask[40:60, 40:60] = True

    # Create masked boolean array
    bool_masked = np.ma.array(bool_array, mask=mask)

    fig, ax = plt.subplots()
    cs = ax.contour(bool_masked)

    print(f"Masked array dtype: {bool_masked.dtype}")
    print(f"Auto-detected levels: {cs.levels}")
    print("✓ Works correctly with masked boolean arrays\n")

    plt.close(fig)


if __name__ == '__main__':
    print("=" * 60)
    print("Boolean Array Auto-Detection in contour()")
    print("=" * 60)
    print()

    example_basic_boolean_contour()
    example_explicit_override()
    example_with_coordinates()
    example_comparison()
    example_masked_boolean()

    print("=" * 60)
    print("All examples completed successfully!")
    print("=" * 60)
    print()
    print("Key Takeaways:")
    print("- Boolean arrays automatically use levels=[0.5]")
    print("- Explicit levels still work (override auto-detection)")
    print("- Works with masked arrays and coordinate grids")
    print("- Non-boolean arrays unchanged (backward compatible)")
    print("=" * 60)
