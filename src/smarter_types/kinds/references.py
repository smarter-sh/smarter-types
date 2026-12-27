"""Which kinds of resource the manifests of each kind may refer to, and in which fields."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # sam_kinds.py imports this module, so importing it here at run time would be circular.
    from .sam_kinds import SAMKinds


def references_table(kinds: type[SAMKinds]) -> Mapping[SAMKinds, Mapping[str, tuple[SAMKinds, ...]]]:
    """
    Return the table of :meth:`SAMKinds.all_references`, which says what belongs in it.

    :param kinds: The :class:`~smarter_types.kinds.SAMKinds` class.
    :type kinds: type[SAMKinds]
    :returns: Each kind's fields, read-only, in the order in which the kinds are defined.
    :rtype: Mapping[SAMKinds, Mapping[str, tuple[SAMKinds, ...]]]
    """
    account = (kinds.ACCOUNT,)
    auth_tokens = (kinds.AUTH_TOKEN_V2, kinds.AUTH_TOKEN)
    custom_domain = (kinds.CUSTOM_DOMAIN,)
    guardrail = (kinds.GUARDRAIL,)
    llm_client = (kinds.LLM_CLIENT,)
    provider = (kinds.PROVIDER,)
    secret = (kinds.SECRET,)
    user = (kinds.USER,)
    plugins = tuple(kinds.all_plugins())
    connections = tuple(kinds.all_connections())
    references: dict[SAMKinds, dict[str, tuple[SAMKinds, ...]]] = {
        kinds.STATIC_PLUGIN_V2: {"prompt.provider": provider},
        kinds.STATIC_PLUGIN: {"prompt.provider": provider},
        kinds.API_PLUGIN: {"connection": (kinds.API_CONNECTION,), "prompt.provider": provider},
        kinds.SKILL_PLUGIN: {"prompt.provider": provider},
        # the platform makes a SqlConnection of the same name for each Database, so the name may be of either.
        kinds.SQL_PLUGIN: {"connection": (kinds.SQL_CONNECTION, kinds.DATABASE), "prompt.provider": provider},
        kinds.WEBSEARCH_PLUGIN: {"websearchData.search.apiKey": secret, "prompt.provider": provider},
        kinds.IMAGE_SEARCH_PLUGIN: {"imageSearchData.apiKey": secret, "prompt.provider": provider},
        kinds.FILE_LIBRARY_PLUGIN: {
            "fileLibraryData.source.fileStore.name": (kinds.FILE_STORE,),
            "fileLibraryData.source.dropbox.clientSecret": secret,
            "fileLibraryData.source.oneDrive.clientSecret": secret,
            "fileLibraryData.source.googleDrive.serviceAccountKey": secret,
            "fileLibraryData.source.s3.cloudfront.privateKey": secret,
            "prompt.provider": provider,
        },
        kinds.API_CONNECTION: {"connection.apiKey": secret, "connection.proxyPassword": secret},
        # sslKey isn't here: it is the key itself, not the name of a Secret.
        kinds.SQL_CONNECTION: {"connection.password": secret, "connection.proxyPassword": secret},
        kinds.ACCOUNT: {"config.parent": account, "config.shareScope": account},
        kinds.AUTH_TOKEN_V2: {"config.username": user},
        kinds.AUTH_TOKEN: {"config.username": user},
        kinds.BUDGET: {
            "resources.accountNumber": account,
            # each item's own kind says which of these its name is of.
            "resources.name": (
                kinds.ACCOUNT,
                kinds.USER,
                *auth_tokens,
                *connections,
                *plugins,
                kinds.LLM_CLIENT,
                kinds.LLM_HOST,
                kinds.LLM_HOST_COMPUTE,
                kinds.MCP_CLIENT,
                kinds.ORCHESTRATOR,
                kinds.PROVIDER,
                kinds.PROXY,
                kinds.VECTORSEARCH,
            ),
        },
        kinds.USER: {"accounts.accountNumber": account, "config.passwordSecret": secret},
        kinds.GUARDRAIL: {"config.provider": provider},
        kinds.PROMPT: {"llmclient": llm_client},
        kinds.LLM_CLIENT: {
            "config.prompt.provider": provider,
            "config.experiment.variants.prompt.provider": provider,
            "config.media.images.provider": provider,
            "config.media.speech.provider": provider,
            "config.media.transcription.provider": provider,
            "config.prompt.customDomain.domain_name": custom_domain,
            "config.interview": (kinds.INTERVIEW,),
            "config.agents.llmClients.name": llm_client,
            "config.agents.llmClients.accountNumber": account,
            "plugins": plugins,
            "mcpClients": (kinds.MCP_CLIENT,),
            "vectorsearches": (kinds.VECTORSEARCH,),
            "guardrails": guardrail,
            "apiKey": auth_tokens,
            "config.authentication.secret": secret,
            "config.approval.approvers": user,
        },
        kinds.CATALOG: {"source.plugin": plugins, "source.mcpClient": (kinds.MCP_CLIENT,)},
        kinds.INTERVIEW: {"order.catalog": (kinds.CATALOG,)},
        kinds.LLM_HOST: {
            "compute": (kinds.LLM_HOST_COMPUTE,),
            "model.tokenSecret": secret,
            "network.apiKeySecret": secret,
        },
        kinds.MCP_CLIENT: {"config.credentials": secret, "config.oauth.clientSecret": secret},
        kinds.ORCHESTRATOR: {
            "config.harnesses.llmClientName": llm_client,
            "config.harnesses.accountNumber": account,
        },
        kinds.PROVIDER: {"provider.api_key": secret},
        kinds.PROXY: {
            "provider": provider,
            "apiKey": secret,
            "customDomain": custom_domain,
            "guardrails": guardrail,
        },
        kinds.VECTORSEARCH: {"config.vectorstore_name": (kinds.VECTORSTORE,), "config.auth_secret_name": secret},
        kinds.VECTORSTORE: {"connection": (kinds.API_CONNECTION,), "embeddings.provider": provider},
    }
    # MappingProxyType is a read-only view of a dict. The table is shared, so nobody may change it.
    return MappingProxyType({kind: MappingProxyType(references.get(kind, {})) for kind in kinds})


__all__ = ["references_table"]
