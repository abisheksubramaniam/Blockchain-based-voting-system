"""
MODULE 1: Voter Registration & Authentication
Team Member: Person 1
Responsibility: Handles voter registration, credential generation, and authentication
"""

import hashlib
import hmac
import secrets
import json
import os
import re
from datetime import datetime

# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
VOTERS_DB_FILE = "data/voters.json"
SECRET_KEY = b"VOTING_SYSTEM_SECRET_2024"   # In production: load from env


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
def _load_voters() -> dict:
    """Load voters database from file."""
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(VOTERS_DB_FILE):
        return {}
    with open(VOTERS_DB_FILE, "r") as f:
        return json.load(f)


def _save_voters(voters: dict) -> None:
    """Persist voters database to file."""
    os.makedirs("data", exist_ok=True)
    with open(VOTERS_DB_FILE, "w") as f:
        json.dump(voters, f, indent=2)


def hash_password(password: str, salt: str) -> str:
    """Hash password with salt using SHA-256."""
    return hashlib.sha256((password + salt).encode()).hexdigest()


def generate_voter_token(voter_id: str) -> str:
    """Generate a secure HMAC token for a voter session."""
    token_data = f"{voter_id}:{datetime.utcnow().isoformat()}"
    token = hmac.new(SECRET_KEY, token_data.encode(), hashlib.sha256).hexdigest()
    return token


def verify_voter_token(voter_id: str, token: str, stored_token: str) -> bool:
    """Verify the session token using constant-time comparison."""
    return hmac.compare_digest(token, stored_token)


# ─────────────────────────────────────────────
#  CORE FUNCTIONS
# ─────────────────────────────────────────────
def register_voter(name: str, voter_id: str, password: str) -> dict:
    """
    Register a new voter.
    Returns: dict with status and voter credentials.
    """
    # Validate inputs
    if not re.match(r"^[A-Za-z\s]{3,50}$", name):
        return {"status": "error", "message": "Invalid name format."}
    if not re.match(r"^[A-Z0-9]{6,12}$", voter_id):
        return {"status": "error", "message": "Voter ID must be 6–12 uppercase alphanumeric chars."}
    if len(password) < 8:
        return {"status": "error", "message": "Password must be at least 8 characters."}

    voters = _load_voters()

    if voter_id in voters:
        return {"status": "error", "message": "Voter ID already registered."}

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)
    token = generate_voter_token(voter_id)

    voters[voter_id] = {
        "name": name,
        "voter_id": voter_id,
        "password_hash": password_hash,
        "salt": salt,
        "token": token,
        "has_voted": False,
        "registered_at": datetime.utcnow().isoformat(),
    }
    _save_voters(voters)

    return {
        "status": "success",
        "message": f"Voter '{name}' registered successfully.",
        "voter_id": voter_id,
        "token": token,   # Hand this token to Module 2 for session use
    }


def authenticate_voter(voter_id: str, password: str) -> dict:
    """
    Authenticate a voter with ID and password.
    Returns: dict with status and session token.
    """
    voters = _load_voters()

    if voter_id not in voters:
        return {"status": "error", "message": "Voter ID not found."}

    record = voters[voter_id]
    computed_hash = hash_password(password, record["salt"])

    if not hmac.compare_digest(computed_hash, record["password_hash"]):
        return {"status": "error", "message": "Invalid credentials."}

    # Refresh session token on each login
    new_token = generate_voter_token(voter_id)
    voters[voter_id]["token"] = new_token
    _save_voters(voters)

    return {
        "status": "success",
        "message": "Authentication successful.",
        "voter_id": voter_id,
        "name": record["name"],
        "has_voted": record["has_voted"],
        "token": new_token,
    }


def mark_voter_as_voted(voter_id: str) -> dict:
    """
    Called by Module 3 (Vote Casting) after a vote is cast successfully.
    Prevents double voting.
    """
    voters = _load_voters()
    if voter_id not in voters:
        return {"status": "error", "message": "Voter not found."}
    if voters[voter_id]["has_voted"]:
        return {"status": "error", "message": "Voter has already voted."}

    voters[voter_id]["has_voted"] = True
    _save_voters(voters)
    return {"status": "success", "message": "Voter marked as voted."}


def check_voter_status(voter_id: str) -> dict:
    """Check if a voter has already voted."""
    voters = _load_voters()
    if voter_id not in voters:
        return {"status": "error", "message": "Voter not found."}
    v = voters[voter_id]
    return {
        "status": "success",
        "voter_id": voter_id,
        "name": v["name"],
        "has_voted": v["has_voted"],
    }


def get_all_voters_summary() -> list:
    """Return a non-sensitive summary of all registered voters (for admin)."""
    voters = _load_voters()
    return [
        {
            "voter_id": vid,
            "name": v["name"],
            "has_voted": v["has_voted"],
            "registered_at": v["registered_at"],
        }
        for vid, v in voters.items()
    ]


# ─────────────────────────────────────────────
#  STANDALONE TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Module 1: Voter Registration & Authentication ===\n")

    # Register
    r1 = register_voter("Alice Kumar", "ALICE01", "securepass123")
    print("Register Alice:", r1)

    r2 = register_voter("Bob Singh", "BOB002", "mypassword9")
    print("Register Bob:", r2)

    # Duplicate check
    r3 = register_voter("Alice Duplicate", "ALICE01", "anotherpass")
    print("Duplicate register:", r3)

    # Authenticate
    auth = authenticate_voter("ALICE01", "securepass123")
    print("\nAuthenticate Alice:", auth)

    bad_auth = authenticate_voter("ALICE01", "wrongpass")
    print("Wrong password:", bad_auth)

    # Status
    print("\nVoter status:", check_voter_status("ALICE01"))
    print("\nAll voters:", get_all_voters_summary())
