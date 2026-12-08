import sys
import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT_DIR)
import json
import re

from fastapi import FastAPI

from app.database import setup_database, connect

app = FastAPI()

setup_database()


# REMOVE SECRETS AND EMAIL ADDRESSES

def safe_audit_text(value):

    value = str(value)

    value = re.sub(
        r"sk-[A-Za-z0-9_-]+",
        "[REDACTED_SECRET]",
        value
    )

    value = re.sub(
        r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
        "[REDACTED_EMAIL]",
        value
    )

    return value


# GET ALL RUNS

@app.get("/runs")
def get_runs():

    with connect() as db:

        rows = db.execute("""
            SELECT run_id, goal, status, steps, tokens, created_at
            FROM agent_runs
        """).fetchall()

    return [
        {
            "run_id": row[0],
            "goal": safe_audit_text(row[1]),
            "status": row[2],
            "steps": row[3],
            "tokens": row[4],
            "created_at": row[5]
        }
        for row in rows
    ]


# GET ONE RUN WITH ITS STEPS

@app.get("/runs/{run_id}")
def get_run(run_id: str):

    with connect() as db:

        run = db.execute("""
            SELECT * FROM agent_runs
            WHERE run_id = ?
        """, (run_id,)).fetchone()

        if not run:
            return {"error": "Run not found"}

        steps = db.execute("""
            SELECT created_at, thought, action,
                   action_input, observation, tokens, status
            FROM agent_steps
            WHERE run_id = ?
        """, (run_id,)).fetchall()

        approvals = db.execute("""
            SELECT decision, reason, reviewer, created_at
            FROM guard_logs
            WHERE run_id = ?
        """, (run_id,)).fetchall()

    return {
        "run": {
            "run_id": run[0],
            "goal": safe_audit_text(run[1]),
            "status": run[2],
            "steps": run[3],
            "tokens": run[4],
            "created_at": run[5]
        },

        "agent_steps": [
            {
                "created_at": row[0],
                "thought": safe_audit_text(row[1]),
                "action": row[2],
                "input": safe_audit_text(row[3]),
                "observation": safe_audit_text(row[4]),
                "tokens": row[5],
                "status": row[6]
            }
            for row in steps
        ],

        "approvals": [
            {
                "decision": row[0],
                "reason": row[1],
                "reviewer": safe_audit_text(row[2]),
                "created_at": row[3]
            }
            for row in approvals
        ]
    }


# EXPORT AUDIT TRAIL AS PDF

def export_pdf(run_id):

    from reportlab.pdfgen import canvas

    data = get_run(run_id)

    filename = run_id + "_report.pdf"

    pdf = canvas.Canvas(filename)

    y = 800

    pdf.drawString(50, y, "BUSINESS AGENT AUDIT REPORT")

    y -= 40

    lines = json.dumps(data, indent=2).splitlines()

    for line in lines:

        if y < 50:
            pdf.showPage()
            y = 800

        pdf.drawString(
            50,
            y,
            safe_audit_text(line)[:100]
        )

        y -= 15

    pdf.save()

    return filename


if __name__ == "__main__":

    print("Audit database ready!")
    print("Start using: uvicorn task4:app --reload")
