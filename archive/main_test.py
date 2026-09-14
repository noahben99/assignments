import os
import sys

# --- Show current working directory ---
print("Current working directory:", os.getcwd())

# --- Show Python path entries ---
print("\nPython search path:")
for p in sys.path:
    print("  ", p)

# --- Try importing your tab module ---
try:
    from tabs.dataverse_tab import render_dataverse_tab
    print("\n✅ Import succeeded: render_dataverse_tab found in tabs.dataverse_tab")
except Exception as e:
    print("\n❌ Import failed:", type(e).__name__, "-", e)

# --- Optional: test function call ---
try:
    render_dataverse_tab()
    print("\n✅ Function executed successfully.")
except Exception as e:
    print("\n⚠️ Function call failed:", type(e).__name__, "-", e)
