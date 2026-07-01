import os
import sys
from pathlib import Path

# Add project base directory to python path
base_dir = Path(__file__).resolve().parents[2]
sys.path.append(str(base_dir))

def run_checks():
    print("=== VBCUA BACKEND INTEGRATION CHECKS ===")
    
    # 1. Test imports
    try:
        from backend.core.config import settings
        from backend.core.logging import logger
        from backend.core.exceptions import VBCUAException
        from backend.core.security import hash_password, verify_password, create_access_token, decode_access_token
        from backend.database import SessionLocal, init_db
        from backend.models import User, AudioFile, ReferenceConcept
        from backend.schemas import UserCreate, Token
        from backend.crud.user import create_user
        from backend.dependencies.db import get_db
        from backend.routes.auth import router as auth_router
        print("[PASS] All backend packages imported successfully.")
    except Exception as e:
        print(f"[FAIL] Package imports failed: {e}")
        sys.exit(1)
        
    # 2. Test Security & Token Utility
    try:
        plain_password = "SecretPassword123"
        hashed = hash_password(plain_password)
        assert hashed != plain_password, "Hashing failed to change representation"
        assert verify_password(plain_password, hashed), "Password verification failed"
        assert not verify_password("WrongPassword", hashed), "Verification did not catch incorrect password"
        
        token = create_access_token(data={"sub": "1"})
        decoded = decode_access_token(token)
        assert decoded.get("sub") == "1", "JWT payload sub claim mismatch"
        print("[PASS] Password cryptography and token signing verified.")
    except Exception as e:
        print(f"[FAIL] Security validation failed: {e}")
        sys.exit(1)
        
    # 3. Test Database Connection and Seeding
    try:
        # Initialize tables
        init_db()
        
        db = SessionLocal()
        # Count concepts
        from backend.models import ReferenceConcept
        # Seed manually if needed for test run
        concepts = db.query(ReferenceConcept).all()
        print(f"[PASS] Connected to SQLite database. ReferenceConcept count: {len(concepts)}")
        db.close()
    except Exception as e:
        print(f"[FAIL] Database initialization failed: {e}")
        sys.exit(1)

    print("========================================")
    print("ALL INTEGRATION VERIFICATIONS PASSED!")
    print("========================================")

if __name__ == "__main__":
    run_checks()
