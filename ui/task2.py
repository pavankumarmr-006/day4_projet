import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import uuid
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI

from app.database import setup_database, connect
from tools.business_tools import run_tool

load_dotenv()

MAX_STEPS = 6
TOKEN_BUDGET = 7000

GOALS = [
    "Summarise sales by region and draft an email to the sales head",
    "What is our leave policy and today's USD INR rate?",
    "Show sales for North region",
    "Find the remote work policy and generate a report",
    "Get today's USD INR rate and generate a report"
]


# INPUT GUARD

def input_guard(goal):

    if not goal or len(goal) > 500:
        return False

    blocked = ["DROP TABLE", "DELETE FROM", "UPDATE sales"]

    for word in blocked:
        if word.lower() in goal.lower():
            return False

    return True


# OUTPUT GUARD

def output_guard(result):

    text = str(result)

    if len(text) > 5000:
        return text[:5000]

    return text


# OPENAI API

def ask_ai(prompt):

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return "AI summary: " + prompt[:500]

    try:
        client = OpenAI(api_key=api_key)

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
            input=prompt
        )

        return response.output_text

    except Exception as error:
        return "AI API error: " + str(error)


# SIMPLE AGENT PLANNER

def make_plan(goal):

    goal = goal.lower()
    plan = []

    if "sales" in goal:
        region = "North" if "north" in goal else "all"

        plan.append((
            "query_sales_db",
            {"region": region}
        ))

    if "leave" in goal:
        plan.append((
            "search_knowledge_base",
            {"query": "leave"}
        ))

    if "remote" in goal:
        plan.append((
            "search_knowledge_base",
            {"query": "remote"}
        ))

    if "policy" in goal and "leave" not in goal and "remote" not in goal:
        plan.append((
            "search_knowledge_base",
            {"query": "security"}
        ))

    if "rate" in goal or "usd" in goal or "inr" in goal:
        plan.append((
            "fetch_live_data",
            {}
        ))

    if "draft" in goal or "email" in goal:
        plan.append((
            "draft_email",
            {
                "to": "sales-head@example.com",
                "subject": "Sales Report",
                "body": "Please review the latest sales report."
            }
        ))

    if "report" in goal:
        plan.append((
            "generate_report",
            {"results": ["Business report requested"]}
        ))

    if not plan:
        plan.append((
            "search_knowledge_base",
            {"query": goal}
        ))

    return plan


# AGENT CORE

def run_agent(goal):

    setup_database()

    if not input_guard(goal):
        print("Input rejected by guard.")
        return

    run_id = str(uuid.uuid4())[:8]

    plan = make_plan(goal)

    steps = 0
    tokens = 0
    results = []

    status = "success"

    for name, arguments in plan:

        if steps >= MAX_STEPS:
            status = "step_limit"
            break

        if tokens >= TOKEN_BUDGET:
            status = "token_limit"
            break

        steps += 1

        # APPROVAL REQUIRED ACTIONS

        if name in ["draft_email", "update_crm"]:

            observation = {
                "status": "pending_approval",
                "message": "Waiting for human approval"
            }

            state = {
                "goal": goal,
                "steps": steps,
                "tokens": tokens,
                "results": results,
                "next_action": name
            }

            with connect() as db:
                db.execute("""
                    INSERT INTO pending_actions
                    (run_id, action, action_input, full_state, status)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    run_id,
                    name,
                    json.dumps(arguments),
                    json.dumps(state),
                    "pending"
                ))

            status = "paused_for_approval"

        else:

            observation = run_tool(name, arguments)

        observation = output_guard(observation)

        results.append({
            "tool": name,
            "result": observation
        })

        tokens += 500

        # SAVE AGENT STEP

        with connect() as db:

            db.execute("""
                INSERT INTO agent_steps
                (run_id, created_at, thought, action,
                 action_input, observation, tokens, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                datetime.now().isoformat(),
                "Executing business request",
                name,
                json.dumps(arguments),
                str(observation),
                500,
                status
            ))

        if status == "paused_for_approval":
            break

    # AI SUMMARY

    summary = ask_ai(
        "Summarise these business results:\n" +
        json.dumps(results)
    )

    print("\n========================")
    print("GOAL:", goal)
    print("RUN ID:", run_id)
    print("STEPS:", steps)
    print("TOKENS (estimated):", tokens)
    print("STATUS:", status)
    print("RESULTS:", results)
    print("SUMMARY:", summary)
    print("========================")

    with connect() as db:

        db.execute("""
            INSERT OR REPLACE INTO agent_runs
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            run_id,
            goal,
            status,
            steps,
            tokens,
            datetime.now().isoformat()
        ))


if __name__ == "__main__":

    setup_database()

    for goal in GOALS:
        run_agent(goal)
