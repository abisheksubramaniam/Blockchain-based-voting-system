"""
MAIN INTEGRATION FILE
Integrates all 5 modules into a complete Secure Digital Voting System.
Run this file to see the full end-to-end demo.

TEAM MODULE MAP:
  Person 1 → module1_voter_auth.py     (Voter Registration & Authentication)
  Person 2 → module2_election_mgmt.py  (Candidate & Election Management)
  Person 3 → module3_vote_casting.py   (Blockchain Vote Casting)
  Person 4 → module4_integrity.py      (Integrity Verification & Tamper Detection)
  Person 5 → module5_results.py        (Results & Reporting)
"""

import json
import os
import shutil

# ── Import all modules ────────────────────────────────────────
from module1_voter_auth   import register_voter, authenticate_voter, get_all_voters_summary
from module2_election_mgmt import (create_election, add_candidate, open_election,
                                   close_election, get_election_status, reset_election)
from module3_vote_casting  import cast_vote, verify_vote, VotingBlockchain
from module4_integrity     import run_full_audit, simulate_tamper_detection
from module5_results       import tally_votes, generate_text_report, export_results_json, export_results_csv


def separator(title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def clean_data() -> None:
    """Remove previous run data for a fresh demo."""
    if os.path.exists("data"):
        shutil.rmtree("data")
    os.makedirs("data", exist_ok=True)
    print("🗑️  Previous data cleared.")


def run_demo():
    print("\n🔐 SECURE DIGITAL VOTING SYSTEM — FULL DEMO\n")
    clean_data()

    # ─────────────────────────────────────────────
    #  PHASE 1: ELECTION SETUP (Module 2)
    # ─────────────────────────────────────────────
    separator("PHASE 1: Election Setup [Module 2]")

    r = create_election("National Election 2024", "Vote for your preferred candidate")
    print("Create election:", r["message"])

    candidates_data = [
        ("Priya Sharma",   "Progressive Party",  "Education & healthcare for all"),
        ("Rahul Verma",    "National Front",      "Economic growth & infrastructure"),
        ("Sunita Rao",     "Green Alliance",      "Sustainability & clean energy"),
    ]
    candidate_ids = {}
    for name, party, manifesto in candidates_data:
        result = add_candidate(name, party, manifesto)
        candidate_ids[name] = result.get("candidate_id")
        print(f"  Added: {name} [{result.get('candidate_id')}]")

    r = open_election()
    print("Open election:", r["message"])

    # ─────────────────────────────────────────────
    #  PHASE 2: VOTER REGISTRATION (Module 1)
    # ─────────────────────────────────────────────
    separator("PHASE 2: Voter Registration [Module 1]")

    voters_data = [
        ("Alice Kumar",  "ALICE01", "password123"),
        ("Bob Singh",    "BOB002",  "securepass9"),
        ("Carol Mehta",  "CAROL03", "myvoicekey1"),
        ("David Rao",    "DAVID04", "davidvotes2"),
        ("Eve Nair",     "EVE005",  "evechoices5"),
    ]
    for name, vid, pwd in voters_data:
        r = register_voter(name, vid, pwd)
        print(f"  Registered: {name} [{vid}] — {r['status']}")

    # ─────────────────────────────────────────────
    #  PHASE 3: AUTHENTICATION & VOTE CASTING (Modules 1 + 3)
    # ─────────────────────────────────────────────
    separator("PHASE 3: Authentication & Vote Casting [Modules 1 + 3]")

    vote_schedule = [
        ("ALICE01", "password123", "Priya Sharma"),
        ("BOB002",  "securepass9", "Rahul Verma"),
        ("CAROL03", "myvoicekey1", "Priya Sharma"),
        ("DAVID04", "davidvotes2", "Sunita Rao"),
        ("EVE005",  "evechoices5", "Rahul Verma"),
    ]

    receipts = {}
    for voter_id, password, candidate_name in vote_schedule:
        # Step 1: Authenticate
        auth = authenticate_voter(voter_id, password)
        if auth["status"] != "success":
            print(f"  ❌ Auth failed for {voter_id}: {auth['message']}")
            continue

        # Step 2: Cast vote
        cid = candidate_ids[candidate_name]
        result = cast_vote(voter_id, cid, auth["token"])
        if result["status"] == "success":
            receipts[voter_id] = result["vote_receipt"]
            print(f"  ✅ {auth['name']} voted for {result['candidate']}")
            print(f"     Receipt: {result['vote_receipt'][:24]}...")
        else:
            print(f"  ❌ Vote failed for {voter_id}: {result['message']}")

    # ─────────────────────────────────────────────
    #  PHASE 4: DOUBLE VOTE PREVENTION TEST (Module 1 + 3)
    # ─────────────────────────────────────────────
    separator("PHASE 4: Double Voting Prevention Test [Modules 1 + 3]")

    auth = authenticate_voter("ALICE01", "password123")
    second_vote = cast_vote("ALICE01", candidate_ids["Rahul Verma"], auth["token"])
    print(f"  Second vote attempt: {second_vote['message']}")
    print(f"  Prevention: {'✅ BLOCKED' if second_vote['status'] == 'error' else '❌ ALLOWED (BUG!)'}")

    # ─────────────────────────────────────────────
    #  PHASE 5: RECEIPT VERIFICATION (Module 3)
    # ─────────────────────────────────────────────
    separator("PHASE 5: Vote Receipt Verification [Module 3]")

    for voter_id, receipt in list(receipts.items())[:2]:
        v = verify_vote(receipt)
        print(f"  {voter_id}: {v['status'].upper()} — {v.get('message', '')}")

    fake_verify = verify_vote("0" * 64)
    print(f"  Fake receipt: {fake_verify['status'].upper()} — {fake_verify['message']}")

    # ─────────────────────────────────────────────
    #  PHASE 6: INTEGRITY AUDIT (Module 4)
    # ─────────────────────────────────────────────
    separator("PHASE 6: Blockchain Integrity Audit [Module 4]")

    audit = run_full_audit()
    print(f"  Audit Result: {audit['verdict']}")
    print(f"  Total Blocks: {audit['total_blocks']} | Votes: {audit['total_votes']}")
    if audit["issues"]:
        for issue in audit["issues"]:
            print(f"  ⚠️  {issue}")
    else:
        print("  No issues found.")

    print("\n  --- Tamper Detection Demo ---")
    tamper_demo = simulate_tamper_detection()
    print(f"  {tamper_demo['message']}")
    print(f"  Detected tampered blocks: {tamper_demo['detected_tampered_blocks']}")

    # ─────────────────────────────────────────────
    #  PHASE 7: CLOSE ELECTION & RESULTS (Modules 2 + 5)
    # ─────────────────────────────────────────────
    separator("PHASE 7: Close Election & Generate Results [Modules 2 + 5]")

    r = close_election()
    print(f"  {r['message']}")

    results = tally_votes()
    if results["status"] == "success":
        print(generate_text_report())

        # Export
        export_results_json()
        export_results_csv()
        print("\n  📁 Results exported to data/final_results_export.json and data/results_export.csv")
    else:
        print(f"  ❌ Tally error: {results['message']}")

    separator("DEMO COMPLETE — ALL 5 MODULES INTEGRATED SUCCESSFULLY ✅")
    print()


if __name__ == "__main__":
    run_demo()
