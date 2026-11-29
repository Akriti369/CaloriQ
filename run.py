"""
FoodScanner
Application Entry Point

Run this file to start the Flask development server.
"""

from backend.app import app
from backend.config import HOST, PORT, DEBUG


if __name__ == "__main__":
    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG
    )