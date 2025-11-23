#!/usr/bin/env python
"""
Comprehensive test to verify the bug fix works correctly in all scenarios.

This test can be run standalone to verify the fix without needing pytest.
Usage: python comprehensive_test.py
"""

import sys
import os

# Add lib to path to import matplotlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib'))

def test_scenario_1_rc_context_with_get_backend():
    """Original bug: figure in rc_context disappears after get_backend()"""
    print("\n[Test 1] Testing rc_context with get_backend()...")

    import matplotlib.pyplot as plt
    from matplotlib import get_backend, rc_context

    plt.close('all')

    with rc_context():
        fig = plt.figure()

    before = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures before get_backend(): {before}")

    get_backend()

    after = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures after get_backend(): {after}")

    assert before == after == 1, f"Expected 1 figure, but got {after}"

    # Verify plt.close still works
    plt.close(fig)
    assert len(plt._pylab_helpers.Gcf.figs) == 0, "Figure should be closed"

    print("  ✓ PASSED")


def test_scenario_2_figure_without_rc_context():
    """Test that normal figure creation still works"""
    print("\n[Test 2] Testing normal figure creation...")

    import matplotlib.pyplot as plt
    from matplotlib import get_backend

    plt.close('all')

    fig = plt.figure()

    before = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures before get_backend(): {before}")

    get_backend()

    after = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures after get_backend(): {after}")

    assert before == after == 1, f"Expected 1 figure, but got {after}"

    plt.close(fig)
    print("  ✓ PASSED")


def test_scenario_3_ion_workaround():
    """Test that the plt.ion() workaround still works"""
    print("\n[Test 3] Testing with plt.ion() workaround...")

    import matplotlib.pyplot as plt
    from matplotlib import get_backend, rc_context

    plt.close('all')
    plt.ion()

    with rc_context():
        fig = plt.figure()

    before = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures before get_backend(): {before}")

    get_backend()

    after = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures after get_backend(): {after}")

    assert before == after == 1, f"Expected 1 figure, but got {after}"

    plt.close(fig)
    plt.ioff()
    print("  ✓ PASSED")


def test_scenario_4_multiple_figures():
    """Test with multiple figures"""
    print("\n[Test 4] Testing with multiple figures...")

    import matplotlib.pyplot as plt
    from matplotlib import get_backend, rc_context

    plt.close('all')

    fig1 = plt.figure()
    with rc_context():
        fig2 = plt.figure()
        fig3 = plt.figure()

    before = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures before get_backend(): {before}")

    get_backend()

    after = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures after get_backend(): {after}")

    assert before == after == 3, f"Expected 3 figures, but got {after}"

    plt.close('all')
    print("  ✓ PASSED")


def test_scenario_5_switch_backend_closes_figures():
    """Test that explicit switch_backend still closes figures"""
    print("\n[Test 5] Testing explicit switch_backend closes figures...")

    import matplotlib.pyplot as plt
    from matplotlib import get_backend

    plt.close('all')

    # Create some figures
    fig1 = plt.figure()
    fig2 = plt.figure()

    before = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures before switch: {before}")

    current_backend = get_backend()

    # Switch to a different backend
    # Use 'agg' as it's always available and non-interactive
    if current_backend.lower() != 'agg':
        plt.switch_backend('agg')
    else:
        # If already on agg, switch to template
        plt.switch_backend('template')

    after = len(plt._pylab_helpers.Gcf.figs)
    print(f"  Figures after switch: {after}")

    # Figures should be closed when explicitly switching backends
    assert after == 0, f"Expected 0 figures after switch, but got {after}"

    print("  ✓ PASSED")


if __name__ == '__main__':
    print("=" * 70)
    print("Running comprehensive bug fix tests")
    print("=" * 70)

    try:
        test_scenario_1_rc_context_with_get_backend()
        test_scenario_2_figure_without_rc_context()
        test_scenario_3_ion_workaround()
        test_scenario_4_multiple_figures()
        test_scenario_5_switch_backend_closes_figures()

        print("\n" + "=" * 70)
        print("✅ ALL TESTS PASSED!")
        print("=" * 70)

    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
