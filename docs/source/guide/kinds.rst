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
    SAMKinds.all_plugins()                  # [SAMKinds.STATIC_PLUGIN_V2, SAMKinds.API_PLUGIN, ...]
    SAMKinds.all_connections()              # [SAMKinds.API_CONNECTION, SAMKinds.SQL_CONNECTION]

:meth:`~smarter_types.kinds.SAMKinds.plural` pluralizes only the final
CamelCase word, so ``ApiConnection`` becomes ``ApiConnections``.

The :doc:`reference </reference/kinds>` describes what each kind is for, and
where to read on: its page on `docs.smarter.sh <https://docs.smarter.sh/smarter-resources.html>`__,
the platform's modules that implement it, its JSON Schema and an example
manifest, and the kinds that it refers to. Start there to choose the kinds of an
application, and read their pages before writing a manifest.

Each member has those links in code too:

.. code-block:: python

    SAMKinds.SECRET.docs_url      # https://docs.smarter.sh/smarter-resources/smarter-secret.html
    SAMKinds.SECRET.docs_source   # docs/source/smarter-resources/smarter-secret.rst, in the platform's repository
    SAMKinds.SECRET.schema_url    # the JSON Schema of its manifest, on GitHub
    SAMKinds.SECRET.example_url   # a complete example manifest, on GitHub
    SAMKinds.SECRET.summary       # what it is, in one sentence, e.g. for a menu or an AI agent's prompt

References
----------

A manifest refers to other resources by name. Each kind lists the fields of its
``spec`` that do, and the kinds that each field may name:

.. code-block:: python

    SAMKinds.SQL_PLUGIN.references["connection"]  # (SAMKinds.SQL_CONNECTION, SAMKinds.DATABASE)
    SAMKinds.FILE_STORE.referenced_by             # (SAMKinds.FILE_LIBRARY_PLUGIN,)

A field's path passes through lists without saying so:
``config.harnesses.llmClientName`` is that field of each item of
``config.harnesses``. :meth:`~smarter_types.kinds.SAMKinds.all_references` has the
fields of every kind, so a program can check a project's manifests for a name
that nothing declares, or draw how its resources depend on one another.

Deprecated kinds
----------------

A kind that is to be removed says so for some time first. Its ``deprecation`` is
a :class:`~smarter_types.kinds.SAMDeprecation`, and None for every other kind:

.. code-block:: python

    deprecation = SAMKinds("Plugin").deprecation
    if deprecation:
        print(f"Use {deprecation.replaced_by} instead, before {deprecation.removal_on}.")

A deprecated kind works as before until it is removed. Two kinds are deprecated, because their names
don't follow from their members' names, as those of all other kinds do:

=====================  ==============  =============  ===========
Deprecated kind        Use instead     Deprecated on  Removal on
=====================  ==============  =============  ===========
``Plugin``             StaticPlugin    2027-01-01     2028-01-01
``SmarterAuthToken``   AuthToken       2027-01-01     2028-01-01
=====================  ==============  =============  ===========

Each pair declares the same resource, and its manifests differ only in ``kind``. ``SAMKinds.STATIC_PLUGIN``
and ``SAMKinds.AUTH_TOKEN`` keep their values until the removal, so the new kinds have the members
``STATIC_PLUGIN_V2`` and ``AUTH_TOKEN_V2`` until then.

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
LLMClients come after the Plugins, Guardrails, MCPClients, Interviews and CustomDomains they name; Proxies come after their Guardrails and CustomDomains; and Budgets come last, because they can
name nearly any kind of resource. The docstring of
:func:`~smarter_types.kinds.apply_order.apply_order_table` gives every kind's place,
and why.

Adding a kind
-------------

A new kind is a member of ``SAMKinds`` **and** a deliberate place in
``apply_order()``: after every kind its manifests may name, and before every
kind that may name it. The tests check that place against ``all_references()``. Its docstring ends with the same breadcrumbs as the
others': **Docs**, **App**, **Broker**, **Refers to** and **Referred to by**. Its page also goes in
``DOCS_PAGES``, for ``docs_url`` and ``docs_source``, its docstring's first line in ``SUMMARIES``, and the fields
that name other resources in ``references.py``. Each of these has a module in ``smarter_types/kinds/``. The tests fail until all of these exist. A new kind of plugin
also needs its row in ``SAMKinds.plugins()``, with a new member of
``SAMPluginClasses``. Then:

#. Release smarter-types (a ``feat`` commit makes a minor release).
#. Raise the platform's and the SDK's minimum version of ``smarter-types`` to
   that release, and add the kind's broker and model there.
