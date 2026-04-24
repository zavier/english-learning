import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("Testing imports...")

try:
    from app.core.config import settings
    print("OK: app.core.config imported successfully")
except Exception as e:
    print(f"FAILED: Failed to import app.core.config: {e}")

try:
    from app.db.database import engine, Base, init_db
    print("OK: app.db.database imported successfully")
except Exception as e:
    print(f"FAILED: Failed to import app.db.database: {e}")

try:
    from app.models.user import User
    print("OK: app.models.user imported successfully")
except Exception as e:
    print(f"FAILED: Failed to import app.models.user: {e}")

try:
    from app.auth.auth import verify_password, get_password_hash
    print("OK: app.auth.auth imported successfully")
except Exception as e:
    print(f"FAILED: Failed to import app.auth.auth: {e}")

try:
    from app.main import app
    print("OK: app.main imported successfully")
except Exception as e:
    print(f"FAILED: Failed to import app.main: {e}")

print("\nImport test completed!")
