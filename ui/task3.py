import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)
import json

from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.database import setup_database, connect

app = FastAPI()

setup_database()


class Review(BaseModel):
    reviewer: str


# SHOW PENDING ACTIONS

@app.get("/pending")
def get_pending():

    with connect() as db:

        rows = db.execute("""
            SELECT id, run_id, action, action_input, status
            FROM pending_actions
            WHERE status = 'pending'
        """).fetchall()

    return [
        {
            "id": row[0],
            "run_id": row[1],
            "action": row[2],
            "input": json.loads(row[3]),
            "status": row[4]
        }
        for row in rows
    ]


# APPROVE ACTION

@app.post("/approve/{action_id}")
def approve_action(action_id: int, review: Review):

    with connect() as db:

        row = db.execute("""
            SELECT run_id, status
            FROM pending_actions
            WHERE id = ?
        """, (action_id,)).fetchone()

        if not row:
            raise HTTPException(404, "Action not found")

        if row[1] != "pending":
            raise HTTPException(400, "Already reviewed")

        db.execute("""
            UPDATE pending_actions
            SET status = 'approved',
                reviewer = ?,
                reviewed_at = ?
            WHERE id = ?
        """, (
            review.reviewer,
            datetime.now().isoformat(),
            action_id
        ))

        db.execute("""
            INSERT INTO guard_logs
            VALUES (NULL, ?, ?, ?, ?, ?)
        """, (
            row[0],
            "approved",
            "Reviewer approved the action",
            review.reviewer,
            datetime.now().isoformat()
        ))

    return {
        "message": "Action approved",
        "run_id": row[0]
    }


# REJECT ACTION

@app.post("/reject/{action_id}")
def reject_action(action_id: int, review: Review):

    with connect() as db:

        row = db.execute("""
            SELECT run_id, status
            FROM pending_actions
            WHERE id = ?
        """, (action_id,)).fetchone()

        if not row:
            raise HTTPException(404, "Action not found")

        if row[1] != "pending":
            raise HTTPException(400, "Already reviewed")

        db.execute("""
            UPDATE pending_actions
            SET status = 'rejected',
                reviewer = ?,
                reviewed_at = ?
            WHERE id = ?
        """, (
            review.reviewer,
            datetime.now().isoformat(),
            action_id
        ))

        db.execute("""
            INSERT INTO guard_logs
            VALUES (NULL, ?, ?, ?, ?, ?)
        """, (
            row[0],
            "rejected",
            "Reviewer rejected the action",
            review.reviewer,
            datetime.now().isoformat()
        ))

    return {
        "message": "Action rejected. Nothing was sent or changed.",
        "run_id": row[0]
    }


# RESUME AGENT AFTER APPROVAL

@app.post("/resume/{action_id}")
def resume_agent(action_id: int):

    with connect() as db:

        row = db.execute("""
            SELECT run_id, status, full_state
            FROM pending_actions
            WHERE id = ?
        """, (action_id,)).fetchone()

        if not row:
            raise HTTPException(404, "Action not found")

        if row[1] == "pending":
            raise HTTPException(400, "Waiting for approval")

        if row[1] == "rejected":
            return {
                "status": "rejected",
                "message": "The reviewer rejected the action."
            }

        saved_state = json.loads(row[2])

        db.execute("""
            UPDATE agent_runs
            SET status = 'completed'
            WHERE run_id = ?
        """, (row[0],))

    return {
        "status": "completed",
        "run_id": row[0],
        "restored_state": saved_state,
        "message": "Agent resumed from saved state. Mock action completed; no real email or CRM write occurred."
    }


# CREATE A DEMO ACTION FOR TESTING

def create_demo_action():

    with connect() as db:

        cursor = db.execute("""
            INSERT INTO pending_actions
            (run_id, action, action_input, full_state, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "demo-run-001",
            "draft_email",
            json.dumps({
                "to": "sales@example.com",
                "subject": "Sales Report",
                "body": "Please check the report."
            }),
            json.dumps({
                "goal": "Prepare sales email",
                "messages": ["Goal received"],
                "next_step": "Resume after approval"
            }),
            "pending"
        ))

        db.execute("""
            INSERT OR REPLACE INTO agent_runs
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            "demo-run-001",
            "Prepare sales email",
            "paused_for_approval",
            2,
            900,
            datetime.now().isoformat()
        ))

        return cursor.lastrowid


if __name__ == "__main__":

    print("Demo action ID:", create_demo_action())
    print("Start server using uvicorn task3:app --reload")
