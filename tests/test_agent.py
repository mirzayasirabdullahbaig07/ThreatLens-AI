import os, unittest
from unittest.mock import patch, MagicMock
from agents import ai_agent

RESULT = {"host": "a.example", "level": "Low Risk", "score": 0, "findings": [], "reputation": {},
          "limitations": [], "redirects": ["https://a.example/x?token=secret"]}

def reply(message):
    return MagicMock(json=lambda: {"choices": [{"message": message}]})

class AgentTests(unittest.TestCase):
    def test_no_key(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIn("not set", ai_agent.explain(RESULT)[2])

    def test_tool_loop_and_no_query_leak(self):
        call = {"id": "1", "type": "function", "function": {"name": "domain_registration", "arguments": '{"which":"final"}'}}
        with patch.dict(os.environ, {"GROQ_API_KEY": "x"}), \
             patch.object(ai_agent, "domain_registration", return_value="date"), \
             patch.object(ai_agent.requests, "post", side_effect=[reply({"tool_calls": [call]}), reply({"content": "ok"})]) as post:
            text, log, err = ai_agent.explain(RESULT)
        self.assertEqual((text, len(log), err), ("ok", 1, None))
        self.assertNotIn("secret", str(post.call_args))

if __name__ == "__main__":
    unittest.main()
