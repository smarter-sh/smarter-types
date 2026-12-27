"""Where each kind is documented and defined, and what it is in one sentence."""

from __future__ import annotations

DOCS_URL = "https://docs.smarter.sh/smarter-resources"
"""The folder of the platform's documentation site that has the kinds' pages."""

DOCS_SOURCE = "docs/source/smarter-resources"
"""The folder of the platform's repository that has the source of those pages."""

CONTRACT_URL = (
    "https://raw.githubusercontent.com/smarter-sh/smarter/main/smarter/smarter/apps/backoffice/api/v1/contract/sam"
)
"""The folder of the platform's repository that has the kinds' JSON Schemas and example manifests."""

# each kind's page in DOCS_URL and DOCS_SOURCE, without its extension.
DOCS_PAGES: dict[str, str] = {
    "StaticPlugin": "llmtool/plugin/static",
    "Plugin": "llmtool/plugin/static",
    "ApiPlugin": "llmtool/plugin/api",
    "SkillPlugin": "llmtool/plugin/skill",
    "SqlPlugin": "llmtool/plugin/sql",
    "WebsearchPlugin": "llmtool/plugin/websearch",
    "ImageSearchPlugin": "llmtool/plugin/image-search",
    "FileLibraryPlugin": "llmtool/plugin/file-library",
    "ApiConnection": "smarter-connection",
    "SqlConnection": "smarter-connection",
    "Database": "smarter-database",
    "FileStore": "smarter-file-store",
    "Account": "smarter-account",
    "AuthToken": "smarter-authtoken",
    "SmarterAuthToken": "smarter-authtoken",
    "Budget": "smarter-budget",
    "User": "smarter-account",
    "Secret": "smarter-secret",
    "Guardrail": "smarter-guardrail",
    "Prompt": "smarter-prompt",
    "LLMClient": "smarter-llmclient",
    "CustomDomain": "smarter-custom-domain",
    "Catalog": "smarter-catalog",
    "Interview": "smarter-interview",
    "LLMHost": "smarter-llmhost",
    "LLMHostCompute": "smarter-llmhost",
    "MCPClient": "smarter-mcpclient",
    "Orchestrator": "smarter-orchestrator",
    "Provider": "smarter-provider",
    "Proxy": "smarter-proxy",
    "Vectorsearch": "smarter-vectorsearch",
    "Vectorstore": "smarter-vectorstore",
}
"""The documentation page of each kind, by the kind's value.

Kinds of one family may share a page.
"""

SUMMARIES: dict[str, str] = {
    "StaticPlugin": "A tool that gives the LLM facts that are written in the manifest itself.",
    "Plugin": "The former name of the kind StaticPlugin.",
    "ApiPlugin": "A tool that calls a web api, through an ApiConnection, and gives the LLM its response.",
    "SkillPlugin": (
        "A tool that gives the LLM an Agent Skill: instructions for a task, which it loads when it needs them."
    ),
    "SqlPlugin": "A tool that queries a database, or changes its data, through a SqlConnection.",
    "WebsearchPlugin": (
        "A tool that searches the web and reads web pages, and gives the LLM their text with its sources."
    ),
    "ImageSearchPlugin": "A tool that searches the web for images, and gives the LLM their urls to show in the chat.",
    "FileLibraryPlugin": (
        "A tool that finds files, such as images, slides or documents, and shows or links them in the chat."
    ),
    "ApiConnection": "How to reach a web api: its root url, its credentials, and any network proxy.",
    "SqlConnection": "How to reach a SQL database that exists already: its engine, address, login and pool.",
    "Database": "A MariaDB database that the platform creates, backs up and keeps for one application.",
    "FileStore": "A private folder that the platform creates and keeps for the text files that an application makes.",
    "Account": (
        "An organization, or a part of one, such as a company, a department or a course: the owner of its resources."
    ),
    "AuthToken": "A Smarter api key, with which a program calls the Smarter API, an LLMClient or a Proxy.",
    "SmarterAuthToken": "The former name of the kind AuthToken.",
    "Budget": "Spending limits, in US dollars or tokens, that the platform enforces on the resources that it lists.",
    "User": "A person who signs in to the platform, a member of one or more accounts.",
    "Secret": (
        "A credential, such as a password or an api key, that is stored encrypted, and that other resources name."
    ),
    "Guardrail": "A rule that inspects the text between people, an LLM and its tools, and acts on what it finds.",
    "Prompt": "A chat session: one conversation with an LLMClient, and its history.",
    "LLMClient": (
        "An AI application that people or programs talk to: an LLM with its instructions, tools, rules and "
        "chat window."
    ),
    "CustomDomain": "A domain name of your own, from which LLMClients and Proxies are served over https.",
    "Catalog": "What a business sells: its items, the choices that each offers, and their exact prices.",
    "Interview": "A structured conversation, whose steps, order and scoring Smarter controls rather than the LLM.",
    "LLMHost": "A model that you run yourself, on the platform's Kubernetes cluster, rather than at an LLM provider.",
    "LLMHostCompute": "A kind of node, with or without GPUs, and its node group, that LLMHosts run on.",
    "MCPClient": "A connection to one remote MCP server, whose tools an LLMClient offers to its LLM.",
    "Orchestrator": "Several LLMClients that work together on one objective, by a declared strategy.",
    "Provider": (
        "An LLM provider's api, e.g. OpenAI's or Anthropic's: its address, and the Secret that holds its api key."
    ),
    "Proxy": "A governed route to an LLM provider's own api, for applications that Smarter doesn't run.",
    "Vectorsearch": (
        "A tool that searches a Vectorstore's documents by meaning, and gives the LLM the passages that it finds."
    ),
    "Vectorstore": "A vector database of your documents, so that an LLM can answer from them.",
}
"""What each kind is, in one sentence, by the kind's value.

It is also the first line of the member's docstring, which Python doesn't keep at run time.
"""

__all__ = ["CONTRACT_URL", "DOCS_PAGES", "DOCS_SOURCE", "DOCS_URL", "SUMMARIES"]
