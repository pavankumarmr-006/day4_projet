
import requests
import os

# TOOL 1: SALES DATABASE

SALES_DATA = [
    {"region": "North", "total": 250000},
    {"region": "South", "total": 310000},
    {"region": "East", "total": 180000},
    {"region": "West", "total": 220000}
]


def query_sales_db(region="all"):
    if os.getenv("DATABASE_URL"):
        try:
            import psycopg2

            db = psycopg2.connect(os.getenv("DATABASE_URL"))
            cursor = db.cursor()

            if region == "all":
                cursor.execute(
                    "SELECT region, SUM(amount) FROM sales GROUP BY region"
                )
            else:
                cursor.execute(
                    "SELECT region, SUM(amount) FROM sales WHERE region = %s GROUP BY region",
                    (region,)
                )

            rows = cursor.fetchall()
            db.close()

            return [
                {"region": row[0], "total": float(row[1])}
                for row in rows
            ]

        except Exception as e:
            return {"error": str(e)}

    if region.lower() == "all":
        return SALES_DATA

    return [
        item for item in SALES_DATA
        if item["region"].lower() == region.lower()
    ]


# TOOL 2: KNOWLEDGE BASE

def search_knowledge_base(query):

    documents = {
        "leave": "Employees receive 12 casual leaves and 15 annual leaves.",
        "remote": "Employees can work remotely 2 days per week with manager approval.",
        "expense": "Expenses must be submitted within 15 days.",
        "security": "Multi-factor authentication is compulsory."
    }

    for key, value in documents.items():
        if key in query.lower():
            return value

    return "No matching information found."


# TOOL 3: DRAFT EMAIL

def draft_email(to, subject, body):

    return {
        "status": "draft_created",
        "to": to,
        "subject": subject,
        "body": body,
        "message": "Mock email only. Approval required."
    }


# TOOL 4: UPDATE CRM

def update_crm(customer, note):

    return {
        "status": "update_prepared",
        "customer": customer,
        "note": note,
        "message": "Mock CRM update. Approval required."
    }


# TOOL 5: GENERATE REPORT

def generate_report(results):

    report = "BUSINESS REPORT\n"

    for result in results:
        report += str(result) + "\n"

    return report


# TOOL 6: LIVE DATA

def fetch_live_data():

    try:
        url = "https://open.er-api.com/v6/latest/USD"

        response = requests.get(url, timeout=10)

        data = response.json()

        return {
            "USD": 1,
            "INR": data["rates"]["INR"]
        }

    except Exception as e:
        return {"error": str(e)}


# TOOL DESCRIPTIONS AND RISK LEVELS

TOOL_INFO = [
    {
        "name": "query_sales_db",
        "description": "Read sales data by region",
        "risk": "Low"
    },
    {
        "name": "search_knowledge_base",
        "description": "Search company policies",
        "risk": "Low"
    },
    {
        "name": "draft_email",
        "description": "Prepare an email draft",
        "risk": "High - Approval required"
    },
    {
        "name": "update_crm",
        "description": "Prepare a CRM update",
        "risk": "High - Approval required"
    },
    {
        "name": "generate_report",
        "description": "Generate a business report",
        "risk": "Low"
    },
    {
        "name": "fetch_live_data",
        "description": "Fetch live USD INR exchange rate",
        "risk": "Low"
    }
]


# JSON SCHEMAS

TOOL_SCHEMAS = {
    "query_sales_db": {
        "type": "object",
        "properties": {
            "region": {
                "type": "string",
                "enum": ["all", "North", "South", "East", "West"]
            }
        },
        "required": ["region"],
        "additionalProperties": False
    },

    "search_knowledge_base": {
        "type": "object",
        "properties": {
            "query": {"type": "string"}
        },
        "required": ["query"],
        "additionalProperties": False
    },

    "draft_email": {
        "type": "object",
        "properties": {
            "to": {"type": "string"},
            "subject": {"type": "string"},
            "body": {"type": "string"}
        },
        "required": ["to", "subject", "body"],
        "additionalProperties": False
    },

    "update_crm": {
        "type": "object",
        "properties": {
            "customer": {"type": "string"},
            "note": {"type": "string"}
        },
        "required": ["customer", "note"],
        "additionalProperties": False
    },

    "generate_report": {
        "type": "object",
        "properties": {
            "results": {
                "type": "array",
                "items": {"type": "string"}
            }
        },
        "required": ["results"],
        "additionalProperties": False
    },

    "fetch_live_data": {
        "type": "object",
        "properties": {},
        "additionalProperties": False
    }
}


# TOOL EXECUTION

def run_tool(name, arguments):

    tools = {
        "query_sales_db": query_sales_db,
        "search_knowledge_base": search_knowledge_base,
        "draft_email": draft_email,
        "update_crm": update_crm,
        "generate_report": generate_report,
        "fetch_live_data": fetch_live_data
    }

    if name not in tools:
        return {"error": "Tool not allowed"}

    return tools[name](**arguments)
