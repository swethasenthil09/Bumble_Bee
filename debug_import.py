import sys
import traceback
import os

# Add current directory to path
sys.path.insert(0, os.getcwd())

with open("full_traceback.txt", "w", encoding="utf-8") as f:
    f.write("Attempting to import backend.main...\n")
    try:
        from backend import main
        f.write("Import successful!\n")
    except Exception:
        f.write("\n--- Traceback ---\n")
        traceback.print_exc(file=f)
        f.write("-----------------\n")
        print("Traceback written to full_traceback.txt")
        sys.exit(1)
