"""
The messages of a Smarter conversation's thread: the OpenAI chat protocol's own, and Smarter's additions to it.

A thread is mostly OpenAI messages, typed with the openai package's ``...MessageParam`` TypedDicts.
Smarter adds three message types, each typed here as openai types its own:

- :class:`SmarterNoteMessageParam`, role ``smarter``: a note about what the platform did, which
  Smarter Chat displays. A note that its ``smarter_source`` names, e.g. an LLMClient's Interview,
  is displayed in a style of its own.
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

import functools
from typing import Final, Literal, Union, get_args

import typing_extensions
from openai.types.chat import ChatCompletionMessageParam, ChatCompletionToolMessageParam
from typing_extensions import Required, TypedDict

ROLE_KEY: Final = "role"
"""The key of a message's role, in every message type of the OpenAI protocol and of Smarter."""


def require_key(message_type: type, key: str) -> None:
    """
    Check that a message type still has a key, so that a key that openai renames fails on import.

    openai's modules declare their annotations as strings, so Python files every key of its types
    as optional: the key is looked for among all of them.

    :param message_type: A message's TypedDict, e.g. openai's ``ChatCompletionToolMessageParam``.
    :param key: The key, e.g. :data:`ROLE_KEY`.
    :raises ImportError: If the type has no such key.
    """
    keys = message_type.__required_keys__ | message_type.__optional_keys__  # type: ignore[attr-defined]
    if key not in keys:
        raise ImportError(f"openai's {message_type.__name__} no longer has the key {key!r}")


require_key(ChatCompletionToolMessageParam, ROLE_KEY)


SMARTER_SOURCE_KEY: Final = "smarter_source"
"""The key of what wrote a note, in :class:`SmarterNoteMessageParam`."""

SmarterNoteSource = Literal["interview"]
"""
What wrote a note, which Smarter Chat displays in a style of its own:

- ``interview``: the LLMClient's Interview, a survey or a quiz, which says what it asked, what it
  saved as each answer, and which step it chose next.
"""

SMARTER_NOTE_SOURCES: Final = frozenset(get_args(SmarterNoteSource))
"""Every value of a note's ``smarter_source``."""


class SmarterNoteMessageParam(TypedDict, total=False):
    """
    A note about what the platform did, which Smarter Chat displays, and which is never sent to an LLM.

    Its optional ``smarter_source`` says what wrote it, for a note that Smarter Chat displays in a
    style of its own. A note without one is the platform's.
    """

    role: Required[Literal["smarter"]]
    content: Required[str]
    smarter_source: SmarterNoteSource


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


@functools.cache
def message_role(message_type: type) -> str:
    """
    Return the role of a message type, as the ``Literal`` of its ``role`` declares it.

    Works for the openai package's message types and for Smarter's.

    :param message_type: A message's TypedDict, e.g. :class:`SmarterNoteMessageParam` or openai's
        ``ChatCompletionUserMessageParam``.
    :returns: The role, e.g. ``smarter`` or ``user``.
    :raises ValueError: If the type's role is not a ``Literal`` of exactly one role.
    """
    # typing_extensions' get_type_hints removes Required from a key's type on every Python version.
    # typing's leaves it there before Python 3.11. Called through the module, so that pyupgrade
    # doesn't rewrite the import to typing's.
    hints = typing_extensions.get_type_hints(message_type)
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


__all__ = [
    "ROLE_KEY",
    "SMARTER_ERROR_ROLE",
    "SMARTER_NOTE_ROLE",
    "SMARTER_NOTE_SOURCES",
    "SMARTER_ROLES",
    "SMARTER_SOURCE_KEY",
    "SmarterErrorMessageParam",
    "SmarterNoteMessageParam",
    "SmarterNoteSource",
    "SmarterThreadMessage",
    "SmarterToolMessageParam",
    "message_role",
    "require_key",
]
