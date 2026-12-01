import unittest

from Tools.cad import read_cadquery_guide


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


if __name__ == "__main__":
    unittest.main()
