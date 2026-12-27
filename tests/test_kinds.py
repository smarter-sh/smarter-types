"""Test smarter_types.kinds: SAMKinds and the order in which manifests are applied."""

import ast
import datetime
import inspect
import re

import pytest

from smarter_types import (
    SAMApp,
    SAMDeprecation,
    SAMKinds,
    SAMPlugin,
    SAMPluginClasses,
    SmarterTypesValueError,
)
from smarter_types.kinds.links import DOCS_PAGES, SUMMARIES


def test_values_are_unique():
    """No two members share a value."""
    assert len(SAMKinds.all()) == len(set(SAMKinds.all())) == len(SAMKinds)


def member_docstrings() -> dict[str, str]:
    """Return the docstring below each member of SAMKinds, by the member's name, from the source code."""
    class_def = ast.parse(inspect.getsource(SAMKinds)).body[0]
    assert isinstance(class_def, ast.ClassDef)
    docstrings = {}
    for statement, following in zip(class_def.body, class_def.body[1:]):
        if not isinstance(statement, ast.Assign) or not isinstance(following, ast.Expr):
            continue
        target = statement.targets[0]
        if isinstance(target, ast.Name) and isinstance(following.value, ast.Constant):
            docstrings[target.id] = str(following.value.value)
    return docstrings


def kinds_text(kinds, own_kind):
    """The kinds as a docstring lists them, e.g. ``Provider, every kind of plugin, other LLMClients``."""
    plugins = SAMKinds.all_plugins()
    has_every_plugin = set(plugins) <= set(kinds)
    words = []
    for kind in kinds:
        if kind is own_kind:
            words.append(f"other {SAMKinds.plural(kind)}")
        elif has_every_plugin and kind in plugins:
            if kind is plugins[0]:
                words.append("every kind of plugin")
        else:
            words.append(kind.value)
    return ", ".join(words) or "nothing"


def named_kinds(kind):
    """The kinds that a kind may name, each once, in the order of its fields."""
    return list(dict.fromkeys(named for kinds in kind.references.values() for named in kinds))


@pytest.mark.parametrize("kind", list(SAMKinds))
def test_docstrings_agree_with_the_references(kind):
    """The kinds that a docstring refers to, and is referred to by, are those of all_references()."""
    names = kinds_text(named_kinds(kind), kind)
    if kind is SAMKinds.BUDGET:
        names = "nearly every kind, so it is applied last"
    named_by = kinds_text([other for other in kind.referenced_by if other is not SAMKinds.BUDGET], kind)
    if kind.referenced_by == (SAMKinds.BUDGET,):
        named_by = "only Budgets"
    # a long list continues on an indented line.
    docstring = re.sub(r"\s+", " ", member_docstrings()[kind.name])
    assert docstring.rstrip().endswith(f"- **Refers to:** {names} - **Referred to by:** {named_by}")


@pytest.mark.parametrize("kind", list(SAMKinds))
def test_apply_order_agrees_with_the_references(kind):
    """Each kind is applied after every other kind that its manifests may name."""
    for path, kinds in kind.references.items():
        for named in kinds:
            if named is not kind:
                assert SAMKinds.apply_rank(named) < SAMKinds.apply_rank(kind), f"{kind}.spec.{path} names {named}"


def test_references():
    """The fields that name other resources, by path, and the reverse.

    Nobody can change the shared table.
    """
    assert SAMKinds.SQL_PLUGIN.references["connection"] == (SAMKinds.SQL_CONNECTION, SAMKinds.DATABASE)
    assert SAMKinds.LLM_CLIENT.references["plugins"] == tuple(SAMKinds.all_plugins())
    assert not SAMKinds.SECRET.references
    assert SAMKinds.FILE_STORE.referenced_by == (SAMKinds.FILE_LIBRARY_PLUGIN,)
    assert SAMKinds.LLM_CLIENT in SAMKinds.LLM_CLIENT.referenced_by
    assert SAMKinds.BUDGET.referenced_by == ()
    assert list(SAMKinds.all_references()) == list(SAMKinds)
    with pytest.raises(TypeError):
        SAMKinds.SECRET.references["x"] = ()


@pytest.mark.parametrize("kind", list(SAMKinds))
def test_summary(kind):
    """A kind's summary is the first line of its docstring: one plain sentence."""
    first_line = member_docstrings()[kind.name].split("\n\n")[0]
    assert re.sub(r"\s+", " ", first_line) == kind.summary
    assert kind.summary.endswith(".")
    assert "`" not in kind.summary


def test_every_kind_has_a_summary():
    """The table has a row for each kind, and no other."""
    assert set(SUMMARIES) == set(SAMKinds.all())


def test_deprecation(monkeypatch):
    """A deprecated kind says when, until when, and what replaces it.

    It is still a kind.
    """
    assert SAMKinds("Plugin").deprecation.replaced_by.value == "StaticPlugin"
    assert SAMKinds("SmarterAuthToken").deprecation.replaced_by.value == "AuthToken"
    assert SAMKinds.USER.deprecation is None
    row = SAMDeprecation(datetime.date(2027, 1, 15), datetime.date(2028, 1, 15), SAMKinds.SECRET)
    monkeypatch.setattr(SAMKinds, "deprecations", lambda: {SAMKinds.USER: row})
    assert SAMKinds.USER.deprecation == row
    assert SAMKinds.SECRET.deprecation is None
    assert SAMKinds("User") is SAMKinds.USER


def test_a_deprecated_kind_is_the_same_resource_as_its_replacement():
    """The two names of a kind may refer to the same kinds, and be referred to, applied and documented alike."""
    for kind, row in SAMKinds.deprecations().items():
        new = row.replaced_by
        assert kind.references == new.references
        assert kind.referenced_by == new.referenced_by
        assert kind.docs_url == new.docs_url
        assert SAMKinds.app_of(kind) == SAMKinds.app_of(new)
        assert SAMKinds.apply_rank(kind) == SAMKinds.apply_rank(new) + 1


def test_every_kind_is_named_after_its_member():
    """A kind's name is its member's in CamelCase, except for a deprecated kind, whose replacement has a _V2 member."""
    for kind in SAMKinds:
        if kind.deprecation:
            continue
        name = kind.name.removesuffix("_V2").replace("_", "")
        assert kind.value.upper() == name


def test_deprecated_kinds_are_removed_on_time():
    """From a deprecated kind's removal date, this fails: remove the kind, or choose a later date."""
    for kind, row in SAMKinds.deprecations().items():
        assert row.deprecated_on < row.removal_on
        assert row.replaced_by is not kind
        assert row.replaced_by.deprecation is None
        assert datetime.date.today() < row.removal_on, f"{kind} was to be removed on {row.removal_on}"


@pytest.mark.parametrize("name", [kind.name for kind in SAMKinds])
def test_every_kind_has_breadcrumbs(name):
    """Each kind's docstring says where its documentation and its implementation are, and which kinds it refers to."""
    docstring = member_docstrings()[name]
    assert re.search(r"- \*\*Docs:\*\* https://docs\.smarter\.sh/smarter-resources/[\w/-]+\.html", docstring)
    app = re.search(r"- \*\*App:\*\* ``(smarter\.apps\.(?:core|backoffice|frontoffice)\.\w+)``", docstring)
    assert app is not None
    assert f"- **Broker:** ``{app.group(1)}.manifest.brokers." in docstring
    assert "- **Refers to:** " in docstring
    assert "- **Referred to by:** " in docstring


@pytest.mark.parametrize("kind", list(SAMKinds))
def test_every_kind_has_links(kind):
    """Each kind's links are in code, and its docstring gives the same documentation page."""
    assert f"- **Docs:** {kind.docs_url}" in member_docstrings()[kind.name]
    assert kind.schema_url.endswith(f"/contract/sam/{kind.value}.schema.json")
    assert kind.example_url.endswith(f"/contract/sam/{kind.value}.example.json")


def test_links():
    """The links are whole urls, and are not members of the enumeration."""
    folder = (
        "https://raw.githubusercontent.com/smarter-sh/smarter/main/smarter/smarter/apps/backoffice/api/v1/contract/sam"
    )
    assert SAMKinds.SECRET.docs_url == "https://docs.smarter.sh/smarter-resources/smarter-secret.html"
    assert SAMKinds.SECRET.docs_source == "docs/source/smarter-resources/smarter-secret.rst"
    assert SAMKinds.STATIC_PLUGIN.docs_url == "https://docs.smarter.sh/smarter-resources/llmtool/plugin/static.html"
    assert SAMKinds.STATIC_PLUGIN.schema_url == f"{folder}/Plugin.schema.json"
    assert SAMKinds.STATIC_PLUGIN.example_url == f"{folder}/Plugin.example.json"
    assert set(DOCS_PAGES) == set(SAMKinds.all())


def test_lookup_by_value():
    """A member is looked up by its value, and its str() is its value."""
    assert SAMKinds("Secret") is SAMKinds.SECRET
    assert SAMKinds("Plugin") is SAMKinds.STATIC_PLUGIN
    assert SAMKinds("StaticPlugin") is SAMKinds.STATIC_PLUGIN_V2
    assert SAMKinds("SmarterAuthToken") is SAMKinds.AUTH_TOKEN
    assert SAMKinds("AuthToken") is SAMKinds.AUTH_TOKEN_V2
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
        ("AuthToken", "AuthTokens"),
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
        ("AuthToken", "SmarterAuthToken"),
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
    """Every kind of plugin has one row of plugins(), and so has every plugin class, apart from deprecated kinds."""
    rows = SAMKinds.plugins()
    assert all(isinstance(row, SAMPlugin) for row in rows)
    kinds = [row.kind for row in rows]
    assert sorted(kind.value for kind in kinds) == sorted(kind for kind in SAMKinds.all() if kind.endswith("Plugin"))
    assert SAMKinds.all_plugins() == kinds
    current_rows = [row for row in rows if row.kind.deprecation is None]
    plugin_classes = [row.plugin_class for row in current_rows]
    assert sorted(plugin_class.value for plugin_class in plugin_classes) == sorted(SAMPluginClasses.all())
    data_keys = [row.data_key for row in current_rows]
    assert len(set(data_keys)) == len(data_keys)


@pytest.mark.parametrize(
    "kind, plugin_class, data_key",
    [
        ("StaticPlugin", "static", "data"),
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


def test_deprecated_plugin():
    """The deprecated kind Plugin has the words of StaticPlugin, whose class is found as a StaticPlugin."""
    assert SAMKinds.plugin("Plugin") == SAMPlugin(SAMKinds.STATIC_PLUGIN, SAMPluginClasses.STATIC, "data")
    assert SAMKinds.plugin_of_class("static").kind is SAMKinds.STATIC_PLUGIN_V2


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
    expected = []
    for row in SAMKinds.plugins():
        if row.kind.deprecation is None:
            expected.append((row.plugin_class.value, row.plugin_class.value))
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
        ("User", "AuthToken"),
        ("AuthToken", "LLMClient"),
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
        ("Guardrail", "Proxy"),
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
