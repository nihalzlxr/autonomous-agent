from groq import Groq

from .config import GROQ_API_KEY, GROQ_MODEL

_client = Groq(api_key=GROQ_API_KEY)


def chat(messages, tools=None, tool_choice=None, json_mode=False):
    """Single choke point for every LLM call the agent makes.

    Kept as one function so retry/fallback logic (or swapping providers)
    only needs to change here, not at every call site.
    """
    kwargs = {"model": GROQ_MODEL, "messages": messages, "temperature": 0.3}
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = tool_choice or "auto"
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    return _client.chat.completions.create(**kwargs)
