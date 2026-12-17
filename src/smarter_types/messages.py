"""
The messages of a Smarter conversation's thread: the OpenAI chat protocol's own, and Smarter's additions to it.

A thread is mostly OpenAI messages, typed with the openai package's ``...MessageParam`` TypedDicts.
Smarter adds three message types, each typed here as openai types its own:

- :class:`SmarterNoteMessageParam`, role ``smarter``: a note about what the platform did, which
  Smarter Chat displays.
- :class:`SmarterErrorMessageParam`, role ``smarter_error``: a failed prompt's error, which Smarter
  Chat displays.
- :class:`SmarterToolMessageParam`: a tool message, with the ``name`` of the tool, which Smarter
  Chat displays.

Notes and errors are never sent to an LLM. Each role is declared once, as the ``Literal`` of its
message type's ``role``, as the openai package declares its own roles, and
:data:`SMARTER_NOTE_ROLE` and :data:`SMARTER_ERROR_ROLE` are read from those types.

.. code-block:: python

    from smarter_types.messages import SMARTER_ROLES, SmarterNoteMessageParam, SmarterThreadMessage

    note = SmarterNoteMessageParam(role="smarter", content="Tool called: get_weather")
    thread: list[SmarterThreadMessage] = [note]
    displayed_only = [message for message in thread if message["role"] in SMARTER_ROLES]

The module is not imported by ``import smarter_types``, and is imported by name, as above: it
imports the openai package, which loads Pydantic, and the rest of the package needs neither.

These are types for type checkers. Validating them at runtime with Pydantic is not supported: the
openai package declares message content and tool calls as ``Iterable``, which Pydantic validates
lazily, into an iterator that can be read only once.
"""

from typing import Final, Literal, Union, get_args, get_type_hints

from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolMessageParam
from typing_extensions import Required, TypedDict

ROLE_KEY: Final = "role"
"""The key of a message's role, in every message type of the OpenAI protocol and of Smarter."""

# openai's modules declare their annotations as strings, so Python files every key of its types as
# optional: check the key among all of them.
_TOOL_MESSAGE_KEYS = ChatCompletionToolMessageParam.__required_keys__ | ChatCompletionToolMessageParam.__optional_keys__
if ROLE_KEY not in _TOOL_MESSAGE_KEYS:
    raise ImportError(f"openai's ChatCompletionToolMessageParam no longer has the key {ROLE_KEY!r}")


class SmarterNoteMessageParam(TypedDict, total=False):
    """A note about what the platform did, which Smarter Chat displays, and which is never sent to an LLM."""

    role: Required[Literal["smarter"]]
    content: Required[str]


class SmarterErrorMessageParam(TypedDict, total=False):
    """A failed prompt's error, which Smarter Chat displays, and which is never sent to an LLM."""

    role: Required[Literal["smarter_error"]]
    content: Required[str]


class SmarterToolMessageParam(ChatCompletionToolMessageParam, total=False):
    """A tool message, with the name of the tool, which Smarter Chat displays."""

    name: str


SmarterThreadMessage = Union[
    ChatCompletionMessageParam,
    SmarterToolMessageParam,
    SmarterNoteMessageParam,
    SmarterErrorMessageParam,
]
"""A message of a thread: an OpenAI message, or one of Smarter's own."""


def message_role(message_type: type) -> str:
    """
    Return the role of a message type, as the ``Literal`` of its ``role`` declares it.

    Works for the openai package's message types and for Smarter's.

    :param message_type: A message's TypedDict, e.g. :class:`SmarterNoteMessageParam` or openai's
        ``ChatCompletionUserMessageParam``.
    :returns: The role, e.g. ``smarter`` or ``user``.
    :raises ValueError: If the type's role is not a ``Literal`` of exactly one role.
    """
    hints = get_type_hints(message_type)
    roles = get_args(hints[ROLE_KEY])
    if len(roles) != 1:
        raise ValueError(f"{message_type.__name__}'s role is not a Literal of one role: {roles!r}")
    role: str = roles[0]
    return role


SMARTER_NOTE_ROLE: Final = message_role(SmarterNoteMessageParam)
"""The role of a note, ``smarter``."""

SMARTER_ERROR_ROLE: Final = message_role(SmarterErrorMessageParam)
"""The role of an error, ``smarter_error``."""

SMARTER_ROLES: Final = frozenset((SMARTER_NOTE_ROLE, SMARTER_ERROR_ROLE))
"""Smarter's own roles, which Smarter Chat displays, and which are never sent to an LLM."""
