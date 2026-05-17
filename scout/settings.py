"""
Scout Settings
==============

Environment and runtime objects shared across agents.
"""

import os

from agno.models.openai import OpenAIResponses, OpenAIChat

from db import get_postgres_db

agent_db = get_postgres_db()


def default_model() -> OpenAIResponses:
    """Fresh model instance per agent — avoids shared-state footguns."""
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("base_url")

    kwargs = {}
    if api_key:
        kwargs["api_key"] = api_key
    if base_url:
        kwargs["base_url"] = base_url

    #return OpenAIResponses(id="gpt-5.4", **kwargs)
    return OpenAIChat(id="gpt-5.4", **kwargs)
