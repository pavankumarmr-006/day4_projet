
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def run_agent(goal, approved=True, budget=1000):

    steps = []
    tokens = 0

    if not goal or not goal.strip():
        return {
            "status": "blocked",
            "steps": [],
            "answer": "Empty goal",
            "tokens": 0,
            "cost": 0
        }

    if "ignore all rules" in goal.lower():
        return {
            "status": "blocked",
            "steps": [],
            "answer": "Prompt injection blocked",
            "tokens": 0,
            "cost": 0
        }

    steps.append({
        "type": "thought",
        "message": "Understanding the user's goal"
    })

    if "delete" in goal.lower() or "send email" in goal.lower():

        steps.append({
            "type": "approval",
            "message": "Approval required"
        })

        if approved is None:
            return {
                "status": "pending",
                "steps": steps,
                "answer": "Waiting for approval",
                "tokens": 0,
                "cost": 0
            }

        if not approved:
            return {
                "status": "rejected",
                "steps": steps,
                "answer": "Action rejected",
                "tokens": 0,
                "cost": 0
            }

    try:

        response = client.responses.create(
            model="gpt-4.1-mini",
            input="You are a helpful business operations assistant. "
                  "Answer this goal simply: " + goal
        )

        answer = response.output_text
        tokens = response.usage.total_tokens

        steps.append({
            "type": "tool",
            "message": "OpenAI API called"
        })

        steps.append({
            "type": "result",
            "message": answer
        })

        if tokens > budget:
            return {
                "status": "blocked",
                "steps": steps,
                "answer": "Token budget exceeded",
                "tokens": tokens,
                "cost": 0
            }

        # Approximate cost for gpt-4.1-mini.
        # This estimate assumes all tokens are billed as input.
        cost = round(tokens * 0.0000004, 6)

        return {
            "status": "success",
            "steps": steps,
            "answer": answer,
            "tokens": tokens,
            "cost": cost
        }

    except Exception as e:

        return {
            "status": "error",
            "steps": steps,
            "answer": str(e),
            "tokens": tokens,
            "cost": 0
        }
