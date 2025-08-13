# scripts/print_routes.py
import sys
from pathlib import Path

# Add the "src" folder to the Python path
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from telemetry.main import create_app

app = create_app()

for r in app.routes:
    methods = sorted(getattr(r, "methods", []) or [])
    print(f"{r.path}  {methods}")
