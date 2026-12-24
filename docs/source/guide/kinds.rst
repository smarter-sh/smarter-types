SAM Kinds and the Apply Order
=============================

The kinds
---------

:class:`~smarter_types.kinds.SAMKinds` has one member for every kind of Smarter
Application Manifest: plugins, connections, account resources (accounts,
users, api keys, secrets, guardrails, budgets), prompt resources (LLMClients,
LLMHosts, MCPClients, custom domains, interviews, orchestrators), providers, proxies, and
vector stores. Its class methods read and group them:

.. code-block:: python

    from smarter_types import SAMKinds

    SAMKinds.all()                          # every kind's value
    SAMKinds.str_to_kind("llmclient")       # "LLMClient"
    SAMKinds.plural("ApiConnection")        # "ApiConnections"
    SAMKinds.all_plugins()                  # [SAMKinds.STATIC_PLUGIN, SAMKinds.API_PLUGIN, ...]
    SAMKinds.all_connections()              # [SAMKinds.API_CONNECTION, SAMKinds.SQL_CONNECTION]

:meth:`~smarter_types.kinds.SAMKinds.plural` pluralizes only the final
CamelCase word, so ``ApiConnection`` becomes ``ApiConnections``.

Apps
----

Each kind belongs to one app: the family of kinds that make up one feature.
Most apps have a single kind, which names them. The Connection app has the
ApiConnection and SqlConnection kinds, the LLMHost app has LLMHost and
LLMHostCompute, and the LLMTool app has every kind of plugin. The Smarter
platform turns an app on or off as a whole, so an operator who turns off
Connections turns off both kinds of connection.

.. code-block:: python

    from smarter_types import SAMKinds

    SAMKinds.app_of("LLMHostCompute").name  # "LLMHost"
    for app in SAMKinds.apps():
        print(app.name, [kind.value for kind in app.kinds])

Plugins
-------

A plugin manifest names what it is twice, in its ``kind`` and its
``metadata.pluginClass``, and keeps its configuration under a key of ``spec``
that depends on its kind:

.. code-block:: yaml

    kind: SqlPlugin
    metadata:
      pluginClass: sql
    spec:
      connection: stackademy_sql
      sqlData: ...

:meth:`~smarter_types.kinds.SAMKinds.plugins` gives each kind of plugin with
those two words, as a :class:`~smarter_types.kinds.SAMPlugin`, and
:class:`~smarter_types.kinds.SAMPluginClasses` enumerates the plugin classes.
Look a plugin up by either one:

.. code-block:: python

    from smarter_types import SAMKinds

    SAMKinds.plugin("SqlPlugin").plugin_class.value  # "sql"
    SAMKinds.plugin("SqlPlugin").data_key            # "sqlData"
    SAMKinds.plugin_of_class("filelibrary").kind     # SAMKinds.FILE_LIBRARY_PLUGIN

The apply order
---------------

SAM resources refer to one another **by name**. A SqlPlugin's
``spec.connection`` is the name of a SqlConnection, and a SqlConnection's
``password`` is the name of a Secret. The platform resolves each name when it
applies a manifest, so the resource that is named must already exist. A set of
manifests, such as a project in a git repository, can only be applied in an
order where every resource comes after the resources that it names.

:meth:`~smarter_types.kinds.SAMKinds.apply_order` is that order, for every
kind, and :meth:`~smarter_types.kinds.SAMKinds.apply_rank` is a kind's position
in it. A kind that isn't a SAM kind ranks last. Sort by it:

.. code-block:: python

    from pathlib import Path

    import yaml

    from smarter_types import SAMKinds

    manifests = [yaml.safe_load(p.read_text()) for p in Path("manifests").glob("*.yaml")]
    for manifest in sorted(manifests, key=lambda m: SAMKinds.apply_rank(m["kind"])):
        apply(manifest)  # e.g. the SDK's client, or the smarter cli

``sorted()`` is stable, so manifests of the same kind keep their order.
Accounts come first, because everything belongs to one; Secrets come next,
before everything that names a Secret, Users included; Databases and FileStores come before the
plugins that read them; Catalogs come before the order Interviews that name them;
LLMClients come after the Plugins, Guardrails, MCPClients, Interviews and CustomDomains they name; and Budgets come last, because they can
name nearly any kind of resource. The docstring of
:meth:`~smarter_types.kinds.SAMKinds.apply_order` gives every kind's place,
and why.

Adding a kind
-------------

A new kind is a member of ``SAMKinds`` **and** a deliberate place in
``apply_order()``: after every kind its manifests may name, and before every
kind that may name it. The tests fail until both exist. A new kind of plugin
also needs its row in ``SAMKinds.plugins()``, with a new member of
``SAMPluginClasses``. Then:

#. Release smarter-types (a ``feat`` commit makes a minor release).
#. Raise the platform's and the SDK's minimum version of ``smarter-types`` to
   that release, and add the kind's broker and model there.
