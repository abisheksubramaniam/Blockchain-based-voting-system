"""
Flask Web Application for Secure Digital Voting System
Converts the CLI voting system into a modern web-based application
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os

app = Flask(__name__)
app.secret_key = "VOTING_SYSTEM_SECRET_KEY_2024"

# Import all modules
from module1_voter_auth import (
    register_voter, authenticate_voter, check_voter_status, 
    get_all_voters_summary
)
from module2_election_mgmt import (
    create_election, add_candidate, open_election, close_election,
    get_election_status, reset_election
)
from module3_vote_casting import cast_vote, verify_vote
from module4_integrity import run_full_audit, get_audit_log, simulate_tamper_detection
from module5_results import (
    tally_votes, get_saved_results, verify_results_integrity,
    generate_text_report, export_results_json, export_results_csv
)

# Ensure data directory exists
os.makedirs("data", exist_ok=True)


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Landing page with election information"""
    election_status = get_election_status()
    return render_template('index.html', election=election_status)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Voter registration page"""
    if request.method == 'POST':
        data = request.get_json()
        result = register_voter(
            data.get('name'),
            data.get('voter_id'),
            data.get('password')
        )
        return jsonify(result)
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Voter login page"""
    if request.method == 'POST':
        data = request.get_json()
        result = authenticate_voter(
            data.get('voter_id'),
            data.get('password')
        )
        if result.get('status') == 'success':
            session['voter_id'] = result.get('voter_id')
            session['name'] = result.get('name')
            session['has_voted'] = result.get('has_voted')
            session['token'] = result.get('token')
        return jsonify(result)
    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/vote', methods=['GET', 'POST'])
def vote():
    """Voting page - requires login"""
    if 'voter_id' not in session:
        return redirect(url_for('login'))
    
    election_status = get_election_status()
    
    if request.method == 'POST':
        data = request.get_json()
        result = cast_vote(
            session.get('voter_id'),
            data.get('candidate_id'),
            session.get('token')
        )
        if result.get('status') == 'success':
            session['has_voted'] = True
            session['vote_receipt'] = result.get('vote_receipt')
        return jsonify(result)
    
    return render_template('vote.html', 
                          election=election_status,
                          voter_name=session.get('name'),
                          has_voted=session.get('has_voted'))


@app.route('/results')
def results():
    """Results page - shows election results"""
    try:
        saved_results = get_saved_results()
        if saved_results.get('status') == 'error':
            # Try to tally if not available
            election_status = get_election_status()
            if election_status.get('status') == 'closed':
                tally_result = tally_votes()
                if tally_result.get('status') == 'success':
                    saved_results = tally_result
            return render_template('results.html', 
                                  error=saved_results.get('message'),
                                  election=election_status)
        
        # Get audit info
        audit = run_full_audit()
        
        return render_template('results.html',
                              results=saved_results,
                              audit=audit,
                              election=get_election_status())
    except Exception as e:
        return render_template('results.html', 
                              error=str(e),
                              election=get_election_status())


@app.route('/verify', methods=['GET', 'POST'])
def verify():
    """Vote verification page using receipt"""
    if request.method == 'POST':
        data = request.get_json()
        result = verify_vote(data.get('receipt'))
        
        # Get candidate name if verified
        if result.get('status') == 'verified':
            election = get_election_status()
            candidate_id = result.get('candidate_id')
            for candidate in election.get('candidates', []):
                if candidate.get('candidate_id') == candidate_id:
                    result['candidate_name'] = candidate.get('name')
                    result['party'] = candidate.get('party')
                    break
        
        return jsonify(result)
    return render_template('verify.html',
                          receipt=session.get('vote_receipt'))


# ==================== ADMIN ROUTES ====================

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    """Admin dashboard for election management"""
    election = get_election_status()
    voters = get_all_voters_summary()
    audit = run_full_audit()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'create_election':
            result = create_election(
                request.form.get('title'),
                request.form.get('description')
            )
            return render_template('admin.html', 
                                  message=result.get('message'),
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
        
        elif action == 'add_candidate':
            result = add_candidate(
                request.form.get('candidate_name'),
                request.form.get('party'),
                request.form.get('manifesto')
            )
            return render_template('admin.html',
                                  message=result.get('message'),
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
        
        elif action == 'open_election':
            result = open_election()
            return render_template('admin.html',
                                  message=result.get('message'),
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
        
        elif action == 'close_election':
            result = close_election()
            return render_template('admin.html',
                                  message=result.get('message'),
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
        
        elif action == 'reset_election':
            result = reset_election()
            return render_template('admin.html',
                                  message=result.get('message'),
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
        
        elif action == 'tally':
            result = tally_votes()
            return render_template('admin.html',
                                  message=result.get('message') if result.get('status') == 'success' else result.get('message'),
                                  error=result.get('message') if result.get('status') == 'error' else None,
                                  election=get_election_status(),
                                  voters=voters,
                                  audit=audit)
    
    return render_template('admin.html',
                          election=election,
                          voters=voters,
                          audit=audit)


# ==================== API ROUTES ====================

@app.route('/api/election/status')
def api_election_status():
    """API endpoint for election status"""
    return jsonify(get_election_status())


@app.route('/api/voter/status')
def api_voter_status():
    """API endpoint for voter status"""
    if 'voter_id' not in session:
        return jsonify({"status": "error", "message": "Not logged in"})
    
    status = check_voter_status(session.get('voter_id'))
    return jsonify(status)


@app.route('/api/audit')
def api_audit():
    """API endpoint for audit results"""
    return jsonify(run_full_audit())


# ==================== MAIN ====================

if __name__ == '__main__':
    app.run(debug=True, port=5000)
