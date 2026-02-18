# 🔐 Secure Digital Voting System
### Blockchain-Backed, Cryptographically Validated | Python Backend

---

## 🗂️ Project Structure

```
voting_system/
│
├── main.py                    ← Integration entry point (runs all 5 modules)
├── module1_voter_auth.py      ← Person 1: Voter Registration & Authentication
├── module2_election_mgmt.py   ← Person 2: Candidate & Election Management
├── module3_vote_casting.py    ← Person 3: Blockchain Vote Casting
├── module4_integrity.py       ← Person 4: Integrity Verification & Tamper Detection
├── module5_results.py         ← Person 5: Results & Reporting
│
└── data/                      ← Auto-created at runtime
    ├── voters.json            ← Voter registry
    ├── election.json          ← Candidates & election state
    ├── blockchain.json        ← Full vote blockchain
    ├── audit_log.json         ← Integrity audit log
    ├── results.json           ← Computed results snapshot
    ├── final_results_export.json
    └── results_export.csv
```

---

## 👥 Team Module Assignments

| # | Module | File | Responsibility |
|---|--------|------|----------------|
| 1 | Voter Auth | `module1_voter_auth.py` | Registration, password hashing, session tokens |
| 2 | Election Mgmt | `module2_election_mgmt.py` | Candidates, election open/close lifecycle |
| 3 | Vote Casting | `module3_vote_casting.py` | Blockchain ledger, PoW mining, receipts |
| 4 | Integrity | `module4_integrity.py` | Tamper detection, audit reports |
| 5 | Results | `module5_results.py` | Tallying, text/JSON/CSV reports |

---

## 🚀 How to Run

### Prerequisites
```bash
# Python 3.8+ required. No external packages needed — uses stdlib only.
python --version
```

### Run Full Demo
```bash
cd voting_system
python main.py
```

### Run Individual Modules (for testing)
```bash
python module1_voter_auth.py
python module2_election_mgmt.py
python module3_vote_casting.py    # Run module 2 first to set up election
python module4_integrity.py       # Run module 3 first to have votes
python module5_results.py         # Run all above + close election first
```

---

## 🔗 Module Integration Flow

```
ELECTION SETUP
   Module 2 → create_election() → add_candidate() → open_election()

VOTER REGISTRATION
   Module 1 → register_voter(name, voter_id, password)

AUTHENTICATION → VOTE CASTING
   Module 1 → authenticate_voter()  ──→  returns session token
   Module 2 → is_election_open()    ──→  validates election state
   Module 1 → check_voter_status()  ──→  prevents double voting
   Module 3 → cast_vote()           ──→  mines & stores block on chain
   Module 1 → mark_voter_as_voted() ──→  locks voter record

VERIFICATION
   Module 3 → verify_vote(receipt)  ──→  voter confirms their vote

CLOSING & AUDIT
   Module 2 → close_election()
   Module 4 → run_full_audit()      ──→  validates entire blockchain

RESULTS
   Module 5 → tally_votes()         ──→  counts, computes, exports
```

---

## 🔐 Cryptographic Techniques Used

| Technique | Where | Purpose |
|-----------|-------|---------|
| SHA-256 Hashing | All modules | Hash passwords, block hashes |
| HMAC | Module 1, 3 | Session tokens, vote receipts |
| Salt + Hash | Module 1 | Secure password storage |
| Proof-of-Work | Module 3 | Block mining difficulty |
| Chain Linking | Module 3 | Each block stores previous hash |
| Anonymization | Module 3 | Voter ID hashed with nonce |
| Integrity Hash | Module 5 | Results file fingerprint |

---

## 🛡️ Security Features

- **No double voting** — Module 1 locks voter after first cast; Module 3 checks before recording
- **Tamper-proof chain** — Any edit to a block invalidates its hash AND breaks the chain link
- **Voter anonymity** — Voter IDs are never stored in the blockchain, only one-way hashes
- **Vote receipts** — Voters get a unique HMAC receipt to verify their vote was recorded
- **Proof-of-Work** — Each block must be "mined" (hash starts with `00`), making retroactive edits expensive
- **Audit log** — All integrity checks are logged with timestamps

---

## 🔧 How Each Member Develops Independently

### Person 1 (module1_voter_auth.py)
- Focus on `register_voter()`, `authenticate_voter()`, `mark_voter_as_voted()`
- Exports: `voters.json`
- Imports nothing from other modules
- Test with: `python module1_voter_auth.py`

### Person 2 (module2_election_mgmt.py)
- Focus on `create_election()`, `add_candidate()`, `open_election()`, `close_election()`
- Exports: `election.json`
- Imports nothing from other modules
- Test with: `python module2_election_mgmt.py`

### Person 3 (module3_vote_casting.py)
- Focus on `VotingBlockchain` class, `cast_vote()`, `verify_vote()`
- Imports from Module 1 and Module 2 for validation
- Exports: `blockchain.json`
- Test with `cast_vote()` after running modules 1 & 2

### Person 4 (module4_integrity.py)
- Focus on `run_full_audit()`, `simulate_tamper_detection()`, `verify_block_hash()`
- Reads `blockchain.json` (no imports from other modules)
- Test with: `python module4_integrity.py`

### Person 5 (module5_results.py)
- Focus on `tally_votes()`, `generate_text_report()`, `export_results_csv()`
- Imports `run_full_audit` from Module 4
- Reads all data files
- Test after closing election

---

## 📋 Sample Output (Text Report)

```
============================================================
          SECURE DIGITAL VOTING SYSTEM
             OFFICIAL ELECTION RESULTS
============================================================
Election  : National Election 2024
Tallied At: 2024-11-15T10:30:00
Blockchain: VERIFIED
------------------------------------------------------------
Registered Voters : 5
Votes Cast        : 5
Voter Turnout     : 100.0%
============================================================
#    Candidate                Party                Votes      %
------------------------------------------------------------
1    Priya Sharma             Progressive Party        2  40.0%
     ████████
2    Rahul Verma              National Front           2  40.0%
     ████████
3    Sunita Rao               Green Alliance           1  20.0%
     ████
============================================================
🏆 WINNER: ...
============================================================
```

---

## ⚠️ Integration Notes for Team

1. **Shared `data/` directory** — All modules read/write to the same `data/` folder. Keep file paths consistent.
2. **Run order matters** — Module 2 must create election before Module 1 registers voters. Module 3 requires both 1 and 2. Module 5 requires election to be closed.
3. **`SECRET_KEY`** — Module 1 and 3 share the same `SECRET_KEY`. In production, load from an environment variable.
4. **Don't modify data files manually** — Any change will be caught by Module 4's tamper detection.
5. **Testing independently** — Each module has its own `if __name__ == "__main__"` block for isolated testing.
