"""
The kinds of Smarter Application Manifest (SAM).

:class:`SAMKinds` is the single definition of which kinds exist. The Smarter platform, its Python
SDK and every other enumeration of kinds, such as
:class:`~smarter_types.journal.SmarterJournalThings`, take their kinds from it.
"""

from __future__ import annotations

import functools
import re
from typing import NamedTuple

import inflection

from .enum import SmarterEnumAbstract
from .exceptions import SmarterTypesValueError


class SAMKinds(SmarterEnumAbstract):
    """
    Every Smarter Application Manifest (SAM) kind, as it appears in a manifest's ``kind``.

    Each value is the name of a kind of resource that a manifest declares, and that the platform
    validates, applies and routes to the kind's broker. The members' names are the kinds' names in
    upper snake case, except that a static plugin's kind is ``Plugin``, and an api key's is
    ``SmarterAuthToken``.

    .. code-block:: python

        from smarter_types import SAMKinds

        SAMKinds.LLM_CLIENT.value  # "LLMClient"
        SAMKinds("Secret") is SAMKinds.SECRET  # True
        SAMKinds.str_to_kind("sqlplugin")  # "SqlPlugin"

    A new kind is added here first, with a deliberate place in :meth:`apply_order`, and the tests fail
    until it has one.
    """

    # plugins
    STATIC_PLUGIN = "Plugin"
    """A static plugin: a tool whose results are fixed in its manifest."""

    API_PLUGIN = "ApiPlugin"
    """A plugin that calls a web api through an ApiConnection."""

    SKILL_PLUGIN = "SkillPlugin"
    """A plugin that gives the LLM a skill: instructions and files that it loads when it needs them."""

    SQL_PLUGIN = "SqlPlugin"
    """A plugin that queries a database through a SqlConnection."""

    WEBSEARCH_PLUGIN = "WebsearchPlugin"
    """A plugin that searches the web.

    Experimental.
    """

    IMAGE_SEARCH_PLUGIN = "ImageSearchPlugin"
    """A plugin that searches for images.

    Experimental.
    """

    FILE_LIBRARY_PLUGIN = "FileLibraryPlugin"
    """A plugin that shows files, images or documents, from an operator's own storage, such as an S3 bucket."""

    # connections
    API_CONNECTION = "ApiConnection"
    """The url and credentials of a web api, which ApiPlugins call."""

    SQL_CONNECTION = "SqlConnection"
    """The address and credentials of a database, which SqlPlugins query."""

    # storage
    DATABASE = "Database"
    """A database that the platform creates and keeps for an app: its limit, and how long it is kept."""

    FILE_STORE = "FileStore"
    """Private file storage that the platform creates and keeps for an app: its limit, and how long it is kept."""

    # account resources
    ACCOUNT = "Account"
    """An account: the owner of every other resource."""

    AUTH_TOKEN = "SmarterAuthToken"
    """A Smarter api key."""

    BUDGET = "Budget"
    """Spending limits, enforced on the resources that it lists."""

    USER = "User"
    """A user, a member of an account."""

    SECRET = "Secret"
    """An encrypted value, such as a password or an api key, that other resources name."""

    GUARDRAIL = "Guardrail"
    """Rules that an LLMClient's prompts and responses are checked against."""

    # prompt resources
    PROMPT = "Prompt"
    """A chat session with an LLMClient."""

    LLM_CLIENT = "LLMClient"
    """An LLM application: its provider, model, system prompt, tools and guardrails."""

    CUSTOM_DOMAIN = "CustomDomain"
    """A domain that serves LLMClients."""

    CATALOG = "Catalog"
    """What a business sells, for an LLMClient's orders: its items, their options and their prices."""

    INTERVIEW = "Interview"
    """A survey or a quiz that an LLMClient holds with a person: its steps, and the order in which they are asked."""

    LLM_HOST = "LLMHost"
    """A self-hosted model."""

    LLM_HOST_COMPUTE = "LLMHostCompute"
    """A kind of node, and its node group, that LLMHosts run on."""

    MCP_CLIENT = "MCPClient"
    """A connection to an MCP server, whose tools LLMClients may call."""

    ORCHESTRATOR = "Orchestrator"
    """A workflow of LLMClients."""

    # provider and proxy resources
    PROVIDER = "Provider"
    """An LLM provider, and the Secret that holds its api key."""

    PROXY = "Proxy"
    """A proxy to an LLM provider's own api."""

    # vectorstore resources
    VECTORSEARCH = "Vectorsearch"
    """A search of a Vectorstore."""

    VECTORSTORE = "Vectorstore"
    """A vector database, and the provider of its embeddings."""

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
        whole, except Account, Prompt and SmarterAuthToken, which it can't run without.

        .. code-block:: python

            SAMKinds.app_of("SqlConnection").name  # "Connection"
            [app.name for app in SAMKinds.apps()]  # ["Account", "Catalog", "Connection", ...]

        :returns: One row for each app.
        :rtype: tuple[SAMApp, ...]
        """
        plugins = tuple(cls.all_plugins())
        connections = tuple(cls.all_connections())
        return (
            SAMApp("Account", (cls.ACCOUNT, cls.USER, cls.BUDGET)),
            SAMApp("Catalog", (cls.CATALOG,)),
            SAMApp("Connection", connections),
            SAMApp("CustomDomain", (cls.CUSTOM_DOMAIN,)),
            SAMApp("Guardrail", (cls.GUARDRAIL,)),
            SAMApp("Interview", (cls.INTERVIEW,)),
            SAMApp("LLMClient", (cls.LLM_CLIENT,)),
            SAMApp("LLMHost", (cls.LLM_HOST, cls.LLM_HOST_COMPUTE)),
            SAMApp("LLMTool", plugins),
            SAMApp("MCPClient", (cls.MCP_CLIENT,)),
            SAMApp("Orchestrator", (cls.ORCHESTRATOR,)),
            SAMApp("Prompt", (cls.PROMPT,)),
            SAMApp("Provider", (cls.PROVIDER,)),
            SAMApp("Proxy", (cls.PROXY,)),
            SAMApp("Secret", (cls.SECRET,)),
            SAMApp("SmarterAuthToken", (cls.AUTH_TOKEN,)),
            SAMApp("Storage", (cls.DATABASE, cls.FILE_STORE)),
            SAMApp("VectorSearch", (cls.VECTORSEARCH,)),
            SAMApp("Vectorstore", (cls.VECTORSTORE,)),
        )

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
            # Plugin static data
            # ApiPlugin api apiData
            # ...

        :returns: One row for each kind of plugin.
        :rtype: tuple[SAMPlugin, ...]
        """
        return (
            SAMPlugin(cls.STATIC_PLUGIN, SAMPluginClasses.STATIC, "data"),
            SAMPlugin(cls.API_PLUGIN, SAMPluginClasses.API, "apiData"),
            SAMPlugin(cls.SKILL_PLUGIN, SAMPluginClasses.SKILL, "skillData"),
            SAMPlugin(cls.SQL_PLUGIN, SAMPluginClasses.SQL, "sqlData"),
            SAMPlugin(cls.WEBSEARCH_PLUGIN, SAMPluginClasses.WEBSEARCH, "websearchData"),
            SAMPlugin(cls.IMAGE_SEARCH_PLUGIN, SAMPluginClasses.IMAGE_SEARCH, "imageSearchData"),
            SAMPlugin(cls.FILE_LIBRARY_PLUGIN, SAMPluginClasses.FILE_LIBRARY, "fileLibraryData"),
        )

    @classmethod
    def plugin(cls, kind: str | SAMKinds) -> SAMPlugin:
        """
        Return the row of :meth:`plugins` of a kind of plugin.

        .. code-block:: python

            SAMKinds.plugin("SqlPlugin").plugin_class.value  # "sql"
            SAMKinds.plugin(SAMKinds.STATIC_PLUGIN).data_key  # "data"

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

        The order, kind by kind, and why:

        #. **Account**. Every other resource belongs to an account, so the account comes first. It
           names nothing.
        #. **Secret**. A Secret holds a password or an api key, and names nothing: it belongs to the user
           who applies it, not to a User that the manifests declare. Nearly everything after it may name a
           Secret: Users (``spec.config.passwordSecret``), Providers, Proxies, LLMHosts, Connections,
           MCPClients, Vectorsearches and the search plugins. So it comes before all of them.
        #. **User**. A user is a member of the accounts that ``spec.accounts`` lists, and its
           ``spec.config.passwordSecret`` names a Secret.
        #. **SmarterAuthToken**. An api key's ``spec.username`` names its User. It comes before the
           LLMClients, whose ``spec.apiKey`` may name one.
        #. **Provider**. An LLM provider names the Secret that holds its api key. LLMClients,
           Guardrails, Proxies and Vectorstores name a Provider, so it comes before them.
        #. **CustomDomain**. A domain that serves Proxies and LLMClients. It names nothing, but a
           Proxy's ``spec.customDomain`` and an LLMClient's ``customDomain`` name it, so it comes
           before them.
        #. **Proxy**. ``spec.provider`` names a Provider, ``spec.apiKey`` a Secret, and
           ``spec.customDomain`` a CustomDomain.
        #. **LLMHostCompute**. A kind of node, and its node group. It names nothing, but an LLMHost's
           ``spec.compute`` names one.
        #. **LLMHost**. A self-hosted model. ``spec.compute`` names an LLMHostCompute, and its
           ``tokenSecret`` and ``apiKeySecret`` name Secrets.
        #. **Database**. A database that the platform keeps for an app. It names nothing, and a SqlPlugin's
           ``spec.connection`` names the SqlConnection that applying it creates, so it comes before both.
        #. **FileStore**. The files that the platform keeps for an app. It names nothing, but a
           FileLibraryPlugin's ``source`` may name one, so it comes before the plugins.
        #. **SqlConnection**. ``password`` and ``proxyPassword`` name Secrets. SqlPlugins name it.
        #. **ApiConnection**. ``apiKey`` and ``proxyPassword`` name Secrets. ApiPlugins name it.
        #. **Guardrail**. ``spec.config.provider`` names the Provider that its semantic, moderation and
           llm_judge strategies call. LLMClients name it in ``spec.guardrails``.
        #. **Vectorstore**. ``spec.provider`` names the Provider of its embeddings, and its database may
           name a Secret.
        #. **Vectorsearch**. ``vectorstore_name`` names a Vectorstore, so it comes after them, and
           ``auth_secret_name`` names a Secret.
        #. **MCPClient**. ``credentials`` names a Secret. LLMClients name it in ``spec.mcpClients``.
        #. **The plugins: Plugin, SqlPlugin, ApiPlugin, SkillPlugin, WebsearchPlugin and
           ImageSearchPlugin**. A SqlPlugin's ``spec.connection`` names a SqlConnection, an ApiPlugin's
           an ApiConnection, and a WebsearchPlugin's and an ImageSearchPlugin's ``apiKey`` a Secret. A
           static Plugin and a SkillPlugin name nothing. All of them come after the Connections and
           before the LLMClients, whose ``spec.plugins`` names them.
        #. **Catalog**. What a business sells: its items, their options and their prices. It names
           nothing, but an order Interview's ``order.catalog`` names one, so it comes before them.
        #. **Interview**. A survey, a quiz or an order. ``order.catalog`` names a Catalog, and an
           LLMClient names the Interview that it holds, so it comes after the one and before the other.
        #. **LLMClient**. It names the most kinds: a Provider, and its Plugins, Guardrails, MCPClients,
           Interview, CustomDomain and SmarterAuthToken. It comes after all of them.
        #. **Prompt**. A chat session, whose ``spec.llmclient`` names the LLMClient that it talks to.
        #. **Orchestrator**. Each of ``spec.config.harnesses`` names an LLMClient, by ``llmClientName``.
        #. **Budget**. Last, because ``spec.resources`` can name nearly any kind of resource: Accounts,
           Users, Connections, LLMClients, LLMHosts, LLMHostComputes, MCPClients, Orchestrators,
           Providers, Proxies, Vectorsearches and every kind of plugin. Applied any earlier, a Budget
           could name a resource that doesn't exist yet.

        Kinds that name nothing in common (e.g. the plugins among themselves) may be applied in any
        order. :meth:`apply_rank` gives each kind's position, and a kind that is not listed, i.e. not a
        SAM kind, is applied last:

        .. code-block:: python

            sorted(manifests, key=lambda m: SAMKinds.apply_rank(m["kind"]))

        :returns: The kinds' values, in the order in which to apply them.
        :rtype: tuple[str, ...]
        """
        return (
            cls.ACCOUNT.value,
            cls.SECRET.value,
            cls.USER.value,
            cls.AUTH_TOKEN.value,
            cls.PROVIDER.value,
            cls.CUSTOM_DOMAIN.value,
            cls.PROXY.value,
            cls.LLM_HOST_COMPUTE.value,
            cls.LLM_HOST.value,
            cls.DATABASE.value,
            cls.FILE_STORE.value,
            cls.SQL_CONNECTION.value,
            cls.API_CONNECTION.value,
            cls.GUARDRAIL.value,
            cls.VECTORSTORE.value,
            cls.VECTORSEARCH.value,
            cls.MCP_CLIENT.value,
            cls.STATIC_PLUGIN.value,
            cls.SQL_PLUGIN.value,
            cls.API_PLUGIN.value,
            cls.SKILL_PLUGIN.value,
            cls.WEBSEARCH_PLUGIN.value,
            cls.IMAGE_SEARCH_PLUGIN.value,
            cls.FILE_LIBRARY_PLUGIN.value,
            cls.CATALOG.value,
            cls.INTERVIEW.value,
            cls.LLM_CLIENT.value,
            cls.PROMPT.value,
            cls.ORCHESTRATOR.value,
            cls.BUDGET.value,
        )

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


class SAMPluginClasses(SmarterEnumAbstract):
    """
    The classes of plugin: the values of a plugin manifest's ``metadata.pluginClass``.

    Each kind of plugin has one class, and :meth:`SAMKinds.plugins` pairs them.

    .. code-block:: python

        from smarter_types import SAMPluginClasses

        SAMPluginClasses.FILE_LIBRARY.value  # "filelibrary"
    """

    STATIC = "static"
    """A :attr:`SAMKinds.STATIC_PLUGIN`."""

    API = "api"
    """An :attr:`SAMKinds.API_PLUGIN`."""

    SKILL = "skill"
    """A :attr:`SAMKinds.SKILL_PLUGIN`."""

    SQL = "sql"
    """A :attr:`SAMKinds.SQL_PLUGIN`."""

    WEBSEARCH = "websearch"
    """A :attr:`SAMKinds.WEBSEARCH_PLUGIN`."""

    IMAGE_SEARCH = "imagesearch"
    """An :attr:`SAMKinds.IMAGE_SEARCH_PLUGIN`."""

    FILE_LIBRARY = "filelibrary"
    """A :attr:`SAMKinds.FILE_LIBRARY_PLUGIN`."""

    @classmethod
    def choices(cls) -> list[tuple[str, str]]:
        """
        Return the plugin classes as Django model field ``choices``: each class's value, twice.

        :returns: The choices, in the order of :meth:`SAMKinds.plugins`.
        :rtype: list[tuple[str, str]]
        """
        choices = []
        for plugin in SAMKinds.plugins():
            value = plugin.plugin_class.value
            choices.append((value, value))
        return choices


class SAMPlugin(NamedTuple):
    """A kind of plugin, and the words that its manifests use for it.

    :meth:`SAMKinds.plugins` lists them.
    """

    kind: SAMKinds
    """The manifest's ``kind``, e.g. :attr:`SAMKinds.SQL_PLUGIN`."""

    plugin_class: SAMPluginClasses
    """The manifest's ``metadata.pluginClass``, e.g. :attr:`SAMPluginClasses.SQL`."""

    data_key: str
    """The key of ``spec`` under which the manifest's configuration is, e.g. ``sqlData``."""


class SAMApp(NamedTuple):
    """A family of kinds that make up one feature.

    :meth:`SAMKinds.apps` lists them.
    """

    name: str
    """The app's name, in CamelCase, e.g. ``Connection``."""

    kinds: tuple[SAMKinds, ...]
    """The kinds that belong to the app, e.g. ``(SAMKinds.API_CONNECTION, SAMKinds.SQL_CONNECTION)``."""


__all__ = ["SAMApp", "SAMKinds", "SAMPlugin", "SAMPluginClasses"]
