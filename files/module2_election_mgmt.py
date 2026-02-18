"""
MODULE 2: Candidate & Election Management
Team Member: Person 2
Responsibility: Manages candidates, election setup, and election lifecycle (open/close)
"""

import json
import os
import hashlib
from datetime import datetime

ELECTION_DB_FILE = "data/election.json"


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
def _load_election() -> dict:
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(ELECTION_DB_FILE):
        return {"status": "not_created", "candidates": {}, "created_at": None, "closed_at": None}
    with open(ELECTION_DB_FILE, "r") as f:
        return json.load(f)


def _save_election(data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(ELECTION_DB_FILE, "w") as f:
        json.dump(data, f, indent=2)


def _candidate_id(name: str) -> str:
    """Derive a stable candidate ID from their name."""
    return hashlib.md5(name.strip().lower().encode()).hexdigest()[:8].upper()


# ─────────────────────────────────────────────
#  CORE FUNCTIONS
# ─────────────────────────────────────────────
def create_election(title: str, description: str = "") -> dict:
    """
    Initialize a new election. Must be done before adding candidates.
    """
    election = _load_election()
    if election["status"] in ("open", "closed"):
        return {"status": "error", "message": "An election already exists. Reset first."}

    election = {
        "title": title,
        "description": description,
        "status": "setup",          # setup → open → closed
        "candidates": {},
        "created_at": datetime.utcnow().isoformat(),
        "opened_at": None,
        "closed_at": None,
    }
    _save_election(election)
    return {"status": "success", "message": f"Election '{title}' created in setup mode."}


def add_candidate(name: str, party: str, manifesto: str = "") -> dict:
    """
    Add a candidate to the election (only in 'setup' status).
    """
    election = _load_election()

    if election["status"] == "not_created":
        return {"status": "error", "message": "No election created yet."}
    if election["status"] != "setup":
        return {"status": "error", "message": "Cannot add candidates after election has opened."}
    if not name.strip():
        return {"status": "error", "message": "Candidate name cannot be empty."}

    cid = _candidate_id(name)
    if cid in election["candidates"]:
        return {"status": "error", "message": f"Candidate '{name}' already exists."}

    election["candidates"][cid] = {
        "candidate_id": cid,
        "name": name.strip(),
        "party": party.strip(),
        "manifesto": manifesto.strip(),
        "added_at": datetime.utcnow().isoformat(),
    }
    _save_election(election)
    return {"status": "success", "message": f"Candidate '{name}' (ID: {cid}) added.", "candidate_id": cid}


def open_election() -> dict:
    """Open the election for voting. Requires at least 2 candidates."""
    election = _load_election()
    if election["status"] != "setup":
        return {"status": "error", "message": f"Cannot open: current status is '{election['status']}'."}
    if len(election["candidates"]) < 2:
        return {"status": "error", "message": "Need at least 2 candidates to open election."}

    election["status"] = "open"
    election["opened_at"] = datetime.utcnow().isoformat()
    _save_election(election)
    return {"status": "success", "message": "Election is now OPEN for voting."}


def close_election() -> dict:
    """Close the election. No more votes accepted after this."""
    election = _load_election()
    if election["status"] != "open":
        return {"status": "error", "message": f"Cannot close: current status is '{election['status']}'."}

    election["status"] = "closed"
    election["closed_at"] = datetime.utcnow().isoformat()
    _save_election(election)
    return {"status": "success", "message": "Election is now CLOSED. Results can be tallied."}


def get_election_status() -> dict:
    """Return current election info and candidate list."""
    election = _load_election()
    return {
        "title": election.get("title", "N/A"),
        "description": election.get("description", ""),
        "status": election.get("status"),
        "candidates": list(election.get("candidates", {}).values()),
        "opened_at": election.get("opened_at"),
        "closed_at": election.get("closed_at"),
    }


def get_candidate(candidate_id: str) -> dict:
    """Fetch a single candidate by ID (used by Module 3 for validation)."""
    election = _load_election()
    cid = candidate_id.upper()
    if cid not in election.get("candidates", {}):
        return {"status": "error", "message": "Candidate not found."}
    return {"status": "success", "candidate": election["candidates"][cid]}


def is_election_open() -> bool:
    """Quick boolean check used by Module 3."""
    return _load_election().get("status") == "open"


def reset_election() -> dict:
    """⚠️  Admin only — wipe election data for a fresh start."""
    _save_election({"status": "not_created", "candidates": {}, "created_at": None, "closed_at": None})
    return {"status": "success", "message": "Election data reset."}


# ─────────────────────────────────────────────
#  STANDALONE TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Module 2: Candidate & Election Management ===\n")

    reset_election()

    print(create_election("General Election 2024", "Choose your representative"))
    print(add_candidate("Priya Sharma", "Progressive Party", "Education and healthcare for all."))
    print(add_candidate("Rahul Verma", "National Front", "Economic growth and infrastructure."))
    print(add_candidate("Sunita Rao", "Green Alliance", "Sustainability and climate action."))

    # Try adding duplicate
    print(add_candidate("Priya Sharma", "Another Party"))

    print("\nElection Status:", json.dumps(get_election_status(), indent=2))
    print("\nOpen election:", open_election())
    print("Status after open:", get_election_status()["status"])
