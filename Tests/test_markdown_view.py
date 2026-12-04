import unittest

from UI.markdown_view import MARKDOWN_CSS, MarkdownWebView, raw_code_block_html


class JsonResponseRenderingTests(unittest.TestCase):
    def test_json_response_is_pretty_printed_as_a_code_block(self):
        rendered = MarkdownWebView._body_html(
            '{"message":"bonjour","items":[1,2]}'
        )

        self.assertIn('data-language="json"', rendered)
        self.assertIn('"message"', rendered)
        self.assertIn('"bonjour"', rendered)
        self.assertIn('"items"', rendered)
        self.assertIn('<span class="w">    </span>', rendered)

    def test_non_json_markdown_keeps_its_original_rendering(self):
        rendered = MarkdownWebView._body_html("**Réponse**")

        self.assertIn("<strong>Réponse</strong>", rendered)
        self.assertNotIn('data-language="json"', rendered)

    def test_json_code_blocks_wrap_long_lines(self):
        self.assertIn(
            '.code-block[data-language="json"] pre {\n'
            '        white-space: pre-wrap;\n'
            '        overflow-wrap: anywhere;',
            MARKDOWN_CSS,
        )

    def test_raw_json_uses_pre_code_without_markdown_rendering(self):
        rendered = raw_code_block_html('{"html":"<b>raw</b>"}', "json")

        self.assertIn('data-language="json"', rendered)
        self.assertIn("<pre><code>", rendered)
        self.assertIn('onclick="copyCode(this)"', rendered)
        self.assertIn('onclick="openCode(this)"', rendered)
        self.assertNotIn("<b>raw</b>", rendered)

    def test_large_code_shows_loading_state_and_is_scrollable(self):
        rendered = raw_code_block_html(language="json", loading=True)

        self.assertIn("Chargement du code...", rendered)
        self.assertIn('onclick="copyCode(this)"', rendered)
        self.assertIn('onclick="openCode(this)"', rendered)
        self.assertIn("max-height: 60vh", MARKDOWN_CSS)
        self.assertIn("overflow-wrap: anywhere", MARKDOWN_CSS)


if __name__ == "__main__":
    unittest.main()
