"""
The kinds of Smarter Application Manifest (SAM).

:class:`SAMKinds` is the single definition of which kinds exist. The Smarter platform, its Python
SDK and every other enumeration of kinds, such as
:class:`~smarter_types.journal.SmarterJournalThings`, take their kinds from it.

**How to read a kind's docstring.** It says what the kind is for, then ends with a list of five labels. These are
:attr:`SAMKinds.API_PLUGIN`'s:

- **Docs:** the kind's page on https://docs.smarter.sh/.
- **App:** the Python package of the Smarter platform that implements the kind.
- **Broker:** the class in that package that applies, describes and deletes resources of the kind.
- **Refers to:** ApiConnection, Provider. The other kinds of resource that an ApiPlugin's manifest can point to. A
  manifest points to a resource by writing its name in a field of ``spec``. The ApiPlugin below refers to an
  ApiConnection, the one whose ``metadata.name`` is ``weather_api``:

  .. code-block:: yaml

      kind: ApiPlugin
      metadata:
        name: get_weather
      spec:
        connection: weather_api

- **Referred to by:** LLMClient, Catalog. The reverse: the kinds whose manifests can point to an ApiPlugin. An
  LLMClient does so by listing ``get_weather`` in its ``spec.plugins``.

A resource must exist before another one can refer to it, so these two labels also decide the order in which manifests
are applied. See :meth:`SAMKinds.apply_order`. :attr:`SAMKinds.references` gives the exact fields.

**The modules.** Import from ``smarter_types`` or ``smarter_types.kinds``. Inside, each subject has its own module:

- ``sam_kinds.py``: :class:`SAMKinds`, with every kind and its docstring.
- ``links.py``: each kind's documentation page and summary.
- ``apps.py``: which kinds make up each app.
- ``plugins.py``: the kinds of plugin, and the words that their manifests use.
- ``references.py``: which fields of each kind refer to which kinds.
- ``apply_order.py``: the order in which to apply manifests, and why.
- ``deprecations.py``: the deprecated kinds.
"""

from __future__ import annotations

from .apps import SAMApp
from .deprecations import SAMDeprecation
from .plugins import SAMPlugin, SAMPluginClasses
from .sam_kinds import SAMKinds

__all__ = ["SAMApp", "SAMDeprecation", "SAMKinds", "SAMPlugin", "SAMPluginClasses"]
