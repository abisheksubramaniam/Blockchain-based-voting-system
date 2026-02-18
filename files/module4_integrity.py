"""
MODULE 4: Integrity Verification & Tamper Detection
Team Member: Person 4
Responsibility: Verifies blockchain integrity, detects tampering, generates audit reports
"""

import hashlib
import json
import os
from datetime import datetime

BLOCKCHAIN_FILE = "data/blockchain.json"
AUDIT_LOG_FILE  = "data/audit_log.json"


# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
def _load_chain() -> list:
    if not os.path.exists(BLOCKCHAIN_FILE):
        return []
    with open(BLOCKCHAIN_FILE, "r") as f:
        return json.load(f).get("chain", [])


def _load_audit_log() -> list:
    if not os.path.exists(AUDIT_LOG_FILE):
        return []
    with open(AUDIT_LOG_FILE, "r") as f:
        return json.load(f)


def _save_audit_log(log: list) -> None:
    os.makedirs("data", exist_ok=True)
    with open(AUDIT_LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)


def _recompute_hash(block: dict) -> str:
    """Recompute hash from block fields (must match Block.compute_hash logic)."""
    block_data = json.dumps({
        "index": block["index"],
        "timestamp": block["timestamp"],
        "voter_id_hash": block["voter_id_hash"],
        "candidate_id": block["candidate_id"],
        "previous_hash": block["previous_hash"],
        "vote_receipt": block["vote_receipt"],
        "nonce": block["nonce"],
    }, sort_keys=True)
    return hashlib.sha256(block_data.encode()).hexdigest()


def _log_audit_event(event_type: str, details: dict) -> None:
    log = _load_audit_log()
    log.append({
        "timestamp": datetime.utcnow().isoformat(),
        "event_type": event_type,
        "details": details,
    })
    _save_audit_log(log)


# ─────────────────────────────────────────────
#  VERIFICATION FUNCTIONS
# ─────────────────────────────────────────────
def verify_block_hash(block: dict) -> bool:
    """Check if a single block's hash is valid."""
    return _recompute_hash(block) == block["hash"]


def verify_chain_links(chain: list) -> list:
    """
    Verify every block links correctly to the previous one.
    Returns list of broken link indices (empty = all good).
    """
    broken_links = []
    for i in range(1, len(chain)):
        if chain[i]["previous_hash"] != chain[i - 1]["hash"]:
            broken_links.append(i)
    return broken_links


def verify_block_hashes(chain: list) -> list:
    """
    Verify each block's stored hash matches its recomputed hash.
    Returns list of tampered block indices.
    """
    tampered = []
    for block in chain:
        if not verify_block_hash(block):
            tampered.append(block["index"])
    return tampered


def detect_duplicate_receipts(chain: list) -> list:
    """Detect any duplicate vote receipts (should never happen)."""
    seen = {}
    duplicates = []
    for block in chain[1:]:   # skip genesis
        receipt = block["vote_receipt"]
        if receipt in seen:
            duplicates.append({"receipt": receipt, "block_indices": [seen[receipt], block["index"]]})
        else:
            seen[receipt] = block["index"]
    return duplicates


def detect_duplicate_voter_hashes(chain: list) -> list:
    """
    Detect if the same anonymized voter hash appears twice.
    (Theoretically possible but indicates a registration bypass.)
    """
    seen = {}
    duplicates = []
    for block in chain[1:]:
        vh = block["voter_id_hash"]
        if vh in seen:
            duplicates.append({"voter_id_hash": vh, "block_indices": [seen[vh], block["index"]]})
        else:
            seen[vh] = block["index"]
    return duplicates


# ─────────────────────────────────────────────
#  FULL AUDIT REPORT
# ─────────────────────────────────────────────
def run_full_audit() -> dict:
    """
    Run a comprehensive integrity audit of the blockchain.
    Called by Module 5 before generating results.
    """
    chain = _load_chain()

    if not chain:
        return {"status": "error", "message": "No blockchain data found."}

    audit_result = {
        "audit_timestamp": datetime.utcnow().isoformat(),
        "total_blocks": len(chain),
        "total_votes": len(chain) - 1,     # Minus genesis
        "passed": True,
        "issues": [],
        "details": {},
    }

    # ── Test 1: Block Hash Integrity ──────────
    tampered_blocks = verify_block_hashes(chain)
    audit_result["details"]["tampered_blocks"] = tampered_blocks
    if tampered_blocks:
        audit_result["passed"] = False
        audit_result["issues"].append(
            f"CRITICAL: {len(tampered_blocks)} block(s) have invalid hashes: {tampered_blocks}"
        )

    # ── Test 2: Chain Link Integrity ──────────
    broken_links = verify_chain_links(chain)
    audit_result["details"]["broken_links"] = broken_links
    if broken_links:
        audit_result["passed"] = False
        audit_result["issues"].append(
            f"CRITICAL: {len(broken_links)} broken chain link(s) at block(s): {broken_links}"
        )

    # ── Test 3: Duplicate Receipts ────────────
    dup_receipts = detect_duplicate_receipts(chain)
    audit_result["details"]["duplicate_receipts"] = dup_receipts
    if dup_receipts:
        audit_result["passed"] = False
        audit_result["issues"].append(f"WARNING: {len(dup_receipts)} duplicate vote receipt(s) found.")

    # ── Test 4: Duplicate Voter Hashes ────────
    dup_voters = detect_duplicate_voter_hashes(chain)
    audit_result["details"]["duplicate_voter_hashes"] = dup_voters
    if dup_voters:
        audit_result["passed"] = False
        audit_result["issues"].append(f"WARNING: {len(dup_voters)} duplicate voter hash(es) found.")

    # ── Test 5: Proof-of-Work Validity ────────
    pow_failures = [b["index"] for b in chain if not b["hash"].startswith("00")]
    audit_result["details"]["pow_failures"] = pow_failures
    if pow_failures:
        audit_result["passed"] = False
        audit_result["issues"].append(f"WARNING: {len(pow_failures)} block(s) failed PoW check.")

    # ── Summary ───────────────────────────────
    audit_result["verdict"] = "✅ BLOCKCHAIN INTEGRITY VERIFIED" if audit_result["passed"] \
        else "❌ BLOCKCHAIN INTEGRITY COMPROMISED"

    _log_audit_event("FULL_AUDIT", {"passed": audit_result["passed"], "issues": audit_result["issues"]})
    return audit_result


def get_audit_log() -> list:
    """Return the full audit event log."""
    return _load_audit_log()


def get_block_detail(block_index: int) -> dict:
    """Inspect a specific block."""
    chain = _load_chain()
    for block in chain:
        if block["index"] == block_index:
            valid = verify_block_hash(block)
            return {"block": block, "hash_valid": valid}
    return {"status": "error", "message": f"Block {block_index} not found."}


def simulate_tamper_detection() -> dict:
    """
    Demo: tamper with a block in memory and show detection.
    Does NOT modify the actual blockchain file.
    """
    chain = _load_chain()
    if len(chain) < 2:
        return {"status": "error", "message": "Need at least 1 vote block to demo tampering."}

    # Tamper with block 1 in memory
    tampered_chain = json.loads(json.dumps(chain))   # deep copy
    original_candidate = tampered_chain[1]["candidate_id"]
    tampered_chain[1]["candidate_id"] = "TAMPERED_CAND"

    tampered_blocks = [b["index"] for b in tampered_chain if _recompute_hash(b) != b["hash"]]
    broken_links = [i for i in range(1, len(tampered_chain))
                    if tampered_chain[i]["previous_hash"] != tampered_chain[i-1]["hash"]]

    return {
        "status": "demo",
        "original_candidate": original_candidate,
        "tampered_candidate": "TAMPERED_CAND",
        "detected_tampered_blocks": tampered_blocks,
        "detected_broken_links": broken_links,
        "message": "Tamper detected immediately — chain is protected!",
    }


# ─────────────────────────────────────────────
#  STANDALONE TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Module 4: Integrity Verification & Tamper Detection ===\n")

    print("Running full audit...")
    audit = run_full_audit()
    print(json.dumps(audit, indent=2))

    print("\nBlock 0 detail:")
    print(json.dumps(get_block_detail(0), indent=2))

    print("\nTamper detection demo:")
    print(json.dumps(simulate_tamper_detection(), indent=2))
