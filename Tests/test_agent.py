import json
import unittest
from unittest.mock import patch

import Core.agent as agent
from config import REQUEST_TIMEOUT


class AgentRequestTests(unittest.TestCase):
    def test_model_response_is_hidden_from_console_by_default(self):
        class Response:
            ok = True

            def iter_lines(self, decode_unicode=False):
                return iter([json.dumps({
                    "done": True,
                    "message": {"content": "Réponse du modèle"},
                })])

            def close(self):
                pass

        with (
            patch("Core.agent.requests.post", return_value=Response()),
            patch("Core.agent.MODEL_OUTPUT_TO_CONSOLE", False),
            patch("builtins.print") as print_output,
        ):
            result = agent.stream_chat()

        self.assertEqual(result["content"], "Réponse du modèle")
        print_output.assert_not_called()

    def test_model_response_can_be_enabled_in_console(self):
        class Response:
            ok = True

            def iter_lines(self, decode_unicode=False):
                return iter([json.dumps({
                    "done": True,
                    "message": {"content": "Réponse du modèle"},
                })])

            def close(self):
                pass

        with (
            patch("Core.agent.requests.post", return_value=Response()),
            patch("Core.agent.MODEL_OUTPUT_TO_CONSOLE", True),
            patch("builtins.print") as print_output,
        ):
            result = agent.stream_chat()

        self.assertEqual(result["content"], "Réponse du modèle")
        self.assertEqual(
            [call.args[0] for call in print_output.call_args_list],
            ["\nJARVIS > ", "Réponse du modèle", ""],
        )

    def test_empty_model_response_is_reported_and_request_has_timeout(self):
        class EmptyResponse:
            ok = True

            def iter_lines(self, decode_unicode=False):
                return iter([json.dumps({
                    "done": True,
                    "done_reason": "stop",
                    "message": {"content": "", "thinking": ""},
                })])

            def close(self):
                pass

        with patch("Core.agent.requests.post", return_value=EmptyResponse()) as post:
            with self.assertRaisesRegex(RuntimeError, "sans fournir de réponse"):
                agent.stream_chat()

        self.assertEqual(post.call_args.kwargs["timeout"], REQUEST_TIMEOUT)

    def test_history_trimming_starts_at_a_user_message(self):
        previous_messages = agent.messages
        agent.messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "old request"},
            {"role": "assistant", "content": "old answer"},
            {"role": "user", "content": "recent request"},
            {"role": "assistant", "content": "recent answer"},
            {"role": "user", "content": "latest request"},
            {"role": "assistant", "content": "latest answer"},
        ]
        try:
            with patch.object(agent, "MAX_HISTORY_MESSAGES", 4):
                agent.trim_history()

            self.assertEqual(
                [message["role"] for message in agent.messages],
                ["system", "user", "assistant", "user", "assistant"],
            )
            self.assertEqual(agent.messages[1]["content"], "recent request")
        finally:
            agent.messages = previous_messages

    def test_recovered_ollama_error_is_not_reported_as_terminal(self):
        previous_messages = agent.messages
        agent.messages = [{"role": "system", "content": "system"}]
        events = []
        try:
            with patch.object(
                agent,
                "stream_chat",
                side_effect=[
                    RuntimeError("temporary failure"),
                    {"role": "assistant", "content": "Done"},
                ],
            ):
                agent.ask_jarvis(
                    "test",
                    callbacks={
                        "on_tool": lambda state, name, details: events.append(
                            (state, name)
                        )
                    },
                )

            self.assertIn(("Nouvelle tentative", "Communication Ollama"), events)
            self.assertNotIn(("Erreur système", "Communication Ollama"), events)
            self.assertEqual(agent.messages[-1]["content"], "Done")
        finally:
            agent.messages = previous_messages


if __name__ == "__main__":
    unittest.main()
