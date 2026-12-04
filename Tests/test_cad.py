import json
import unittest

from Tools.cad import read_cadquery_guide
from UI.widgets import tool_details_to_plain_text


class CadQueryGuideTests(unittest.TestCase):
    def test_guide_tool_returns_all_docs_cadquery_markdown_files(self):
        guide = read_cadquery_guide()

        for filename in (
            "CADQUERY_GUIDE.md",
            "CADQUERY_OPERATIONS.md",
            "CADQUERY_MECHANICAL.md",
            "CADQUERY_TROUBLESHOOTING.md",
            "CADQUERY_EXAMPLES.md",
            "README.md",
        ):
            with self.subTest(filename=filename):
                self.assertIn(f"# Fichier : {filename}", guide)

        self.assertLess(
            guide.index("# Fichier : CADQUERY_GUIDE.md"),
            guide.index("# Fichier : CADQUERY_OPERATIONS.md"),
        )

    def test_tool_json_is_formatted_as_raw_text(self):
        details = {
            "success": True,
            "tool": "read_cadquery_guide",
            "result": read_cadquery_guide(),
        }

        rendered = tool_details_to_plain_text(details)

        self.assertTrue(rendered.startswith("{\n"))
        self.assertIn('"tool": "read_cadquery_guide"', rendered)
        self.assertIn("# Fichier : CADQUERY_GUIDE.md", rendered)
        self.assertTrue(rendered.endswith("\n}"))
        self.assertEqual(
            tool_details_to_plain_text(json.dumps(details, ensure_ascii=False)),
            rendered,
        )


if __name__ == "__main__":
    unittest.main()
