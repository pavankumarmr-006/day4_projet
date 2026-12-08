
import unittest

from tools.business_tools import (
    query_sales_db,
    search_knowledge_base,
    draft_email,
    update_crm,
    generate_report,
    fetch_live_data,
    run_tool
)


class TestBusinessTools(unittest.TestCase):

    def test_sales(self):
        result = query_sales_db("North")
        self.assertTrue(len(result) > 0)

    def test_knowledge(self):
        result = search_knowledge_base("leave")
        self.assertIn("12 casual", result)

    def test_email(self):
        result = draft_email(
            "test@example.com",
            "Test",
            "Hello"
        )
        self.assertEqual(result["status"], "draft_created")

    def test_crm(self):
        result = update_crm("ABC", "Call customer")
        self.assertEqual(result["status"], "update_prepared")

    def test_report(self):
        result = generate_report(["Sales: 100"])
        self.assertIn("BUSINESS REPORT", result)

    def test_live_data(self):
        result = fetch_live_data()
        self.assertTrue("INR" in result or "error" in result)

    def test_invalid_tool(self):
        result = run_tool("unknown_tool", {})
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
