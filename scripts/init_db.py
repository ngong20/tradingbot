"""
Initialize database and create tables.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core.database import init_db
from loguru import logger


if __name__ == "__main__":
    logger.info("Initializing database...")
    init_db()
    logger.info("✅ Database initialization complete!")

