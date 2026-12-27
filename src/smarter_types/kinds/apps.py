"""The apps: the families of kinds that make up one feature."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    # sam_kinds.py imports this module, so importing it here at run time would be circular.
    from .sam_kinds import SAMKinds


class SAMApp(NamedTuple):
    """A family of kinds that make up one feature.

    :meth:`SAMKinds.apps` lists them.
    """

    name: str
    """The app's name, in CamelCase, e.g. ``Connection``."""

    kinds: tuple[SAMKinds, ...]
    """The kinds that belong to the app, e.g. ``(SAMKinds.API_CONNECTION, SAMKinds.SQL_CONNECTION)``."""


def apps_table(kinds: type[SAMKinds]) -> tuple[SAMApp, ...]:
    """
    Return the rows of :meth:`SAMKinds.apps`, in alphabetical order.

    :param kinds: The :class:`~smarter_types.kinds.SAMKinds` class.
    :type kinds: type[SAMKinds]
    :returns: One row for each app.
    :rtype: tuple[SAMApp, ...]
    """
    plugins = tuple(kinds.all_plugins())
    connections = tuple(kinds.all_connections())
    return (
        SAMApp("Account", (kinds.ACCOUNT, kinds.USER, kinds.BUDGET)),
        SAMApp("Catalog", (kinds.CATALOG,)),
        SAMApp("Connection", connections),
        SAMApp("CustomDomain", (kinds.CUSTOM_DOMAIN,)),
        SAMApp("Guardrail", (kinds.GUARDRAIL,)),
        SAMApp("Interview", (kinds.INTERVIEW,)),
        SAMApp("LLMClient", (kinds.LLM_CLIENT,)),
        SAMApp("LLMHost", (kinds.LLM_HOST, kinds.LLM_HOST_COMPUTE)),
        SAMApp("LLMTool", plugins),
        SAMApp("MCPClient", (kinds.MCP_CLIENT,)),
        SAMApp("Orchestrator", (kinds.ORCHESTRATOR,)),
        SAMApp("Prompt", (kinds.PROMPT,)),
        SAMApp("Provider", (kinds.PROVIDER,)),
        SAMApp("Proxy", (kinds.PROXY,)),
        SAMApp("Secret", (kinds.SECRET,)),
        # the app keeps its name while both kinds exist, because the platform names its settings after it.
        SAMApp("SmarterAuthToken", (kinds.AUTH_TOKEN_V2, kinds.AUTH_TOKEN)),
        SAMApp("Storage", (kinds.DATABASE, kinds.FILE_STORE)),
        SAMApp("VectorSearch", (kinds.VECTORSEARCH,)),
        SAMApp("Vectorstore", (kinds.VECTORSTORE,)),
    )


__all__ = ["SAMApp", "apps_table"]
