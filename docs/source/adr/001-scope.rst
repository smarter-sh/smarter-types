ADR-001: Types Shared by the Platform and the SDK, Without a Framework
======================================================================

Status
------
Accepted. Amended to add the chat message types and the openai dependency.

Context
-------
The Smarter platform and the Smarter Python SDK must agree on the same
enumerations: the kinds of manifest, the order in which to apply them, and the
Smarter Journal's things and cli commands. Defined in each, the copies drift:
a kind added to the platform is rejected by the SDK until someone copies it
there. The SDK runs without Django, so whatever both share can't need Django.

The same holds for a conversation's messages. Smarter's chat api returns a
thread of messages in the format of the OpenAI chat completion api, plus a few
message types of Smarter's own: notes and errors that Smarter Chat displays,
and the name of a tool message. The platform typed them in its own code, where
the SDK can't import them.

Decision
--------
smarter-types holds the type definitions that the platform and the SDK share,
and both depend on it.

- **No framework.** No Django, no settings, no database, and nothing here
  uses Pydantic. The runtime dependencies are ``inflection``, and ``openai``
  for the message types.
- **The chat message types are built on the openai package's own.** The OpenAI
  messages are its ``...MessageParam`` TypedDicts, never copies of them, so a
  field or role that openai changes shows up in type checking. Smarter's
  additions (``SmarterNoteMessageParam``, ``SmarterErrorMessageParam``,
  ``SmarterToolMessageParam``, ``SmarterThreadMessage``) are declared in
  ``smarter_types.messages`` as openai declares its own, each role once, as
  the ``Literal`` of its type's ``role``, and the role constants are read from
  those types.
- **``import smarter_types`` loads neither openai nor Pydantic.** The openai
  package loads Pydantic, so ``smarter_types.messages`` is imported by name,
  and is not exported from the package's top level.
- **SAMKinds is the single source of truth for the existence of a kind.**
  Other enumerations derive from it: each kind in ``SmarterJournalThings``
  takes its value from the ``SAMKinds`` member of the same name. A kind's
  place in ``SAMKinds.apply_order()`` is part of its definition.
- **Imports don't change.** The platform and the SDK re-export these classes
  from the modules that defined them before, e.g.
  ``smarter.apps.api.v1.manifests.enum`` and ``smarter.models.kinds``.
- **What belongs here:** enumerations and constants that both sides read,
  helpers that return plain values, such as a tuple of Django model
  ``choices``, and the types of a conversation's messages.
- **What doesn't:** anything that only one side needs (e.g. the web console's
  icon of each kind), and anything that needs Django, Pydantic, settings or a
  database (models, forms, serializers, Pydantic models).

Alternatives Considered
-----------------------
- Keep a copy in each, with a test that compares them. The test finds drift
  only after it happens, and only in the repository that runs it.
- Let the SDK import the platform. The SDK would then install Django.
- Generate the SDK's enumerations from the platform's api contract. That
  covers the kinds' values, but not the methods, such as the apply order.
- Copy the OpenAI message shapes into Pydantic models of Smarter's own, as the
  platform's chat contract does. The copies drift from the openai package,
  silently. Pydantic models built on the openai TypedDicts instead don't
  work: openai declares message content and tool calls as ``Iterable``, which
  Pydantic validates lazily, into an iterator that can be read only once. So
  these are types for type checkers only.

Consequences
------------
- **Positive:**

  - A kind, cli command or journal thing is defined once, and the platform and
    the SDK can't disagree about it.
  - The package is small and fast to test.
  - The platform and a client type a thread's messages with the same types,
    which change with the openai package.

- **Negative:**

  - A new kind takes a release here, then a change of minimum version in the
    platform and the SDK.
  - Removing or renaming a member breaks both, and manifests already written,
    so it needs a major release.
  - Installing the package installs openai and its dependencies, Pydantic
    among them, even for a project that never imports the message types.

Related ADRs
------------
- `Smarter ADR-005: Manifests <https://github.com/smarter-sh/smarter/blob/main/docs/source/adr/005-manifests.rst>`__
- `Smarter ADR-024: Broker Model <https://github.com/smarter-sh/smarter/blob/main/docs/source/adr/024-broker-model.rst>`__
