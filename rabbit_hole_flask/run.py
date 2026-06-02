#!/usr/bin/env python3
"""
Rabbit Hole Explorer — Flask Server Startup
"""
import sys
import os

# Put api/ on the path so imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from main import create_app

print("🐇 Internet Rabbit Hole Explorer  (Flask Edition)")
print("=" * 50)

app = create_app()

print()
print("  App   →  http://localhost:8000")
print("=" * 50)

app.run(debug=True, host='0.0.0.0', port=8000)
