"""Test smarter_types.messages: Smarter's message types, and the roles read from them."""

import subprocess
import sys
from typing import Literal

import pytest
from openai.types.chat import ChatCompletionRole, ChatCompletionUserMessageParam
from typing_extensions import Required, TypedDict

from smarter_types.messages import (
    ROLE_KEY,
    SMARTER_ERROR_ROLE,
    SMARTER_NOTE_ROLE,
    SMARTER_ROLES,
    SmarterErrorMessageParam,
    SmarterNoteMessageParam,
    SmarterThreadMessage,
    SmarterToolMessageParam,
    message_role,
    require_key,
)


def test_smarter_roles():
    """Smarter's roles are read from its message types, and are none of the OpenAI protocol's."""
    assert SMARTER_NOTE_ROLE == "smarter"
    assert SMARTER_ERROR_ROLE == "smarter_error"
    assert SMARTER_ROLES == frozenset(("smarter", "smarter_error"))
    openai_roles = set(ChatCompletionRole.__args__)
    assert not SMARTER_ROLES & openai_roles


def test_message_role_of_an_openai_type():
    """The role of one of the openai package's message types, read the same way."""
    assert message_role(ChatCompletionUserMessageParam) == "user"


def test_message_role_of_a_type_with_several_roles():
    """A type whose role is not a Literal of exactly one role is refused."""

    class TwoRoles(TypedDict):
        role: Required[Literal["a", "b"]]

    with pytest.raises(ValueError, match="TwoRoles"):
        message_role(TwoRoles)


def test_tool_message_has_a_name():
    """A tool message is openai's, plus the optional name of the tool."""
    keys = SmarterToolMessageParam.__required_keys__ | SmarterToolMessageParam.__optional_keys__
    assert {ROLE_KEY, "content", "tool_call_id", "name"} <= keys


def test_messages_of_a_thread():
    """Each of Smarter's message types is a member of a thread."""
    note = SmarterNoteMessageParam(role="smarter", content="Tool called: get_weather")
    error = SmarterErrorMessageParam(role="smarter_error", content="429 error: Rate limit reached.")
    tool = SmarterToolMessageParam(role="tool", content="42", tool_call_id="call_1", name="get_weather")
    thread: list[SmarterThreadMessage] = [note, error, tool]
    displayed_only = [message for message in thread if message[ROLE_KEY] in SMARTER_ROLES]
    assert displayed_only == [note, error]


def test_package_import_does_not_load_openai():
    """The package's top level doesn't import this module, so it loads neither openai nor Pydantic."""
    code = "import sys, smarter_types; print('openai' in sys.modules)"
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert result.stdout.strip() == "False"


def test_require_key():
    """A message type that lacks a key fails as an import would, and one that has it passes."""
    require_key(SmarterToolMessageParam, "name")
    with pytest.raises(ImportError, match="no_such_key"):
        require_key(SmarterToolMessageParam, "no_such_key")


def test_all():
    """__all__ names the module's public api, each name once, and nothing it imports from openai."""
    import smarter_types.messages as messages

    assert sorted(messages.__all__) == [
        "ROLE_KEY",
        "SMARTER_ERROR_ROLE",
        "SMARTER_NOTE_ROLE",
        "SMARTER_ROLES",
        "SmarterErrorMessageParam",
        "SmarterNoteMessageParam",
        "SmarterThreadMessage",
        "SmarterToolMessageParam",
        "message_role",
        "require_key",
    ]
    for name in messages.__all__:
        assert hasattr(messages, name)
