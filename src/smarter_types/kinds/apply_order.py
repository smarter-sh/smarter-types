"""The order in which to apply manifests, and the reason for each kind's place in it."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # sam_kinds.py imports this module, so importing it here at run time would be circular.
    from .sam_kinds import SAMKinds


def apply_order_table(kinds: type[SAMKinds]) -> tuple[str, ...]:
    """
    Return the order of :meth:`~smarter_types.kinds.SAMKinds.apply_order`: each kind after those that it may name.

    The order, kind by kind, and why:

    #. **Account**. Every other resource belongs to an account, so the account comes first. It
       names nothing.
    #. **Secret**. A Secret holds a password or an api key, and names nothing: it belongs to the user
       who applies it, not to a User that the manifests declare. Nearly everything after it may name a
       Secret: Users (``spec.config.passwordSecret``), Providers, Proxies, LLMHosts, Connections,
       MCPClients, Vectorsearches and the search plugins. So it comes before all of them.
    #. **User**. A user is a member of the accounts that ``spec.accounts`` lists, and its
       ``spec.config.passwordSecret`` names a Secret.
    #. **AuthToken**, and its deprecated name **SmarterAuthToken**. An api key's
       ``spec.config.username`` names its User. It comes before the LLMClients, whose ``spec.apiKey``
       may name one.
    #. **Provider**. An LLM provider names the Secret that holds its api key. LLMClients,
       Guardrails, Proxies and Vectorstores name a Provider, so it comes before them.
    #. **CustomDomain**. A domain that serves Proxies and LLMClients. It names nothing, but a
       Proxy's ``spec.customDomain`` and an LLMClient's ``customDomain`` name it, so it comes
       before them.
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
       llm_judge strategies call. LLMClients and Proxies name it in ``spec.guardrails``.
    #. **Proxy**. ``spec.provider`` names a Provider, ``spec.apiKey`` a Secret,
       ``spec.customDomain`` a CustomDomain, and ``spec.guardrails`` Guardrails.
    #. **Vectorstore**. ``spec.embeddings.provider`` names the Provider of its embeddings, and
       ``spec.connection`` the ApiConnection of a managed service.
    #. **Vectorsearch**. ``vectorstore_name`` names a Vectorstore, so it comes after them, and
       ``auth_secret_name`` names a Secret.
    #. **MCPClient**. ``credentials`` names a Secret. LLMClients name it in ``spec.mcpClients``.
    #. **The plugins: StaticPlugin, and its deprecated name Plugin, SqlPlugin, ApiPlugin, SkillPlugin,
       WebsearchPlugin, ImageSearchPlugin and FileLibraryPlugin**. A SqlPlugin's ``spec.connection`` names a
       SqlConnection, an ApiPlugin's an ApiConnection, and a WebsearchPlugin's and an
       ImageSearchPlugin's ``apiKey`` a Secret. A FileLibraryPlugin may name a FileStore or a
       Secret, and any plugin's ``spec.prompt.provider`` names a Provider. All of them come
       after the Connections and before the LLMClients, whose ``spec.plugins`` names them.
    #. **Catalog**. What a business sells: its items, their options and their prices. Its
       ``source`` may name a plugin or an MCPClient, so it comes after those, and an order Interview's
       ``order.catalog`` names one, so it comes before them.
    #. **Interview**. A survey, a quiz or an order. ``order.catalog`` names a Catalog, and an
       LLMClient names the Interview that it holds, so it comes after the one and before the other.
    #. **LLMClient**. It names the most kinds: a Provider, and its Plugins, Guardrails, MCPClients,
       Interview, CustomDomain and AuthToken. It comes after all of them.
    #. **Prompt**. A chat session, whose ``spec.llmclient`` names the LLMClient that it talks to.
    #. **Orchestrator**. Each of ``spec.config.harnesses`` names an LLMClient, by ``llmClientName``.
    #. **Budget**. Last, because ``spec.resources`` can name nearly any kind of resource: Accounts,
       Users, Connections, LLMClients, LLMHosts, LLMHostComputes, MCPClients, Orchestrators,
       Providers, Proxies, Vectorsearches and every kind of plugin. Applied any earlier, a Budget
       could name a resource that doesn't exist yet.

    :meth:`~smarter_types.kinds.SAMKinds.all_references` lists every one of these fields, and the tests check the order
    against it.

    :param kinds: The :class:`~smarter_types.kinds.SAMKinds` class.
    :type kinds: type[SAMKinds]
    :returns: The kinds' values, in the order in which to apply them.
    :rtype: tuple[str, ...]
    """
    return (
        kinds.ACCOUNT.value,
        kinds.SECRET.value,
        kinds.USER.value,
        kinds.AUTH_TOKEN_V2.value,
        kinds.AUTH_TOKEN.value,
        kinds.PROVIDER.value,
        kinds.CUSTOM_DOMAIN.value,
        kinds.LLM_HOST_COMPUTE.value,
        kinds.LLM_HOST.value,
        kinds.DATABASE.value,
        kinds.FILE_STORE.value,
        kinds.SQL_CONNECTION.value,
        kinds.API_CONNECTION.value,
        kinds.GUARDRAIL.value,
        kinds.PROXY.value,
        kinds.VECTORSTORE.value,
        kinds.VECTORSEARCH.value,
        kinds.MCP_CLIENT.value,
        kinds.STATIC_PLUGIN_V2.value,
        kinds.STATIC_PLUGIN.value,
        kinds.SQL_PLUGIN.value,
        kinds.API_PLUGIN.value,
        kinds.SKILL_PLUGIN.value,
        kinds.WEBSEARCH_PLUGIN.value,
        kinds.IMAGE_SEARCH_PLUGIN.value,
        kinds.FILE_LIBRARY_PLUGIN.value,
        kinds.CATALOG.value,
        kinds.INTERVIEW.value,
        kinds.LLM_CLIENT.value,
        kinds.PROMPT.value,
        kinds.ORCHESTRATOR.value,
        kinds.BUDGET.value,
    )


__all__ = ["apply_order_table"]
