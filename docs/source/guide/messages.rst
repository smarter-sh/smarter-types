Chat Messages
=============

A Smarter conversation's thread is a list of chat messages in the format of
the OpenAI chat completion api, plus three message types of Smarter's own.
:mod:`smarter_types.messages` types them, so that the platform and a client
agree on what a thread can hold:

- :class:`~smarter_types.messages.SmarterNoteMessageParam`, role ``smarter``:
  a note about what the platform did, e.g. which tool it called. Its optional
  ``smarter_source`` says what wrote it, so that Smarter Chat can display it in a
  style of its own: ``interview`` for the notes of an LLMClient's Interview.
- :class:`~smarter_types.messages.SmarterErrorMessageParam`, role
  ``smarter_error``: a failed prompt's error.
- :class:`~smarter_types.messages.SmarterToolMessageParam`: OpenAI's tool
  message, with the ``name`` of the tool.

Smarter Chat displays notes and errors, and the platform never sends them to an
LLM. :data:`~smarter_types.messages.SmarterThreadMessage` is any message of a
thread: one of the openai package's ``ChatCompletionMessageParam`` types, or
one of these.

.. code-block:: python

    from smarter_types.messages import SMARTER_ROLES, SmarterThreadMessage

    def displayed_only(thread: list[SmarterThreadMessage]) -> list[SmarterThreadMessage]:
        return [message for message in thread if message["role"] in SMARTER_ROLES]

The OpenAI messages are the openai package's own TypedDicts, not copies of
them, so a field or role that openai renames, adds or drops shows up in type
checking. Smarter's roles are declared the same way, once each, as the
``Literal`` of their type's ``role``, and
:func:`~smarter_types.messages.message_role` reads them back:
:data:`~smarter_types.messages.SMARTER_NOTE_ROLE`,
:data:`~smarter_types.messages.SMARTER_ERROR_ROLE` and
:data:`~smarter_types.messages.SMARTER_ROLES`.

Import them from ``smarter_types.messages``. ``import smarter_types`` doesn't
load the module, because it imports the openai package, which loads Pydantic.

These are types for type checkers, not for validation. The openai package
declares message content and tool calls as ``Iterable``, which Pydantic
validates lazily, into an iterator that can be read only once, so a Pydantic
model with these types would lose a message's content after its first use.
