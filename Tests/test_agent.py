import json
import unittest
from unittest.mock import Mock, patch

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

    def test_main_cadquery_guide_is_in_system_context(self):
        previous_messages = agent.messages
        previous_system_ready = agent._system_ready
        agent.messages = [{"role": "system", "content": "initial"}]
        agent._system_ready = False
        try:
            with patch.object(agent, "load_modelfile_system", return_value=None):
                agent.ensure_system_prompt()

            self.assertIn(
                "Guide CadQuery pour Jarvis",
                agent.messages[0]["content"],
            )
            self.assertIn(agent.SYSTEM_PROMPT.strip(), agent.messages[0]["content"])
            self.assertFalse(agent._system_ready)
        finally:
            agent.messages = previous_messages
            agent._system_ready = previous_system_ready

    def test_ollama_request_uses_lowercase_tools_field(self):
        class Response:
            ok = True

            def iter_lines(self, decode_unicode=False):
                return iter([json.dumps({
                    "done": True,
                    "message": {"content": "Réponse du modèle"},
                })])

            def close(self):
                pass

        with patch("Core.agent.requests.post", return_value=Response()) as post:
            agent.stream_chat()

        payload = post.call_args.kwargs["json"]
        self.assertIn("tools", payload)
        self.assertNotIn("Tools", payload)
        self.assertIn(
            "plot_function",
            {tool["function"]["name"] for tool in payload["tools"]},
        )
        self.assertEqual(payload["options"]["num_predict"], -1)
        self.assertNotIn("num_ctx", payload["options"])

    def test_stream_chat_concatenates_long_output_and_reports_stop_reason(self):
        expected_content = "Réponse longue. " * 20_000

        class Response:
            ok = True

            def iter_lines(self, decode_unicode=False):
                midpoint = len(expected_content) // 2
                return iter([
                    json.dumps({
                        "message": {"content": expected_content[:midpoint]},
                        "done": False,
                    }),
                    json.dumps({
                        "message": {"content": expected_content[midpoint:]},
                        "done": True,
                        "done_reason": "length",
                    }),
                ])

            def close(self):
                pass

        with patch("Core.agent.requests.post", return_value=Response()):
            result = agent.stream_chat()

        self.assertEqual(result["content"], expected_content)
        self.assertEqual(result["done_reason"], "length")

    def test_length_stop_reason_is_reported_without_changing_response_content(self):
        previous_messages = agent.messages
        agent.messages = [{"role": "system", "content": "system"}]
        events = []
        try:
            with (
                patch.object(agent, "ensure_system_prompt"),
                patch.object(
                    agent,
                    "stream_chat",
                    return_value={
                        "role": "assistant",
                        "content": '{"result": "texte complet"}',
                        "done_reason": "length",
                    },
                ),
            ):
                agent.ask_jarvis(
                    "Retourne du JSON",
                    callbacks={
                        "on_tool": lambda state, name, details: events.append(
                            (state, name, details)
                        )
                    },
                )

            self.assertEqual(
                agent.messages[-1]["content"],
                '{"result": "texte complet"}',
            )
            self.assertEqual(events[0][0:2], (
                "Avertissement",
                "Réponse potentiellement incomplète",
            ))
        finally:
            agent.messages = previous_messages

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
            [call.args[0] if call.args else "" for call in print_output.call_args_list],
            ["\nJARVIS > ", "Réponse du modèle", ""],
        )

    def test_empty_model_response_is_reported_and_timeout_is_disabled_by_default(self):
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

        self.assertIsNone(post.call_args.kwargs["timeout"])

    def test_ollama_timeout_can_be_enabled(self):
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
            patch("Core.agent.requests.post", return_value=Response()) as post,
            patch.object(agent, "OLLAMA_TIMEOUT_ENABLED", True),
        ):
            agent.stream_chat()

        self.assertEqual(post.call_args.kwargs["timeout"], REQUEST_TIMEOUT)

    def test_completed_thinking_only_response_ends_without_ollama_error(self):
        class ThinkingOnlyResponse:
            ok = True

            def iter_lines(self, decode_unicode=False):
                return iter([json.dumps({
                    "done": True,
                    "done_reason": "stop",
                    "eval_count": 80,
                    "message": {"content": "", "thinking": "Le graphique est prêt."},
                })])

            def close(self):
                pass

        tokens = []
        response_starts = []
        with (
            patch("Core.agent.requests.post", return_value=ThinkingOnlyResponse()),
            patch("builtins.print") as print_output,
        ):
            previous_messages = agent.messages
            agent.messages = [
                {"role": "system", "content": "system"},
                {"role": "user", "content": "Trace cette fonction."},
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [{"function": {"name": "plot_function"}}],
                },
                {
                    "role": "tool",
                    "tool_name": "plot_function",
                    "content": json.dumps({"success": True, "result": {"plot": {}}}),
                },
            ]
            try:
                result = agent.stream_chat(
                    on_token=tokens.append,
                    on_response_start=lambda: response_starts.append(True),
                )
            finally:
                agent.messages = previous_messages

        self.assertEqual(result["content"], "Traitement terminé.")
        self.assertEqual(tokens, ["Traitement terminé."])
        self.assertEqual(response_starts, [True])
        self.assertFalse(any(
            "ERREUR" in str(call.args[0]) or "AVERTISSEMENT" in str(call.args[0])
            for call in print_output.call_args_list
        ))

    def test_conversation_history_is_not_trimmed(self):
        previous_messages = agent.messages
        history = [
            {"role": "user", "content": f"message {index}"}
            for index in range(40)
        ]
        try:
            agent.set_conversation_history(history)

            self.assertEqual(len(agent.messages), 41)
            self.assertEqual(agent.messages[1]["content"], "message 0")
            self.assertEqual(agent.messages[-1]["content"], "message 39")
        finally:
            agent.messages = previous_messages

    def test_tool_round_limit_can_be_enabled(self):
        previous_messages = agent.messages
        agent.messages = [{"role": "system", "content": "system"}]
        tool_call = {
            "id": "call-1",
            "function": {"name": "test_tool", "arguments": {}},
        }
        try:
            with (
                patch.object(
                    agent, "stream_chat",
                    return_value={"role": "assistant", "content": "", "tool_calls": [tool_call]},
                ) as stream_chat,
                patch.object(agent, "execute_tool", return_value='{"success": true}'),
                patch.object(agent, "TOOL_ROUND_LIMIT_ENABLED", True),
                patch.object(agent, "MAX_TOOL_ROUNDS", 2),
                patch("builtins.print"),
            ):
                agent.ask_jarvis("test")

            self.assertEqual(stream_chat.call_count, 2)
            self.assertIn("limite de 2 cycles d'outils", agent.messages[-1]["content"])
        finally:
            agent.messages = previous_messages

    def test_tool_round_limit_is_disabled_by_default(self):
        previous_messages = agent.messages
        agent.messages = [{"role": "system", "content": "system"}]
        tool_call = {
            "id": "call-1",
            "function": {"name": "test_tool", "arguments": {}},
        }
        try:
            with (
                patch.object(
                    agent, "stream_chat",
                    side_effect=[
                        {"role": "assistant", "content": "", "tool_calls": [tool_call]},
                        {"role": "assistant", "content": "Terminé"},
                    ],
                ) as stream_chat,
                patch.object(agent, "execute_tool", return_value='{"success": true}'),
                patch.object(agent, "TOOL_ROUND_LIMIT_ENABLED", False),
                patch.object(agent, "MAX_TOOL_ROUNDS", 1),
                patch("builtins.print"),
            ):
                agent.ask_jarvis("test")

            self.assertEqual(stream_chat.call_count, 2)
            self.assertEqual(agent.messages[-1]["content"], "Terminé")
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

    def test_context_length_error_is_reported_without_retry_or_truncation(self):
        previous_messages = agent.messages
        agent.messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "ancienne demande"},
            {"role": "assistant", "content": "ancienne réponse"},
        ]
        response = Mock()
        response.status_code = 400
        response.text = (
            '{"error":"the prompt is longer than the context length currently available"}'
        )
        response.json.return_value = {
            "error": "the prompt is longer than the context length currently available"
        }
        error = agent.requests.exceptions.HTTPError("400 Bad Request")
        error.response = response
        requests_seen = []
        events = []

        def stream_chat(**kwargs):
            requests_seen.append([message.copy() for message in agent.messages])
            raise error

        try:
            with (
                patch.object(agent, "ensure_system_prompt"),
                patch.object(agent, "stream_chat", side_effect=stream_chat),
                patch("builtins.print"),
            ):
                agent.ask_jarvis(
                    "nouvelle demande",
                    callbacks={
                        "on_tool": lambda state, name, details: events.append(
                            (state, name, details)
                        )
                    },
                )

            self.assertEqual(len(requests_seen), 1)
            self.assertIn("ancienne demande", [
                message.get("content") for message in requests_seen[0]
            ])
            self.assertIn("nouvelle demande", [
                message.get("content") for message in requests_seen[0]
            ])
            self.assertIn(
                ("Erreur système", "Contexte Ollama"),
                [(state, name) for state, name, _ in events],
            )
            self.assertIn("Ollama indique", agent.messages[-1]["content"])
            self.assertIn("ancienne demande", [
                message.get("content") for message in agent.messages
            ])
            self.assertTrue(agent._is_context_length_error(
                RuntimeError("Erreur renvoyée par Ollama : context length exceeded")
            ))
        finally:
            agent.messages = previous_messages


if __name__ == "__main__":
    unittest.main()
