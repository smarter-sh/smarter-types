"""
The enumeration of every kind, :class:`SAMKinds`.

Python requires all the members of an enumeration to be in one class, so the class is here whole. The tables that its
methods return are in the other modules of this package.
"""

from __future__ import annotations

import functools
import re
from collections.abc import Mapping

import inflection

from smarter_types.enum import SmarterEnumAbstract
from smarter_types.exceptions import SmarterTypesValueError

from .apply_order import apply_order_table
from .apps import SAMApp, apps_table
from .deprecations import SAMDeprecation, deprecations_table
from .links import CONTRACT_URL, DOCS_PAGES, DOCS_SOURCE, DOCS_URL, SUMMARIES
from .plugins import SAMPlugin, SAMPluginClasses, plugins_table
from .references import references_table


class SAMKinds(SmarterEnumAbstract):
    """
    Every Smarter Application Manifest (SAM) kind, as it appears in a manifest's ``kind``.

    Each value is the name of a kind of resource that a manifest declares, and that the platform
    validates, applies and routes to the kind's broker. The members' names are the kinds' names in
    upper snake case. The two exceptions are deprecated: ``Plugin``, which is :attr:`STATIC_PLUGIN`, and
    ``SmarterAuthToken``, which is :attr:`AUTH_TOKEN`. Until they are removed, the kinds that replace them,
    ``StaticPlugin`` and ``AuthToken``, have the members :attr:`STATIC_PLUGIN_V2` and :attr:`AUTH_TOKEN_V2`.

    .. code-block:: python

        from smarter_types import SAMKinds

        SAMKinds.LLM_CLIENT.value  # "LLMClient"
        SAMKinds("Secret") is SAMKinds.SECRET  # True
        SAMKinds.str_to_kind("sqlplugin")  # "SqlPlugin"

    **This enumeration is an index, not the documentation.** Each member below summarizes a kind that
    has many more capabilities, settings and limits than its summary says. Whoever designs an application
    with these kinds, a person or an AI agent, should choose the candidates here, then read each one's
    documentation page, JSON Schema and example manifest before writing a manifest. Don't infer a
    manifest's fields from a summary.

    **Where to read on.** Each member's docstring ends with the same five labels:

    - **Docs**: the kind's page on https://docs.smarter.sh/. Kinds of one family may share a page. Each page
      is also served as plain reStructuredText, which is much shorter than its html: replace
      ``https://docs.smarter.sh/`` with ``https://docs.smarter.sh/_sources/``, and ``.html`` with ``.rst.txt``.
    - **App**: the Python package that implements the kind, in the platform's repository. A module
      ``smarter.apps.<group>.<app>`` is the folder ``smarter/smarter/apps/<group>/<app>`` of
      https://github.com/smarter-sh/smarter. In it, ``manifest/models/`` has the Pydantic models of the
      manifest, ``manifest/brokers/`` the broker, and ``models`` the Django models. These modules are the
      platform's, which runs in the ``smarter-api`` container. They are not in the Python SDK, whose PyPI name
      is also ``smarter-api``.
    - **Broker**: the class that applies, describes and deletes the kind's resources.
    - **Refers to**: the other kinds of resource that the kind's manifests can point to, by writing a resource's name
      in a field of ``spec``. For example, an ApiPlugin's ``spec.connection`` is the name of an ApiConnection, so an
      ApiPlugin refers to an ApiConnection. :attr:`references` gives these in code, with the fields.
    - **Referred to by**: the reverse, which is the kinds whose manifests can point to this kind.
      :attr:`referenced_by` gives these in code. A Budget can refer to nearly every kind, so it is left out, except
      where it is the only one.

    Two files of the platform's repository define every kind's manifest exactly, and are kept valid by its
    tests: ``<kind>.schema.json``, its JSON Schema, whose descriptions explain each field, and
    ``<kind>.example.json``, a complete manifest. Both are named after the member's value, e.g.
    ``SqlPlugin.schema.json``, in the folder below.

    The three links are in code too, as :attr:`docs_url`, :attr:`schema_url` and :attr:`example_url`:

    .. code-block:: python

        SAMKinds.SECRET.docs_url  # "https://docs.smarter.sh/smarter-resources/smarter-secret.html"
        SAMKinds("SqlPlugin").schema_url  # "https://raw.githubusercontent.com/.../sam/SqlPlugin.schema.json"

    The folder of the schemas and examples:

    .. code-block:: text

        https://raw.githubusercontent.com/smarter-sh/smarter/main/smarter/smarter/apps/backoffice/api/v1/contract/sam/

    More to read, for the design of a whole application:

    - https://docs.smarter.sh/smarter-resources.html: every kind, grouped as the source code is.
    - https://docs.smarter.sh/smarter-framework/smarter-manifests.html: what all manifests have in common,
      e.g. ``metadata``, ``status``, and ``spec.sharing``, which shares a resource with its owner's account.
    - https://docs.smarter.sh/smarter-framework/smarter-manifests/example-manifests.html: a repository of
      working manifests.
    - https://docs.smarter.sh/smarter-framework/smarter-manifests/stackademy.html: a complete example project.
    - https://docs.smarter.sh/llms.txt: the documentation's index for AI agents.

    **Which kind does what:**

    - Give people an AI application to talk to: :attr:`LLM_CLIENT`. Nearly every application starts here.
    - Lead a conversation through fixed steps, e.g. a quiz, a booking or an order: :attr:`INTERVIEW`, and
      :attr:`CATALOG` for what an order sells.
    - Coordinate several LLMClients: :attr:`ORCHESTRATOR`.
    - Give the LLM facts: :attr:`STATIC_PLUGIN_V2` for a few, :attr:`SQL_PLUGIN` for a database's,
      :attr:`API_PLUGIN` for a web api's, :attr:`VECTORSEARCH` and :attr:`VECTORSTORE` for those in documents,
      and :attr:`WEBSEARCH_PLUGIN` for the web's.
    - Give the LLM instructions for a task: :attr:`SKILL_PLUGIN`. Give it an MCP server's tools:
      :attr:`MCP_CLIENT`.
    - Show files or images: :attr:`FILE_LIBRARY_PLUGIN`, :attr:`IMAGE_SEARCH_PLUGIN`.
    - Keep an application's own data: :attr:`DATABASE` for records, :attr:`FILE_STORE` for text files.
    - Reach a system that exists already: :attr:`SQL_CONNECTION`, :attr:`API_CONNECTION`, with their
      credentials in a :attr:`SECRET`.
    - Control what goes in and out, and what it costs: :attr:`GUARDRAIL`, :attr:`BUDGET`, :attr:`PROXY`,
      :attr:`AUTH_TOKEN_V2`.
    - Choose where models run: :attr:`PROVIDER`, :attr:`LLM_HOST`, :attr:`LLM_HOST_COMPUTE`.

    **Not everything is a kind.** Some capabilities have no manifest of their own, and are settings of an
    LLMClient's manifest: Extensions, which are tools written in Python
    (https://docs.smarter.sh/smarter-framework/smarter-extensions.html), actions such as sending an email,
    images and speech, memory, visitors' profiles, A/B tests, tool approvals, and asking other LLMClients.

    A new kind is added here first, with a deliberate place in :meth:`apply_order`, and the tests fail
    until it has one, and until its docstring has its breadcrumbs.
    """

    # plugins
    STATIC_PLUGIN_V2 = "StaticPlugin"
    """A tool that gives the LLM facts that are written in the manifest itself.

    The simplest kind of plugin: it needs no Connection, no credentials and no code. ``spec.data.staticData`` is
    any JSON object, e.g. a company's contact details, opening hours or refund policy, and the LLM reads it when it
    calls the tool. Use it for a small set of facts that rarely change. For more, use a :attr:`SQL_PLUGIN`, an
    :attr:`API_PLUGIN` or a :attr:`VECTORSEARCH`.

    Every kind of plugin shares ``spec.selector`` and ``spec.prompt``. The selector's ``directive`` says when the
    tool is offered to the LLM: ``always``, or when a message matches one of its ``searchTerms`` (``search_terms``). The
    prompt adds a system role, and a model's settings.

    It replaces the kind ``Plugin``, :attr:`STATIC_PLUGIN`, whose member it takes over when that kind is removed.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/static.html, and for plugins in general,
      https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.static_plugin.SAMStaticPluginBroker``
    - **Refers to:** Provider
    - **Referred to by:** LLMClient, Catalog
    """

    STATIC_PLUGIN = "Plugin"
    """The former name of the kind StaticPlugin.

    .. deprecated:: 0.14.0
        Deprecated on 2027-01-01. Maintenance of this kind stops on that date, and it is planned to be removed on
        2028-01-01. Use ``StaticPlugin``, :attr:`STATIC_PLUGIN_V2`, instead.

    Both kinds declare the same resource, with the same manifest except for its ``kind``. A plugin that was applied as
    a ``Plugin`` is described, listed and deleted as a ``StaticPlugin``, and the reverse.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/static.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.plugin.SAMPluginBroker``
    - **Refers to:** Provider
    - **Referred to by:** LLMClient, Catalog
    """

    API_PLUGIN = "ApiPlugin"
    """A tool that calls a web api, through an ApiConnection, and gives the LLM its response.

    The manifest declares one request in ``spec.apiData``: its ``endpoint``, ``method``, ``urlParams``, ``headers`` and
    ``body``, and the ``parameters`` whose values the LLM chooses, each with a name, a type and a description. The
    ApiConnection that ``spec.connection`` names holds the api's root url and its credentials, which the LLM never
    sees. Use it to look something up in, or send something to, a system with a REST api, without writing code. For a
    server that speaks the Model Context Protocol, use an :attr:`MCP_CLIENT`.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/api.html, and for plugins in general,
      https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.api_plugin.SAMApiPluginBroker``
    - **Refers to:** ApiConnection, Provider
    - **Referred to by:** LLMClient, Catalog
    """

    SKILL_PLUGIN = "SkillPlugin"
    """A tool that gives the LLM an Agent Skill: instructions for a task, which it loads when it needs them.

    ``spec.skillData`` has the skill in Anthropic's open format (https://agentskills.io/specification): either the
    text of a ``SKILL.md`` file in ``skill``, with its bundled files in ``resources``, or the skill's remote location in
    ``source``. Use it to teach an LLMClient how to do something, e.g. a procedure or a house style, without making its
    system prompt longer for every message.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/skill.html, and for plugins in general,
      https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.skill_plugin.SAMSkillPluginBroker``
    - **Refers to:** Provider
    - **Referred to by:** LLMClient, Catalog
    """

    SQL_PLUGIN = "SqlPlugin"
    """A tool that queries a database, or changes its data, through a SqlConnection.

    The manifest declares one parameterized SQL statement, ``spec.sqlData.sqlQuery``, and describes its parameters in
    plain words. The LLM never sees the statement: it chooses the parameters' values, which reach the database as
    escaped literals. A plugin only reads unless ``access: write`` is set. Its statement is then one ``INSERT``,
    ``UPDATE``, ``DELETE`` or ``REPLACE``, and the LLMClient can require that a person approves each call. An
    application that reads and writes has a plugin for each statement. ``{smarter_user_id}`` in the statement is the
    signed-in user of the chat, whom Smarter fills in and the LLM can't change, so that people see only their own rows.

    ``spec.connection`` names either a SqlConnection to a database that exists already, or the one that a
    :attr:`DATABASE` creates, which has the Database's own name.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/sql.html, and for plugins in general,
      https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.sql_plugin.SAMSqlPluginBroker``
    - **Refers to:** SqlConnection, Database, Provider
    - **Referred to by:** LLMClient, Catalog
    """

    WEBSEARCH_PLUGIN = "WebsearchPlugin"
    """A tool that searches the web and reads web pages, and gives the LLM their text with its sources.

    ``spec.websearchData`` turns on ``search``, which needs a web search api's key, and ``fetch``, which reads a page by
    its url. ``allowedDomains`` and ``blockedDomains`` limit where it may look, and ``cacheTtl`` how long results are
    kept. Use it for current or public information that the model doesn't know. For your own documents, use a
    :attr:`VECTORSEARCH`.

    Experimental.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/websearch.html, and for plugins in general,
      https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.websearch_plugin.SAMWebsearchPluginBroker``
    - **Refers to:** Secret, Provider
    - **Referred to by:** LLMClient, Catalog
    """

    IMAGE_SEARCH_PLUGIN = "ImageSearchPlugin"
    """A tool that searches the web for images, and gives the LLM their urls to show in the chat.

    It uses the Brave Image Search API, whose key is in the Secret that ``apiKey`` names. ``spec.imageSearchData``
    tailors it to a purpose, such as child-friendly pictures or technical diagrams: ``queryTerms`` are added to every
    search, and ``filters`` keep only some file types, sizes and domains. Each url is checked before it is returned,
    by default, so that the chat shows no broken images. It finds images that exist. Drawing new ones is the
    LLMClient's ``media`` setting, and showing your own is a :attr:`FILE_LIBRARY_PLUGIN`.

    Experimental.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/image-search.html, and for plugins in
      general, https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.image_search_plugin.SAMImageSearchPluginBroker``
    - **Refers to:** Secret, Provider
    - **Referred to by:** LLMClient, Catalog
    """

    FILE_LIBRARY_PLUGIN = "FileLibraryPlugin"
    """A tool that finds files, such as images, slides or documents, and shows or links them in the chat.

    ``spec.fileLibraryData.source`` says where the files are: your own Amazon S3 bucket, a folder of a cloud drive such
    as Dropbox, OneDrive or Google Drive, the platform's own bucket, or a :attr:`FILE_STORE`. Smarter never keeps a copy
    of files in your own storage, and its links expire. ``filters`` and ``selection`` choose among the files, e.g. the
    newest, or those shown least often.

    With a FileStore, ``access`` also lets a plugin ``write`` or ``delete`` text files. Each plugin does one of these,
    so an application that reads, writes and deletes has three. The tool finds files by their names and folders. To
    answer from the text inside documents, use a :attr:`VECTORSEARCH`.

    - **Docs:** https://docs.smarter.sh/smarter-resources/llmtool/plugin/file-library.html, and for plugins in
      general, https://docs.smarter.sh/smarter-resources/smarter-llmtool.html
    - **App:** ``smarter.apps.backoffice.llmtool``
    - **Broker:** ``smarter.apps.backoffice.llmtool.manifest.brokers.file_library_plugin.SAMFileLibraryPluginBroker``
    - **Refers to:** FileStore, Secret, Provider
    - **Referred to by:** LLMClient, Catalog
    """

    # connections
    API_CONNECTION = "ApiConnection"
    """How to reach a web api: its root url, its credentials, and any network proxy.

    A Connection separates how to reach a system from what to do with it, so that several resources share one, and its
    credentials change in one place. ``apiKey`` and ``proxyPassword`` are the names of Secrets, never the values. It
    does nothing by itself: an :attr:`API_PLUGIN` calls the api through it, and a managed :attr:`VECTORSTORE` reaches
    its service with one.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-connection.html
    - **App:** ``smarter.apps.backoffice.connection``
    - **Broker:** ``smarter.apps.backoffice.connection.manifest.brokers.api_connection.SAMApiConnectionBroker``
    - **Refers to:** Secret
    - **Referred to by:** ApiPlugin, Vectorstore
    """

    SQL_CONNECTION = "SqlConnection"
    """How to reach a SQL database that exists already: its engine, address, login and pool.

    ``password`` and ``proxyPassword`` are the names of Secrets, never the values. The connection can use TLS, or an SSH
    tunnel. Its login sets the outer limit of what every :attr:`SQL_PLUGIN` that uses it can do, so give it one that
    reaches only the tables that the application needs. If the application has no database yet, declare a
    :attr:`DATABASE`, which creates its own SqlConnection.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-connection.html
    - **App:** ``smarter.apps.backoffice.connection``
    - **Broker:** ``smarter.apps.backoffice.connection.manifest.brokers.sql_connection.SAMSqlConnectionBroker``
    - **Refers to:** Secret
    - **Referred to by:** SqlPlugin
    """

    # storage
    DATABASE = "Database"
    """A MariaDB database that the platform creates, backs up and keeps for one application.

    Use it when an application must remember records, such as appointments or orders, that have no other home. For data
    that is already in a database, use a :attr:`SQL_CONNECTION`. ``spec.config.limitMb`` limits its size. ``lifecycle``,
    which is required, says when its data is deleted: after a time without use, on a date, or never.

    Applying it also creates a SqlConnection of the same name, for the application's SqlPlugins, and two logins: the
    owner's, which may do anything in the database, and the application's, which may change rows but never tables. The
    manifest doesn't declare tables. App Builder's approved SQL scripts create them, or the owner does. Rules that must
    always hold, e.g. that no two appointments overlap, belong in the tables' constraints.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-database.html
    - **App:** ``smarter.apps.backoffice.storage``
    - **Broker:** ``smarter.apps.backoffice.storage.manifest.brokers.database.SAMDatabaseBroker``
    - **Refers to:** nothing
    - **Referred to by:** SqlPlugin
    """

    FILE_STORE = "FileStore"
    """A private folder that the platform creates and keeps for the text files that an application makes.

    Use it for notes, filled-in forms and reports. It needs no cloud account. ``spec.config.limitMb`` limits its size,
    and ``lifecycle``, which is required, says when its files are deleted, as a :attr:`DATABASE`'s does. An LLMClient
    uses it through FileLibraryPlugins, each of which finds, saves or deletes files. Records with fields belong in a
    Database, and files that you already keep elsewhere can stay there: a :attr:`FILE_LIBRARY_PLUGIN` reads them in
    place.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-file-store.html
    - **App:** ``smarter.apps.backoffice.storage``
    - **Broker:** ``smarter.apps.backoffice.storage.manifest.brokers.file_store.SAMFileStoreBroker``
    - **Refers to:** nothing
    - **Referred to by:** FileLibraryPlugin
    """

    # account resources
    ACCOUNT = "Account"
    """An organization, or a part of one, such as a company, a department or a course: the owner of its resources.

    Every other resource belongs to a user of an account. Accounts form a tree, in which ``spec.config.parent`` is the
    number of the account above. ``shareScope`` and ``useSharedResources`` say how far across the tree resources are
    shared. An application rarely declares one: its resources belong to the account of whoever applies them.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-account.html
    - **App:** ``smarter.apps.core.identity``, with its Django models in ``smarter.apps.core.account``
    - **Broker:** ``smarter.apps.core.identity.manifest.brokers.account.SAMAccountBroker``
    - **Refers to:** other Accounts
    - **Referred to by:** other Accounts, User, LLMClient, Orchestrator
    """

    AUTH_TOKEN_V2 = "AuthToken"
    """A Smarter api key, with which a program calls the Smarter API, an LLMClient or a Proxy.

    Each key belongs to a user, and is governed on its own: it can be scoped to one resource, limited to some networks,
    given a :attr:`BUDGET`, made to expire, and revoked. Smarter keeps only a digest, and shows the key once, when it is
    issued. An LLMClient that names one in ``spec.apiKey`` requires it from its callers, and is public without one. This
    is not an LLM provider's key, which is a :attr:`SECRET`.

    It replaces the kind ``SmarterAuthToken``, :attr:`AUTH_TOKEN`, whose member it takes over when that kind is removed.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-authtoken.html
    - **App:** ``smarter.apps.core.drf``
    - **Broker:** ``smarter.apps.core.drf.manifest.brokers.auth_token.SAMAuthTokenBroker``
    - **Refers to:** User
    - **Referred to by:** LLMClient
    """

    AUTH_TOKEN = "SmarterAuthToken"
    """The former name of the kind AuthToken.

    .. deprecated:: 0.14.0
        Deprecated on 2027-01-01. Maintenance of this kind stops on that date, and it is planned to be removed on
        2028-01-01. Use ``AuthToken``, :attr:`AUTH_TOKEN_V2`, instead.

    Both kinds declare the same resource, with the same manifest except for its ``kind``. Existing api keys work as
    before, and are described, listed and revoked under either name.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-authtoken.html
    - **App:** ``smarter.apps.core.drf``
    - **Broker:** ``smarter.apps.core.drf.manifest.brokers.smarter_auth_token.SAMSmarterAuthTokenBroker``
    - **Refers to:** User
    - **Referred to by:** LLMClient
    """

    BUDGET = "Budget"
    """Spending limits, in US dollars or tokens, that the platform enforces on the resources that it lists.

    ``spec.config`` sets a limit per hour, day, week or month, a total, or both. ``spec.resources`` lists what it
    applies to, by kind and name: users, accounts, LLMClients, Providers, Proxies, plugins, api keys and more. At a
    limit, the platform refuses requests until the period renews or the budget is raised, or only warns, as ``action``
    says. Several budgets can apply to one prompt. Only superusers manage Budgets.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-budget.html
    - **App:** ``smarter.apps.core.identity``, with its Django models in ``smarter.apps.core.account``
    - **Broker:** ``smarter.apps.core.identity.manifest.brokers.budget.SAMBudgetBroker``
    - **Refers to:** nearly every kind, so it is applied last
    - **Referred to by:** nothing
    """

    USER = "User"
    """A person who signs in to the platform, a member of one or more accounts.

    ``spec.accounts`` lists the accounts, and which of them the user administers. ``spec.config.passwordSecret`` names a
    Secret whose value becomes their password. An application rarely declares one. The people who chat with a deployed
    LLMClient don't need to be Users: see the ``authentication`` setting of an :attr:`LLM_CLIENT`.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-account.html
    - **App:** ``smarter.apps.core.identity``, with its Django models in ``smarter.apps.core.account``
    - **Broker:** ``smarter.apps.core.identity.manifest.brokers.user.SAMUserBroker``
    - **Refers to:** Account, Secret
    - **Referred to by:** AuthToken, SmarterAuthToken, LLMClient
    """

    SECRET = "Secret"
    """A credential, such as a password or an api key, that is stored encrypted, and that other resources name.

    A manifest that needs a credential has the name of a Secret, never the value, so it can be kept in version control
    and shared. The Secret's own manifest is the exception: it holds the value, in ``spec.config.value``, so never
    commit one with a real value. A Secret can have an expiration date. Unlike other built-in resources, the
    platform's own Secrets can't be read by other accounts.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-secret.html
    - **App:** ``smarter.apps.core.secret``
    - **Broker:** ``smarter.apps.core.secret.manifest.brokers.secret.SAMSecretBroker``
    - **Refers to:** nothing
    - **Referred to by:** WebsearchPlugin, ImageSearchPlugin, FileLibraryPlugin, ApiConnection, SqlConnection, User,
      LLMClient, LLMHost, MCPClient, Provider, Proxy, Vectorsearch
    """

    GUARDRAIL = "Guardrail"
    """A rule that inspects the text between people, an LLM and its tools, and acts on what it finds.

    ``stage`` says what it inspects: a person's message, the LLM's reply, a tool's result, the arguments of a tool
    call, or an MCP server's tool definitions. ``strategy`` says how: ``regex``, ``keyword`` and ``detector`` run
    locally and fast, and ``semantic``, ``moderation`` and ``llm_judge`` call a Provider. ``action`` says what
    happens: ``log``, ``flag``, ``redact``, ``transform``, ``block`` or ``escalate``. Typical uses are personal data,
    leaked secrets, prompt injection, unsafe content and off-topic requests.

    Smarter enforces it outside the model, so it holds where an instruction in a system prompt might not. Several run in
    order of ``priority``, and every intervention is recorded. The platform has built-in Guardrails to use by name.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-guardrail.html
    - **App:** ``smarter.apps.backoffice.guardrail``
    - **Broker:** ``smarter.apps.backoffice.guardrail.manifest.brokers.guardrail.SAMGuardrailBroker``
    - **Refers to:** Provider
    - **Referred to by:** LLMClient, Proxy
    """

    # prompt resources
    PROMPT = "Prompt"
    """A chat session: one conversation with an LLMClient, and its history.

    Smarter creates it when somebody chats, so an application never declares one: its manifest's fields are read only.
    Describe one to see which LLMClient it was with, and where it started. The same app keeps each conversation's
    messages and tool calls, for 90 days by default, and answers the chat api's requests. The word also means a message
    to an LLM, and the instructions in ``spec.config.prompt`` of an :attr:`LLM_CLIENT`: neither is this kind.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-prompt.html
    - **App:** ``smarter.apps.backoffice.prompt``
    - **Broker:** ``smarter.apps.backoffice.prompt.manifest.brokers.prompt.SAMPromptBroker``
    - **Refers to:** LLMClient
    - **Referred to by:** nothing
    """

    LLM_CLIENT = "LLMClient"
    """An AI application that people or programs talk to: an LLM with its instructions, tools, rules and chat window.

    The center of nearly every Smarter application, also called an agent or a harness. ``spec.config.prompt`` chooses
    the Provider, the model and the system prompt. The rest of ``spec`` lists, by name, what it uses: ``plugins``,
    ``mcpClients``, ``vectorsearches`` and ``extensions`` give the LLM tools, ``guardrails`` protect it, and
    ``apiKey`` requires its callers to send a key. Once deployed, it has its own url, with a chat api, and can be
    embedded in any web page.

    ``spec.config`` has many more capabilities, each off or at its default until set: ``actions`` (e.g. send an
    email), ``agents`` (ask other LLMClients), ``approval`` (a person approves tool calls), ``authentication``
    (recognize your own application's users), ``compaction`` (long conversations), ``experiment`` (A/B tests),
    ``feedback``, ``interview``, ``media`` (images and speech), ``memory``, ``profile`` (facts about a visitor) and
    ``styles``. Read its page before you build one of these another way.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-llmclient.html
    - **App:** ``smarter.apps.frontoffice.llmclient``
    - **Broker:** ``smarter.apps.frontoffice.llmclient.manifest.brokers.llmclient.SAMLLMClientBroker``
    - **Refers to:** Provider, CustomDomain, Interview, other LLMClients, Account, every kind of plugin, MCPClient,
      Vectorsearch, Guardrail, AuthToken, SmarterAuthToken, Secret, User
    - **Referred to by:** Prompt, other LLMClients, Orchestrator
    """

    CUSTOM_DOMAIN = "CustomDomain"
    """A domain name of your own, from which LLMClients and Proxies are served over https.

    ``spec.config.domainName`` is the domain. Deploying it creates a hosted zone in AWS Route53, whose NS records you
    add to your root domain's DNS settings. Smarter then verifies the domain, and serves each resource that uses it at
    ``https://<name>.<domain>``, with its own certificate. One LLMClient and any number of Proxies can use a domain.
    Without one, a deployed LLMClient is served from the platform's own domain.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-custom-domain.html
    - **App:** ``smarter.apps.core.customdomain``
    - **Broker:** ``smarter.apps.core.customdomain.manifest.brokers.custom_domain.SAMCustomDomainBroker``
    - **Refers to:** nothing
    - **Referred to by:** LLMClient, Proxy
    """

    CATALOG = "Catalog"
    """What a business sells: its items, the choices that each offers, and their exact prices.

    An order :attr:`INTERVIEW` sells from it. Smarter, not the LLM, computes every price and total from the Catalog,
    so a customer can't talk the LLM into an item, an option or a price that doesn't exist. Its contents are written
    in the manifest, as ``categories``, ``modifierGroups`` (e.g. sizes and toppings) and ``items``, or loaded on a
    schedule from a ``source``: a url, a plugin or an MCP server's tool, e.g. of a point-of-sale system. It says what
    is offered, not how much is in stock.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-catalog.html
    - **App:** ``smarter.apps.frontoffice.catalog``
    - **Broker:** ``smarter.apps.frontoffice.catalog.manifest.brokers.catalog.SAMCatalogBroker``
    - **Refers to:** every kind of plugin, MCPClient
    - **Referred to by:** Interview
    """

    INTERVIEW = "Interview"
    """A structured conversation, whose steps, order and scoring Smarter controls rather than the LLM.

    ``spec.mode`` is ``survey``, ``quiz``, ``order``, ``booking``, ``application``, ``triage``, ``attestation``,
    ``poll`` or ``checklist``. ``spec.steps`` lists what it shows and asks, e.g. multiple choice, ratings, or fields
    that are checked as an email, a date or an address, and each step's ``next`` rules choose the one that follows.
    The LLM is called only to grade or interpret what a person wrote, or to fill in a step that depends on earlier
    answers.

    Use it when every person must meet the same questions and rules, or when a conversation must end with a reliable
    record, which ``submit.tool`` can send to one of the LLMClient's tools. An LLMClient holds it by naming it in
    ``spec.config.interview``, and goes on as an ordinary chat afterwards.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-interview.html
    - **App:** ``smarter.apps.frontoffice.interview``
    - **Broker:** ``smarter.apps.frontoffice.interview.manifest.brokers.interview.SAMInterviewBroker``
    - **Refers to:** Catalog
    - **Referred to by:** LLMClient
    """

    LLM_HOST = "LLMHost"
    """A model that you run yourself, on the platform's Kubernetes cluster, rather than at an LLM provider.

    ``spec.model`` says where its weights come from, e.g. a Hugging Face repository, ``spec.engine`` which inference
    server loads them, e.g. vLLM, Ollama or llama.cpp, ``spec.compute`` which kind of node it runs on, and
    ``spec.resources`` what it needs of the node. It serves text generation or embedding models. Smarter launches it,
    watches its health, adds and removes its node, and tracks its cost.

    An LLMClient doesn't name an LLMHost. Register the host's endpoint and api key as a :attr:`PROVIDER`, and name that.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-llmhost.html
    - **App:** ``smarter.apps.backoffice.llmhost``
    - **Broker:** ``smarter.apps.backoffice.llmhost.manifest.brokers.llmhost.SAMLLMHostBroker``
    - **Refers to:** LLMHostCompute, Secret
    - **Referred to by:** only Budgets
    """

    LLM_HOST_COMPUTE = "LLMHostCompute"
    """A kind of node, with or without GPUs, and its node group, that LLMHosts run on.

    ``spec.node`` describes one node: its AWS instance type, vCPUs, memory, disk and GPUs, on demand or spot.
    ``spec.nodeGroup.maxNodes`` limits how many of them Smarter adds, and ``spec.cost`` is their hourly price, for
    reports. Smarter adds a node when an LLMHost is launched, and removes it when none needs it. The platform has
    built-in ones, such as ``gpu_l4_1x``, so declare one only for other hardware.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-llmhost.html
    - **App:** ``smarter.apps.backoffice.llmhost``
    - **Broker:** ``smarter.apps.backoffice.llmhost.manifest.brokers.llmhost_compute.SAMLLMHostComputeBroker``
    - **Refers to:** nothing
    - **Referred to by:** LLMHost
    """

    MCP_CLIENT = "MCPClient"
    """A connection to one remote MCP server, whose tools an LLMClient offers to its LLM.

    The Model Context Protocol (MCP) is a standard by which services offer tools to LLMs. ``spec.config`` has the
    server's ``endpointUrl``, how to authenticate (``none``, ``api_key``, ``bearer_token`` or ``oauth2``) with a
    Secret, and which of its tools to offer, ``allowedTools``. It can also ask the user, or an approver, before a tool
    runs, and offer only tool definitions that were reviewed. Look for an MCP server of a service before you write an
    :attr:`API_PLUGIN` for it.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-mcpclient.html
    - **App:** ``smarter.apps.backoffice.mcpclient``
    - **Broker:** ``smarter.apps.backoffice.mcpclient.manifest.brokers.mcpclient.SAMMCPClientBroker``
    - **Refers to:** Secret
    - **Referred to by:** LLMClient, Catalog
    """

    ORCHESTRATOR = "Orchestrator"
    """Several LLMClients that work together on one objective, by a declared strategy.

    ``spec.config.harnesses`` lists the LLMClients and their roles, and ``strategy`` how they work: ``sequential`` (each
    reads the answers before it), ``parallel``, ``router`` (an LLM picks one), ``semantic_router`` (the closest example
    prompts pick one) or ``supervisor`` (a planner divides the work). The schema also accepts ``voting`` and ``debate``,
    but they can't run yet. A ``summarizer`` can write the final answer.

    A run is started through the api with an objective, and executes in the background. For an LLMClient that asks
    another one during a chat, the ``agents`` setting of an :attr:`LLM_CLIENT` is enough.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-orchestrator.html
    - **App:** ``smarter.apps.backoffice.orchestrator``
    - **Broker:** ``smarter.apps.backoffice.orchestrator.manifest.brokers.orchestrator.SAMOrchestratorBroker``
    - **Refers to:** LLMClient, Account
    - **Referred to by:** only Budgets
    """

    # provider and proxy resources
    PROVIDER = "Provider"
    """An LLM provider's api, e.g. OpenAI's or Anthropic's: its address, and the Secret that holds its api key.

    LLMClients, Guardrails, Proxies and Vectorstores call models through one. ``spec.provider.api`` says which api it
    speaks: OpenAI's chat completions, which most providers offer, or Anthropic's messages. A self-hosted model, e.g. an
    :attr:`LLM_HOST`, is registered as a Provider too. Only a superuser may apply one, and every account may use the
    platform's, so an application normally names a built-in Provider, such as ``openai``, and declares none.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-provider.html
    - **App:** ``smarter.apps.backoffice.provider``
    - **Broker:** ``smarter.apps.backoffice.provider.manifest.brokers.provider.SAMProviderBroker``
    - **Refers to:** Secret
    - **Referred to by:** every kind of plugin, Guardrail, LLMClient, Proxy, Vectorstore
    """

    PROXY = "Proxy"
    """A governed route to an LLM provider's own api, for applications that Smarter doesn't run.

    An existing application keeps its provider's SDK, and changes only the base url and the key: it sends a Smarter api
    key, and the provider's key never leaves Smarter. Each request passes the Proxy's ``allowedPaths``, Budgets and
    Guardrails, and is recorded in the Smarter Journal, with its tokens and cost. Use it to control the spending and the
    data of AI traffic in an organization. It has no system prompt or tools of its own: for a new AI application, use an
    :attr:`LLM_CLIENT`. It is not a network proxy, which is a setting of the Connections.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-proxy.html
    - **App:** ``smarter.apps.backoffice.proxy``
    - **Broker:** ``smarter.apps.backoffice.proxy.manifest.brokers.proxy.SAMProxyBroker``
    - **Refers to:** Provider, Secret, CustomDomain, Guardrail
    - **Referred to by:** only Budgets
    """

    # vectorstore resources
    VECTORSEARCH = "Vectorsearch"
    """A tool that searches a Vectorstore's documents by meaning, and gives the LLM the passages that it finds.

    The retrieval half of retrieval-augmented generation (RAG). ``spec.config`` names the Vectorstore and says how to
    search it: ``search_type`` is ``similarity``, ``similarity_score_threshold`` or ``mmr`` (varied results), ``k`` is
    how many passages to return, and ``metadata_filter`` narrows the documents. An LLMClient lists it in
    ``spec.vectorsearches``. The LLM decides when to search from its ``metadata.description``, so say there what the
    documents are and what they answer.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-vectorsearch.html
    - **App:** ``smarter.apps.backoffice.vectorsearch``
    - **Broker:** ``smarter.apps.backoffice.vectorsearch.manifest.brokers.vectorsearch.SAMVectorsearchBroker``
    - **Refers to:** Vectorstore, Secret
    - **Referred to by:** LLMClient
    """

    VECTORSTORE = "Vectorstore"
    """A vector database of your documents, so that an LLM can answer from them.

    Smarter splits documents (PDF, text, Markdown, CSV, JSON, YAML or HTML) into chunks, embeds them with a Provider's
    model, and loads them. The database is Qdrant, run by Smarter on its own cluster (``self_hosted``) or in Qdrant
    Cloud, or Pinecone. The documents aren't in the manifest: they are added after it is applied and deployed, with
    ``smarter documents vectorstore <name> --add <file>``. ``index.dimension`` must match the embeddings model.

    LLMClients don't name it. They search it through a :attr:`VECTORSEARCH`. Only superusers may apply and deploy one.

    - **Docs:** https://docs.smarter.sh/smarter-resources/smarter-vectorstore.html
    - **App:** ``smarter.apps.backoffice.vectorstore``
    - **Broker:** ``smarter.apps.backoffice.vectorstore.manifest.brokers.vectorstore.SAMVectorstoreBroker``
    - **Refers to:** ApiConnection, Provider
    - **Referred to by:** Vectorsearch
    """

    @property
    def docs_url(self) -> str:
        """
        Return the address of the kind's page on https://docs.smarter.sh/, which explains it to a person.

        Kinds of one family may share a page, e.g. ApiConnection and SqlConnection.

        .. code-block:: python

            SAMKinds.SECRET.docs_url  # "https://docs.smarter.sh/smarter-resources/smarter-secret.html"

        :returns: The url.
        :rtype: str
        """
        page = DOCS_PAGES[self.value]
        return f"{DOCS_URL}/{page}.html"

    @property
    def docs_source(self) -> str:
        """
        Return the path of the source of :attr:`docs_url` in the platform's repository, a reStructuredText file.

        It is for whoever has the repository's files, e.g. in a clone, or in the platform's image.

        .. code-block:: python

            SAMKinds.SECRET.docs_source  # "docs/source/smarter-resources/smarter-secret.rst"

        :returns: The path, relative to the root of the repository.
        :rtype: str
        """
        page = DOCS_PAGES[self.value]
        return f"{DOCS_SOURCE}/{page}.rst"

    @property
    def schema_url(self) -> str:
        """
        Return the address of the JSON Schema of the kind's manifest, whose descriptions explain each field.

        It is the schema on the ``main`` branch of the platform's repository, i.e. of its newest release. A
        platform that runs an older release may not accept every field.

        .. code-block:: python

            SAMKinds.SECRET.schema_url  # "https://raw.githubusercontent.com/.../sam/Secret.schema.json"

        :returns: The url.
        :rtype: str
        """
        return f"{CONTRACT_URL}/{self.value}.schema.json"

    @property
    def example_url(self) -> str:
        """
        Return the address of a complete example of the kind's manifest, as JSON.

        Like :attr:`schema_url`, it is the one on the ``main`` branch of the platform's repository.

        .. code-block:: python

            SAMKinds.SECRET.example_url  # "https://raw.githubusercontent.com/.../sam/Secret.example.json"

        :returns: The url.
        :rtype: str
        """
        return f"{CONTRACT_URL}/{self.value}.example.json"

    @property
    def summary(self) -> str:
        """
        Return what the kind is, in one sentence, e.g. for a menu, the help of a command, or an AI agent's prompt.

        .. code-block:: python

            SAMKinds.USER.summary  # "A person who signs in to the platform, a member of one or more accounts."

        :returns: The sentence, as plain text, in English.
        :rtype: str
        """
        return SUMMARIES[self.value]

    @property
    def references(self) -> Mapping[str, tuple[SAMKinds, ...]]:
        """
        Return the fields of the kind's ``spec`` that refer to other resources, and the kinds that each may name.

        A key is the field's path in ``spec``. It passes through lists without saying so:
        ``config.harnesses.llmClientName`` is that field of each item of ``config.harnesses``.

        .. code-block:: python

            SAMKinds.SQL_PLUGIN.references["connection"]  # (SAMKinds.SQL_CONNECTION, SAMKinds.DATABASE)

        A value is the resource's ``metadata.name``, except that an Account is named by its number, a User by its
        username, and the CustomDomain of an LLMClient by its domain name. See :meth:`all_references`.

        :returns: The kinds, by path, read-only. It is empty for a kind that refers to nothing, e.g. a Secret.
        :rtype: Mapping[str, tuple[SAMKinds, ...]]
        """
        return type(self).all_references()[self]

    @property
    def referenced_by(self) -> tuple[SAMKinds, ...]:
        """
        Return the kinds whose manifests may refer to this kind.

        .. code-block:: python

            SAMKinds.FILE_STORE.referenced_by  # (SAMKinds.FILE_LIBRARY_PLUGIN,)

        :returns: The members, in the order in which they are defined. A kind that can refer to its own kind, e.g. an
            LLMClient, is one of them.
        :rtype: tuple[SAMKinds, ...]
        """
        kinds = []
        for kind, fields in type(self).all_references().items():
            if any(self in named for named in fields.values()):
                kinds.append(kind)
        return tuple(kinds)

    @property
    def deprecation(self) -> SAMDeprecation | None:
        """
        Return when the kind was deprecated, when it is to be removed, and which kind replaces it.

        A deprecated kind still works. A program that meets one can say so:

        .. code-block:: python

            deprecation = SAMKinds("Plugin").deprecation
            if deprecation:
                print(f"Use {deprecation.replaced_by} instead, before {deprecation.removal_on}.")

        :returns: The deprecation, or None for a kind that isn't deprecated.
        :rtype: SAMDeprecation | None
        """
        return type(self).deprecations().get(self)

    @classmethod
    def str_to_kind(cls, kind_str: str | bytes) -> str | None:
        """
        Return the kind that a string names, in any case.

        .. code-block:: python

            SAMKinds.str_to_kind("sqlplugin")  # "SqlPlugin"

        :param kind_str: The kind's name, in any case.
        :type kind_str: str | bytes
        :returns: The kind's value, or None if ``kind_str`` is not a string.
        :rtype: str | None
        :raises SmarterTypesValueError: If the string is not a kind.
        """
        if isinstance(kind_str, bytes):
            kind_str = kind_str.decode("utf-8")
        if not isinstance(kind_str, str):
            return None
        for member in cls:
            if member.value.lower() == kind_str.lower():
                return member.value
        raise SmarterTypesValueError(f"Invalid SAMKinds value: {kind_str}.")

    @classmethod
    def plural(cls, kind: str | SAMKinds) -> str:
        """
        Return the plural of a kind, pluralizing only its final CamelCase word.

        .. code-block:: python

            SAMKinds.plural(SAMKinds.API_CONNECTION)  # "ApiConnections"
            SAMKinds.plural("vectorsearch")  # "Vectorsearches"

        :param kind: The kind, as a member or its value, in any case.
        :type kind: str | SAMKinds
        :returns: The plural.
        :rtype: str
        :raises SmarterTypesValueError: If it is not a kind.
        """
        singular = cls.str_to_kind(kind.value if isinstance(kind, SAMKinds) else kind)
        if singular is None:
            raise SmarterTypesValueError(f"Invalid SAMKinds value: {kind!r}.")
        tokens = re.findall(r"[A-Z][a-z0-9]*|[a-z0-9]+", singular)
        tokens[-1] = inflection.pluralize(tokens[-1])
        return "".join(tokens)

    @classmethod
    def all_plugins(cls) -> list[SAMKinds]:
        """
        Return the kinds of plugin, in the order of :meth:`plugins`.

        :returns: The members.
        :rtype: list[SAMKinds]
        """
        kinds = [plugin.kind for plugin in cls.plugins()]
        return kinds

    @classmethod
    @functools.cache
    def apps(cls) -> tuple[SAMApp, ...]:
        """
        Return the apps of SAM: the families of kinds that make up one feature, in alphabetical order.

        Every kind belongs to one app. Most apps have one kind, which names the app. An app with several
        has the kinds that only make sense together, e.g. the Connection app's ApiConnection and
        SqlConnection, or the LLMTool app's plugins. The Smarter platform turns each app on or off as a
        whole, except Account, Prompt and SmarterAuthToken, the app of the AuthToken kind, which it can't run
        without.

        .. code-block:: python

            SAMKinds.app_of("SqlConnection").name  # "Connection"
            [app.name for app in SAMKinds.apps()]  # ["Account", "Catalog", "Connection", ...]

        :returns: One row for each app.
        :rtype: tuple[SAMApp, ...]
        """
        return apps_table(cls)

    @classmethod
    def app_of(cls, kind: str | SAMKinds) -> SAMApp:
        """
        Return the app that a kind belongs to.

        .. code-block:: python

            SAMKinds.app_of(SAMKinds.LLM_HOST_COMPUTE).name  # "LLMHost"

        :param kind: The kind, as a member or its value, in any case.
        :type kind: str | SAMKinds
        :returns: The kind's app.
        :rtype: SAMApp
        :raises SmarterTypesValueError: If it is not a kind.
        """
        value = kind.value if isinstance(kind, SAMKinds) else str(kind)
        for app in cls.apps():
            for app_kind in app.kinds:
                if app_kind.value.lower() == value.lower():
                    return app
        raise SmarterTypesValueError(f"Invalid SAMKinds value: {kind!r}.")

    @classmethod
    @functools.cache
    def plugins(cls) -> tuple[SAMPlugin, ...]:
        """
        Return each kind of plugin, with the words that its manifests use for it.

        A plugin manifest says what it is twice: its ``kind``, and its ``metadata.pluginClass``. Its
        configuration is under a key of ``spec`` that depends on the kind, e.g. a SqlPlugin's is
        ``spec.sqlData``:

        .. code-block:: yaml

            kind: SqlPlugin
            metadata:
              pluginClass: sql
            spec:
              sqlData: ...

        .. code-block:: python

            for plugin in SAMKinds.plugins():
                print(plugin.kind.value, plugin.plugin_class.value, plugin.data_key)
            # StaticPlugin static data
            # ApiPlugin api apiData
            # ...

        A deprecated kind has the same words as the kind that replaces it, and is listed last.

        :returns: One row for each kind of plugin.
        :rtype: tuple[SAMPlugin, ...]
        """
        return plugins_table(cls)

    @classmethod
    def plugin(cls, kind: str | SAMKinds) -> SAMPlugin:
        """
        Return the row of :meth:`plugins` of a kind of plugin.

        .. code-block:: python

            SAMKinds.plugin("SqlPlugin").plugin_class.value  # "sql"
            SAMKinds.plugin(SAMKinds.STATIC_PLUGIN_V2).data_key  # "data"

        :param kind: The kind, as a member or its value, in any case.
        :type kind: str | SAMKinds
        :returns: The kind's row.
        :rtype: SAMPlugin
        :raises SmarterTypesValueError: If it is not a kind of plugin.
        """
        value = kind.value if isinstance(kind, SAMKinds) else str(kind)
        for plugin in cls.plugins():
            if plugin.kind.value.lower() == value.lower():
                return plugin
        raise SmarterTypesValueError(f"Not a kind of plugin: {kind!r}.")

    @classmethod
    def plugin_of_class(cls, plugin_class: str | SAMPluginClasses) -> SAMPlugin:
        """
        Return the row of :meth:`plugins` of a plugin class, the value of a manifest's ``metadata.pluginClass``.

        .. code-block:: python

            SAMKinds.plugin_of_class("sql").kind  # SAMKinds.SQL_PLUGIN

        For the class ``static``, which two kinds have, it is the row of StaticPlugin, not of the deprecated Plugin.

        :param plugin_class: The plugin class, as a member or its value, in any case.
        :type plugin_class: str | SAMPluginClasses
        :returns: The plugin class's row.
        :rtype: SAMPlugin
        :raises SmarterTypesValueError: If it is not a plugin class.
        """
        value = plugin_class.value if isinstance(plugin_class, SAMPluginClasses) else str(plugin_class)
        for plugin in cls.plugins():
            if plugin.plugin_class.value == value.lower():
                return plugin
        raise SmarterTypesValueError(f"Not a plugin class: {plugin_class!r}.")

    @classmethod
    @functools.cache
    def all_references(cls) -> Mapping[SAMKinds, Mapping[str, tuple[SAMKinds, ...]]]:
        """
        Return the :attr:`references` of every kind.

        This is the one definition of which kind may refer to which. :meth:`apply_order` must agree with it, and so must
        the **Refers to** and **Referred to by** of each member's docstring. The tests check both.

        Only a field that names a SAM resource is here. An LLMClient's ``extensions`` name Smarter Extensions, which are
        not SAM resources, and an Interview's tools are found among those of the LLMClient that holds it.

        :returns: Each kind's fields, read-only, in the order in which the kinds are defined.
        :rtype: Mapping[SAMKinds, Mapping[str, tuple[SAMKinds, ...]]]
        """
        return references_table(cls)

    @classmethod
    @functools.cache
    def deprecations(cls) -> Mapping[SAMKinds, SAMDeprecation]:
        """
        Return the deprecated kinds.

        They are ``Plugin`` and ``SmarterAuthToken``, which ``StaticPlugin`` and ``AuthToken`` replace.
        ``smarter_types/kinds/deprecations.py`` holds the table, and says how to deprecate a kind. A
        deprecated kind keeps its value and its behavior until it is removed.

        :returns: Each deprecated kind's deprecation, read-only.
        :rtype: Mapping[SAMKinds, SAMDeprecation]
        """
        return deprecations_table(cls)

    @classmethod
    def all_connections(cls) -> list[SAMKinds]:
        """
        Return the kinds of connection.

        :returns: The members.
        :rtype: list[SAMKinds]
        """
        return [cls.API_CONNECTION, cls.SQL_CONNECTION]

    @classmethod
    @functools.cache
    def apply_order(cls) -> tuple[str, ...]:
        """
        Return the order in which to apply manifests: each kind after the kinds that its manifests may name.

        SAM resources refer to one another **by name**. A SqlPlugin's ``spec.connection`` is the name of a
        SqlConnection, and a SqlConnection's ``password`` is the name of a Secret. A broker resolves each
        name when it applies the manifest, so the resource that is named must already exist. A set of
        manifests, e.g. a project such as `Stackademy <https://github.com/smarter-sh/stackademy>`__, can
        only be applied in an order where every resource comes after the resources that it names. This
        is that order, for every kind. It is part of the definition of SAM: a new kind needs a deliberate
        place in it, and the tests fail until it has one.

        ``apply_order_table()``, in ``smarter_types/kinds/apply_order.py``, gives each kind's place and the reason for
        it. The tests check the order against :meth:`all_references`.

        Kinds that name nothing in common (e.g. the plugins among themselves) may be applied in any
        order. :meth:`apply_rank` gives each kind's position, and a kind that is not listed, i.e. not a
        SAM kind, is applied last:

        .. code-block:: python

            sorted(manifests, key=lambda m: SAMKinds.apply_rank(m["kind"]))

        :returns: The kinds' values, in the order in which to apply them.
        :rtype: tuple[str, ...]
        """
        return apply_order_table(cls)

    @classmethod
    def apply_rank(cls, kind: str | SAMKinds) -> int:
        """
        Return the position of a kind in :meth:`apply_order`, to sort manifests by.

        .. code-block:: python

            SAMKinds.apply_rank(SAMKinds.SECRET) < SAMKinds.apply_rank("SqlConnection")  # True
            SAMKinds.apply_rank("NoSuchKind") == len(SAMKinds.apply_order())  # True: applied last

        :param kind: The kind, as a member or its value, in any case.
        :type kind: str | SAMKinds
        :returns: The kind's position, or the length of :meth:`apply_order` for a kind that isn't a SAM
            kind, so that it is applied last.
        :rtype: int
        """
        value = (kind.value if isinstance(kind, SAMKinds) else str(kind)).lower()
        order = [item.lower() for item in cls.apply_order()]
        return order.index(value) if value in order else len(order)


__all__ = ["SAMKinds"]
