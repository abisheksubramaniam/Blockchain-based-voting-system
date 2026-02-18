"""
MODULE 5: Results & Reporting
Team Member: Person 5
Responsibility: Tallies votes, generates results, produces reports, exports data
"""

import json
import os
import hashlib
from datetime import datetime

RESULTS_FILE = "data/results.json"


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
def _load_blockchain() -> list:
    path = "data/blockchain.json"
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f).get("chain", [])


def _load_election() -> dict:
    path = "data/election.json"
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


def _load_voters() -> dict:
    path = "data/voters.json"
    if not os.path.exists(path):
        return {}
    with open(path, "r") as f:
        return json.load(f)


# ─────────────────────────────────────────────
#  TALLY & RESULTS
# ─────────────────────────────────────────────
def tally_votes() -> dict:
    """
    Count votes from the blockchain and map to candidate names.
    Requires audit to pass before proceeding.
    """
    from module4_integrity import run_full_audit

    # Step 1: Audit blockchain integrity
    audit = run_full_audit()
    if not audit["passed"]:
        return {
            "status": "error",
            "message": "Cannot tally — blockchain integrity check FAILED.",
            "audit_issues": audit["issues"],
        }

    # Step 2: Load data
    chain = _load_blockchain()
    election = _load_election()
    candidates = election.get("candidates", {})

    if election.get("status") == "open":
        return {"status": "error", "message": "Election is still open. Close it first."}

    # Step 3: Count votes
    raw_tally = {}
    for block in chain[1:]:   # skip genesis
        cid = block["candidate_id"]
        raw_tally[cid] = raw_tally.get(cid, 0) + 1

    total_votes = sum(raw_tally.values())

    # Step 4: Build detailed results
    results = []
    for cid, candidate in candidates.items():
        vote_count = raw_tally.get(cid, 0)
        percentage = round((vote_count / total_votes * 100), 2) if total_votes > 0 else 0.0
        results.append({
            "candidate_id": cid,
            "name": candidate["name"],
            "party": candidate["party"],
            "votes": vote_count,
            "percentage": percentage,
        })

    # Step 5: Sort by votes descending
    results.sort(key=lambda x: x["votes"], reverse=True)

    # Step 6: Determine winner
    winner = results[0] if results else None
    is_tie = len(results) > 1 and results[0]["votes"] == results[1]["votes"]

    # Step 7: Voter turnout stats
    voters = _load_voters()
    total_registered = len(voters)
    turnout_pct = round((total_votes / total_registered * 100), 2) if total_registered > 0 else 0.0

    # Step 8: Generate results hash (tamper-evident fingerprint)
    results_data_str = json.dumps(results, sort_keys=True)
    results_hash = hashlib.sha256(results_data_str.encode()).hexdigest()

    final_results = {
        "status": "success",
        "election_title": election.get("title", "N/A"),
        "tallied_at": datetime.utcnow().isoformat(),
        "total_registered_voters": total_registered,
        "total_votes_cast": total_votes,
        "voter_turnout_percentage": turnout_pct,
        "results": results,
        "winner": winner if not is_tie else None,
        "is_tie": is_tie,
        "tie_candidates": [r["name"] for r in results[:2]] if is_tie else [],
        "results_integrity_hash": results_hash,
        "blockchain_integrity": "VERIFIED",
    }

    # Save results snapshot
    os.makedirs("data", exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(final_results, f, indent=2)

    return final_results


def get_saved_results() -> dict:
    """Load previously computed results."""
    if not os.path.exists(RESULTS_FILE):
        return {"status": "error", "message": "No results computed yet. Run tally_votes() first."}
    with open(RESULTS_FILE, "r") as f:
        return json.load(f)


def verify_results_integrity() -> dict:
    """Re-verify the results hash hasn't been tampered with."""
    saved = get_saved_results()
    if saved.get("status") == "error":
        return saved

    stored_hash = saved.pop("results_integrity_hash", None)
    results_str = json.dumps(saved["results"], sort_keys=True)
    computed_hash = hashlib.sha256(results_str.encode()).hexdigest()

    intact = hmac_compare(stored_hash, computed_hash)
    return {
        "intact": intact,
        "verdict": "✅ Results file is untampered." if intact else "❌ Results file has been modified!",
    }


def hmac_compare(a: str, b: str) -> bool:
    import hmac
    return hmac.compare_digest(str(a), str(b))


# ─────────────────────────────────────────────
#  REPORTING
# ─────────────────────────────────────────────
def generate_text_report() -> str:
    """Generate a formatted plain-text election result report."""
    results = get_saved_results()
    if results.get("status") == "error":
        return f"ERROR: {results['message']}"

    lines = []
    lines.append("=" * 60)
    lines.append("          SECURE DIGITAL VOTING SYSTEM")
    lines.append("             OFFICIAL ELECTION RESULTS")
    lines.append("=" * 60)
    lines.append(f"Election  : {results['election_title']}")
    lines.append(f"Tallied At: {results['tallied_at']}")
    lines.append(f"Blockchain: {results['blockchain_integrity']}")
    lines.append("-" * 60)
    lines.append(f"Registered Voters : {results['total_registered_voters']}")
    lines.append(f"Votes Cast        : {results['total_votes_cast']}")
    lines.append(f"Voter Turnout     : {results['voter_turnout_percentage']}%")
    lines.append("=" * 60)
    lines.append(f"{'#':<4} {'Candidate':<25} {'Party':<20} {'Votes':>6} {'%':>7}")
    lines.append("-" * 60)

    for i, r in enumerate(results["results"], 1):
        bar = "█" * int(r["percentage"] / 5)
        lines.append(f"{i:<4} {r['name']:<25} {r['party']:<20} {r['votes']:>6} {r['percentage']:>6}%")
        lines.append(f"     {bar}")

    lines.append("=" * 60)
    if results["is_tie"]:
        lines.append(f"⚖️  RESULT: TIE between {' and '.join(results['tie_candidates'])}")
    elif results["winner"]:
        w = results["winner"]
        lines.append(f"🏆 WINNER: {w['name']} ({w['party']}) with {w['votes']} votes ({w['percentage']}%)")
    lines.append("=" * 60)
    lines.append(f"Integrity Hash: {results['results_integrity_hash'][:32]}...")
    lines.append("=" * 60)

    return "\n".join(lines)


def export_results_json(filepath: str = "data/final_results_export.json") -> dict:
    """Export full results to a JSON file."""
    results = get_saved_results()
    if results.get("status") == "error":
        return results
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        json.dump(results, f, indent=2)
    return {"status": "success", "message": f"Results exported to {filepath}"}


def export_results_csv(filepath: str = "data/results_export.csv") -> dict:
    """Export candidate results to CSV."""
    results = get_saved_results()
    if results.get("status") == "error":
        return results

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w") as f:
        f.write("Rank,Candidate,Party,Votes,Percentage\n")
        for i, r in enumerate(results["results"], 1):
            f.write(f"{i},{r['name']},{r['party']},{r['votes']},{r['percentage']}%\n")

    return {"status": "success", "message": f"CSV exported to {filepath}"}


# ─────────────────────────────────────────────
#  STANDALONE TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Module 5: Results & Reporting ===\n")

    results = tally_votes()
    if results["status"] == "success":
        print("\n--- Text Report ---")
        print(generate_text_report())

        print("\n--- JSON Export ---")
        print(export_results_json())
        print(export_results_csv())

        print("\n--- Integrity Verification ---")
        print(verify_results_integrity())
    else:
        print("Error:", results)
