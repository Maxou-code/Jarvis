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
        self.assertEqual(payload["options"]["num_ctx"], agent.OLLAMA_CONTEXT_LENGTH)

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
            with (
                patch.object(agent, "MAX_HISTORY_MESSAGES", 4),
                patch.object(agent, "HISTORY_LIMIT_ENABLED", True),
            ):
                agent.trim_history()

            self.assertEqual(
                [message["role"] for message in agent.messages],
                ["system", "user", "assistant", "user", "assistant"],
            )
            self.assertEqual(agent.messages[1]["content"], "recent request")
        finally:
            agent.messages = previous_messages

    def test_history_limit_is_disabled_by_default(self):
        previous_messages = agent.messages
        agent.messages = [{"role": "system", "content": "system"}] + [
            {"role": "user", "content": f"message {index}"}
            for index in range(40)
        ]
        try:
            with patch.object(agent, "HISTORY_LIMIT_ENABLED", False):
                agent.trim_history()

            self.assertEqual(len(agent.messages), 41)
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

    def test_context_length_error_increases_context_and_keeps_history(self):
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
        context_lengths = []

        def stream_chat(context_length, **kwargs):
            requests_seen.append([message.copy() for message in agent.messages])
            context_lengths.append(context_length)
            if len(requests_seen) == 1:
                raise error
            return {"role": "assistant", "content": "Réponse"}

        try:
            with (
                patch.object(agent, "ensure_system_prompt"),
                patch.object(agent, "OLLAMA_CONTEXT_LENGTH", 8192),
                patch.object(agent, "OLLAMA_MAX_CONTEXT_LENGTH", 16384),
                patch.object(agent, "stream_chat", side_effect=stream_chat),
                patch("builtins.print"),
            ):
                agent.ask_jarvis("nouvelle demande")

            self.assertEqual(len(requests_seen), 2)
            self.assertEqual(context_lengths, [8192, 16384])
            for request_messages in requests_seen:
                self.assertIn("ancienne demande", [
                    message.get("content") for message in request_messages
                ])
            self.assertIn("nouvelle demande", [
                message.get("content") for message in requests_seen[1]
            ])
            self.assertEqual(agent.messages[-1]["content"], "Réponse")
        finally:
            agent.messages = previous_messages


if __name__ == "__main__":
    unittest.main()
