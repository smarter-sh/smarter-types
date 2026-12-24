"""Test smarter_types.kinds: SAMKinds and the order in which manifests are applied."""

import pytest

from smarter_types import (
    SAMApp,
    SAMKinds,
    SAMPlugin,
    SAMPluginClasses,
    SmarterTypesValueError,
)


def test_values_are_unique():
    """No two members share a value."""
    assert len(SAMKinds.all()) == len(set(SAMKinds.all())) == len(SAMKinds)


def test_lookup_by_value():
    """A member is looked up by its value, and its str() is its value."""
    assert SAMKinds("Secret") is SAMKinds.SECRET
    assert SAMKinds("Plugin") is SAMKinds.STATIC_PLUGIN
    assert SAMKinds("SmarterAuthToken") is SAMKinds.AUTH_TOKEN
    assert str(SAMKinds.LLM_CLIENT) == "LLMClient"


@pytest.mark.parametrize(
    ("text", "kind"),
    [("sqlplugin", "SqlPlugin"), ("LLMCLIENT", "LLMClient"), (b"secret", "Secret"), ("Plugin", "Plugin")],
)
def test_str_to_kind(text, kind):
    """A kind is found in any case, from str or bytes."""
    assert SAMKinds.str_to_kind(text) == kind


def test_str_to_kind_invalid():
    """A string that isn't a kind is an error, and anything that isn't a string is None."""
    with pytest.raises(SmarterTypesValueError, match="NoSuchKind"):
        SAMKinds.str_to_kind("NoSuchKind")
    with pytest.raises(ValueError):
        SAMKinds.str_to_kind("NoSuchKind")
    assert SAMKinds.str_to_kind(None) is None


@pytest.mark.parametrize(
    ("kind", "plural"),
    [
        (SAMKinds.API_CONNECTION, "ApiConnections"),
        ("vectorsearch", "Vectorsearches"),
        ("LLMClient", "LLMClients"),
        ("Proxy", "Proxies"),
        ("SmarterAuthToken", "SmarterAuthTokens"),
    ],
)
def test_plural(kind, plural):
    """Only a kind's last word is pluralized."""
    assert SAMKinds.plural(kind) == plural


def test_plural_invalid():
    """A value that isn't a kind has no plural."""
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.plural("NoSuchKind")
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.plural(None)


def test_plugins_and_connections():
    """The plugins and connections are the members whose kinds end in Plugin and Connection."""
    assert {kind.value for kind in SAMKinds.all_plugins()} == {
        kind for kind in SAMKinds.all() if kind.endswith("Plugin")
    }
    assert {kind.value for kind in SAMKinds.all_connections()} == {
        kind for kind in SAMKinds.all() if kind.endswith("Connection")
    }


def test_tables_are_built_once():
    """The tables of kinds are cached: every call returns the same tuple."""
    assert SAMKinds.apps() is SAMKinds.apps()
    assert SAMKinds.plugins() is SAMKinds.plugins()
    assert SAMKinds.apply_order() is SAMKinds.apply_order()


def test_all_plugins_is_a_new_list():
    """All_plugins() returns a new list each time, so that a caller who changes one can't change the next."""
    plugins = SAMKinds.all_plugins()
    plugins.clear()
    assert SAMKinds.all_plugins()


def test_every_kind_has_one_app():
    """Every kind belongs to exactly one app, and the apps are named once each, in alphabetical order."""
    apps = SAMKinds.apps()
    assert all(isinstance(app, SAMApp) for app in apps)
    kinds = [kind.value for app in apps for kind in app.kinds]
    assert sorted(kinds) == sorted(SAMKinds.all())
    names = [app.name for app in apps]
    assert names == sorted(names, key=str.lower)
    assert len({name.lower() for name in names}) == len(names)
    assert all(app.kinds for app in apps)


@pytest.mark.parametrize(
    "kind, app",
    [
        ("SqlConnection", "Connection"),
        ("apiconnection", "Connection"),
        ("LLMHostCompute", "LLMHost"),
        ("FileLibraryPlugin", "LLMTool"),
        ("Budget", "Account"),
        ("SmarterAuthToken", "SmarterAuthToken"),
        ("Vectorsearch", "VectorSearch"),
    ],
)
def test_app_of(kind, app):
    """A kind's app is found by the kind, in any case."""
    assert SAMKinds.app_of(kind).name == app
    assert SAMKinds.app_of(SAMKinds.str_to_kind(kind)).name == app


def test_app_of_invalid():
    """A value that isn't a kind has no app."""
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.app_of("NoSuchKind")


def test_every_plugin_has_a_row():
    """Every kind of plugin, and every plugin class, has one row of plugins()."""
    rows = SAMKinds.plugins()
    assert all(isinstance(row, SAMPlugin) for row in rows)
    kinds = [row.kind for row in rows]
    assert sorted(kind.value for kind in kinds) == sorted(kind for kind in SAMKinds.all() if kind.endswith("Plugin"))
    assert SAMKinds.all_plugins() == kinds
    plugin_classes = [row.plugin_class for row in rows]
    assert sorted(plugin_class.value for plugin_class in plugin_classes) == sorted(SAMPluginClasses.all())
    data_keys = [row.data_key for row in rows]
    assert len(set(data_keys)) == len(data_keys)


@pytest.mark.parametrize(
    "kind, plugin_class, data_key",
    [
        ("Plugin", "static", "data"),
        ("ApiPlugin", "api", "apiData"),
        ("SkillPlugin", "skill", "skillData"),
        ("SqlPlugin", "sql", "sqlData"),
        ("WebsearchPlugin", "websearch", "websearchData"),
        ("ImageSearchPlugin", "imagesearch", "imageSearchData"),
        ("FileLibraryPlugin", "filelibrary", "fileLibraryData"),
    ],
)
def test_plugin(kind, plugin_class, data_key):
    """A plugin is found by its kind, in any case, or by its plugin class, with the words its manifests use."""
    expected = SAMPlugin(SAMKinds(kind), SAMPluginClasses(plugin_class), data_key)
    assert SAMKinds.plugin(kind) == expected
    assert SAMKinds.plugin(kind.lower()) == expected
    assert SAMKinds.plugin(SAMKinds(kind)) == expected
    assert SAMKinds.plugin_of_class(plugin_class) == expected
    assert SAMKinds.plugin_of_class(plugin_class.upper()) == expected
    assert SAMKinds.plugin_of_class(SAMPluginClasses(plugin_class)) == expected


def test_plugin_invalid():
    """A kind that isn't a plugin, and a value that isn't a plugin class, have no row."""
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.plugin(SAMKinds.SECRET)
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.plugin("NoSuchKind")
    with pytest.raises(SmarterTypesValueError):
        SAMKinds.plugin_of_class("nosuchclass")


def test_plugin_class_choices():
    """The plugin classes' choices are each value twice, in the order of plugins()."""
    choices = SAMPluginClasses.choices()
    expected = [(row.plugin_class.value, row.plugin_class.value) for row in SAMKinds.plugins()]
    assert choices == expected


def test_every_kind_has_a_place_in_the_order():
    """Each kind is in the apply order, once, so that a new kind gets a deliberate place."""
    assert sorted(SAMKinds.apply_order()) == sorted(SAMKinds.all())


@pytest.mark.parametrize(
    ("dependency", "dependent"),
    [
        ("Account", "User"),
        ("Account", "Secret"),
        ("Secret", "User"),
        ("User", "SmarterAuthToken"),
        ("SmarterAuthToken", "LLMClient"),
        ("Secret", "Provider"),
        ("Secret", "SqlConnection"),
        ("Secret", "ApiConnection"),
        ("Secret", "MCPClient"),
        ("Provider", "Proxy"),
        ("Provider", "Guardrail"),
        ("Provider", "Vectorstore"),
        ("LLMHostCompute", "LLMHost"),
        ("SqlConnection", "SqlPlugin"),
        ("Database", "SqlConnection"),
        ("FileStore", "FileLibraryPlugin"),
        ("ApiConnection", "ApiPlugin"),
        ("Vectorstore", "Vectorsearch"),
        ("SqlPlugin", "LLMClient"),
        ("ApiPlugin", "LLMClient"),
        ("MCPClient", "LLMClient"),
        ("Guardrail", "LLMClient"),
        ("CustomDomain", "Proxy"),
        ("CustomDomain", "LLMClient"),
        ("Interview", "LLMClient"),
        ("Catalog", "Interview"),
        ("Secret", "FileLibraryPlugin"),
        ("FileLibraryPlugin", "LLMClient"),
        ("LLMClient", "Prompt"),
        ("LLMClient", "Orchestrator"),
        ("LLMClient", "Budget"),
    ],
)
def test_dependencies_come_first(dependency, dependent):
    """Each kind comes after the kinds that its manifests name."""
    assert SAMKinds.apply_rank(dependency) < SAMKinds.apply_rank(dependent)


def test_budget_is_last():
    """A Budget can name nearly any kind, so it is applied last."""
    assert SAMKinds.apply_order()[-1] == SAMKinds.BUDGET.value


def test_apply_rank():
    """A kind is a member or its value, in any case; any other kind is applied last."""
    assert SAMKinds.apply_rank(SAMKinds.SECRET) == SAMKinds.apply_order().index("Secret")
    assert SAMKinds.apply_rank("secret") == SAMKinds.apply_rank("Secret")
    assert SAMKinds.apply_rank("NoSuchKind") == len(SAMKinds.apply_order())


def test_sorting_manifests():
    """Manifests sort into the apply order, with unknown kinds last."""
    manifests = [{"kind": kind} for kind in ("Budget", "LLMClient", "NoSuchKind", "SqlPlugin", "Secret")]
    ordered = sorted(manifests, key=lambda m: SAMKinds.apply_rank(m["kind"]))
    assert [m["kind"] for m in ordered] == ["Secret", "SqlPlugin", "LLMClient", "Budget", "NoSuchKind"]
