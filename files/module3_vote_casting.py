"""
MODULE 3: Secure Vote Casting with Blockchain
Team Member: Person 3
Responsibility: Implements the blockchain ledger for tamper-proof vote recording
"""

import hashlib
import json
import os
import time
import hmac
import secrets
from datetime import datetime

BLOCKCHAIN_FILE = "data/blockchain.json"
SECRET_KEY = b"VOTING_SYSTEM_SECRET_2024"


# ─────────────────────────────────────────────
#  BLOCKCHAIN CORE
# ─────────────────────────────────────────────
class Block:
    """A single block in the voting blockchain."""

    def __init__(self, index: int, voter_id_hash: str, candidate_id: str,
                 previous_hash: str, vote_receipt: str):
        self.index = index
        self.timestamp = datetime.utcnow().isoformat()
        self.voter_id_hash = voter_id_hash    # Anonymized: SHA-256 of voter_id + nonce
        self.candidate_id = candidate_id
        self.previous_hash = previous_hash
        self.vote_receipt = vote_receipt       # Unique receipt given to voter
        self.nonce = 0
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        block_data = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "voter_id_hash": self.voter_id_hash,
            "candidate_id": self.candidate_id,
            "previous_hash": self.previous_hash,
            "vote_receipt": self.vote_receipt,
            "nonce": self.nonce,
        }, sort_keys=True)
        return hashlib.sha256(block_data.encode()).hexdigest()

    def mine_block(self, difficulty: int = 2) -> None:
        """Proof-of-Work: find a hash starting with `difficulty` zeros."""
        prefix = "0" * difficulty
        while not self.hash.startswith(prefix):
            self.nonce += 1
            self.hash = self.compute_hash()

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "voter_id_hash": self.voter_id_hash,
            "candidate_id": self.candidate_id,
            "previous_hash": self.previous_hash,
            "vote_receipt": self.vote_receipt,
            "nonce": self.nonce,
            "hash": self.hash,
        }


class VotingBlockchain:
    """Blockchain managing all cast votes."""

    DIFFICULTY = 2

    def __init__(self):
        self.chain = []
        self._load_chain()
        if not self.chain:
            self._create_genesis_block()

    # ── Persistence ───────────────────────────
    def _load_chain(self) -> None:
        os.makedirs("data", exist_ok=True)
        if os.path.exists(BLOCKCHAIN_FILE):
            with open(BLOCKCHAIN_FILE, "r") as f:
                data = json.load(f)
            self.chain = data.get("chain", [])

    def _save_chain(self) -> None:
        os.makedirs("data", exist_ok=True)
        with open(BLOCKCHAIN_FILE, "w") as f:
            json.dump({"chain": self.chain}, f, indent=2)

    # ── Genesis ───────────────────────────────
    def _create_genesis_block(self) -> None:
        genesis = Block(0, "GENESIS", "GENESIS", "0" * 64, "GENESIS_RECEIPT")
        genesis.mine_block(self.DIFFICULTY)
        self.chain.append(genesis.to_dict())
        self._save_chain()

    # ── Chain access ──────────────────────────
    @property
    def last_block(self) -> dict:
        return self.chain[-1]

    def get_chain_length(self) -> int:
        return len(self.chain)

    # ── Integrity ─────────────────────────────
    def is_chain_valid(self) -> bool:
        """Validate every block link and hash in the chain."""
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]

            # Recompute hash
            block_obj = Block(
                curr["index"], curr["voter_id_hash"], curr["candidate_id"],
                curr["previous_hash"], curr["vote_receipt"]
            )
            block_obj.timestamp = curr["timestamp"]
            block_obj.nonce = curr["nonce"]
            if block_obj.compute_hash() != curr["hash"]:
                return False

            # Check chain link
            if curr["previous_hash"] != prev["hash"]:
                return False

        return True

    # ── Vote casting ──────────────────────────
    def add_vote(self, voter_id: str, candidate_id: str) -> dict:
        """
        Add a new vote block. voter_id is anonymized before storing.
        Returns a vote receipt the voter can use to verify their vote later.
        """
        # Anonymize voter identity: SHA-256(voter_id + random_nonce)
        nonce = secrets.token_hex(8)
        voter_id_hash = hashlib.sha256(f"{voter_id}{nonce}".encode()).hexdigest()

        # Generate unique tamper-evident receipt
        receipt_data = f"{voter_id}:{candidate_id}:{time.time()}:{nonce}"
        vote_receipt = hmac.new(SECRET_KEY, receipt_data.encode(), hashlib.sha256).hexdigest()

        # Build and mine new block
        new_block = Block(
            index=len(self.chain),
            voter_id_hash=voter_id_hash,
            candidate_id=candidate_id,
            previous_hash=self.last_block["hash"],
            vote_receipt=vote_receipt,
        )
        new_block.mine_block(self.DIFFICULTY)
        self.chain.append(new_block.to_dict())
        self._save_chain()

        return {
            "status": "success",
            "block_index": new_block.index,
            "vote_receipt": vote_receipt,   # Give this to voter for verification
            "block_hash": new_block.hash,
            "timestamp": new_block.timestamp,
        }

    def verify_receipt(self, vote_receipt: str) -> dict:
        """Check if a vote receipt exists in the blockchain."""
        for block in self.chain[1:]:   # skip genesis
            if block["vote_receipt"] == vote_receipt:
                return {
                    "status": "verified",
                    "message": "Your vote is recorded on the blockchain.",
                    "block_index": block["index"],
                    "candidate_id": block["candidate_id"],
                    "timestamp": block["timestamp"],
                }
        return {"status": "not_found", "message": "Receipt not found in blockchain."}

    def get_vote_tally(self) -> dict:
        """Count votes per candidate (used by Module 5 for results)."""
        tally = {}
        for block in self.chain[1:]:   # skip genesis
            cid = block["candidate_id"]
            tally[cid] = tally.get(cid, 0) + 1
        return tally

    def get_chain_summary(self) -> dict:
        return {
            "total_blocks": len(self.chain),
            "total_votes": len(self.chain) - 1,
            "chain_valid": self.is_chain_valid(),
            "last_block_hash": self.last_block["hash"],
        }


# ─────────────────────────────────────────────
#  PUBLIC CAST-VOTE FUNCTION (used by main.py)
# ─────────────────────────────────────────────
def cast_vote(voter_id: str, candidate_id: str, session_token: str) -> dict:
    """
    Main entry point.
    Integrates Module 1 (auth check) + Module 2 (election check) + blockchain recording.
    """
    from module1_voter_auth import authenticate_voter, mark_voter_as_voted, check_voter_status
    from module2_election_mgmt import get_candidate, is_election_open

    # 1. Check election is open
    if not is_election_open():
        return {"status": "error", "message": "Election is not currently open."}

    # 2. Verify voter hasn't voted
    voter_status = check_voter_status(voter_id)
    if voter_status["status"] == "error":
        return voter_status
    if voter_status["has_voted"]:
        return {"status": "error", "message": "You have already cast your vote."}

    # 3. Validate candidate exists
    candidate_check = get_candidate(candidate_id)
    if candidate_check["status"] == "error":
        return candidate_check

    # 4. Record vote on blockchain
    blockchain = VotingBlockchain()
    result = blockchain.add_vote(voter_id, candidate_id)

    if result["status"] != "success":
        return {"status": "error", "message": "Failed to record vote on blockchain."}

    # 5. Mark voter as having voted (prevent double voting)
    mark_voter_as_voted(voter_id)

    return {
        "status": "success",
        "message": "Your vote has been cast and recorded on the blockchain!",
        "vote_receipt": result["vote_receipt"],
        "block_index": result["block_index"],
        "timestamp": result["timestamp"],
        "candidate": candidate_check["candidate"]["name"],
    }


def verify_vote(vote_receipt: str) -> dict:
    """Public function to verify a vote receipt."""
    blockchain = VotingBlockchain()
    return blockchain.verify_receipt(vote_receipt)


# ─────────────────────────────────────────────
#  STANDALONE TEST
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Module 3: Blockchain Vote Casting ===\n")

    bc = VotingBlockchain()
    print("Chain summary:", bc.get_chain_summary())
    print("Chain valid:", bc.is_chain_valid())

    # Add test votes
    r1 = bc.add_vote("ALICE01", "CAND001")
    print("\nVote 1:", r1)

    r2 = bc.add_vote("BOB002", "CAND002")
    print("Vote 2:", r2)

    # Verify chain integrity
    print("\nChain valid after votes:", bc.is_chain_valid())
    print("Tally:", bc.get_vote_tally())

    # Verify receipt
    print("\nReceipt verification:", bc.verify_receipt(r1["vote_receipt"]))
    print("Fake receipt:", bc.verify_receipt("fakereceipthash123"))
