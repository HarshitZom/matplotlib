"""
==========================
Text Antialiasing Control
==========================

This example demonstrates the new per-artist antialiasing control for Text
objects. Text antialiasing can now be set individually for each text object,
similar to other artists like Line2D and Patch.
"""

import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# Example 1: Setting antialiasing at construction time
ax1.set_title('Setting Antialiasing at Construction')
ax1.text(0.5, 0.7, 'Antialiased Text (Default)',
         ha='center', va='center', fontsize=16, antialiased=True,
         bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.5))

ax1.text(0.5, 0.3, 'Non-antialiased Text',
         ha='center', va='center', fontsize=16, antialiased=False,
         bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.5))

ax1.set_xlim(0, 1)
ax1.set_ylim(0, 1)
ax1.axis('off')

# Example 2: Modifying antialiasing after creation
ax2.set_title('Modifying Antialiasing After Creation')
text1 = ax2.text(0.5, 0.7, 'Modified to AA',
                 ha='center', va='center', fontsize=16,
                 bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
# Initially set to False, then change to True
text1.set_antialiased(False)
text1.set_antialiased(True)

text2 = ax2.text(0.5, 0.3, 'Modified to non-AA',
                 ha='center', va='center', fontsize=16,
                 bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.5))
# Initially defaults to rcParams, then change to False
text2.set_antialiased(False)

ax2.set_xlim(0, 1)
ax2.set_ylim(0, 1)
ax2.axis('off')

# Add annotations to show the feature works with Annotation objects too
ann = fig.text(0.5, 0.05, 'Works with Annotations too!',
               ha='center', fontsize=12, style='italic', antialiased=True)

plt.tight_layout()
plt.show()
