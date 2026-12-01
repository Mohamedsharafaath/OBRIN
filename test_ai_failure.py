from unittest.mock import patch
from openai import APIConnectionError

from core.ai_engine import call_openai


print("--- AI/API FAILURE TEST ---")

with patch(
    "core.ai_engine.client.responses.create",
    side_effect=APIConnectionError(
        request=None
    )
):
    result = call_openai("Test API failure")

print("Function returned:", result)

if result is None:
    print("SUCCESS: API failure handled gracefully.")
else:
    print("FAIL: Unexpected response.")