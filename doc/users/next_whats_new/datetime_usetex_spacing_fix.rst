Fixed spacing in datetime axis labels with usetex
-------------------------------------------------

When using ``text.usetex=True`` with datetime axes, tick labels with spaces
(such as "Jan 01 1990") were previously rendered with incorrect spacing due to
LaTeX math mode ignoring spaces. The labels would appear as "Jan011990" instead
of "Jan 01 1990".

This has been fixed by replacing spaces inside ``\mathdefault{...}`` blocks
with LaTeX thin spaces (``\,``), which are properly rendered in math mode.

.. code-block:: python

    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import numpy as np
    import pandas as pd

    # This now renders correctly with proper spacing
    matplotlib.rcParams["text.usetex"] = True

    dates = pd.date_range("2020-01-01", periods=10, freq='D')
    data = np.random.rand(10)

    fig, ax = plt.subplots()
    ax.plot(dates, data)
    plt.show()
