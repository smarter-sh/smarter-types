"""The kinds of plugin, and the words that their manifests use for them."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from smarter_types.enum import SmarterEnumAbstract

if TYPE_CHECKING:
    # sam_kinds.py imports this module, so importing it here at run time would be circular.
    from .sam_kinds import SAMKinds


class SAMPluginClasses(SmarterEnumAbstract):
    """
    The classes of plugin: the values of a plugin manifest's ``metadata.pluginClass``.

    Each kind of plugin has one class, and :meth:`SAMKinds.plugins` pairs them.

    .. code-block:: python

        from smarter_types import SAMPluginClasses

        SAMPluginClasses.FILE_LIBRARY.value  # "filelibrary"
    """

    STATIC = "static"
    """A :attr:`SAMKinds.STATIC_PLUGIN_V2`, or the deprecated :attr:`SAMKinds.STATIC_PLUGIN`."""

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
        return [(plugin_class.value, plugin_class.value) for plugin_class in cls]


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


def plugins_table(kinds: type[SAMKinds]) -> tuple[SAMPlugin, ...]:
    """
    Return the rows of :meth:`SAMKinds.plugins`, in the order of :class:`SAMPluginClasses`, deprecated kinds last.

    :param kinds: The :class:`~smarter_types.kinds.SAMKinds` class.
    :type kinds: type[SAMKinds]
    :returns: One row for each kind of plugin.
    :rtype: tuple[SAMPlugin, ...]
    """
    return (
        SAMPlugin(kinds.STATIC_PLUGIN_V2, SAMPluginClasses.STATIC, "data"),
        SAMPlugin(kinds.API_PLUGIN, SAMPluginClasses.API, "apiData"),
        SAMPlugin(kinds.SKILL_PLUGIN, SAMPluginClasses.SKILL, "skillData"),
        SAMPlugin(kinds.SQL_PLUGIN, SAMPluginClasses.SQL, "sqlData"),
        SAMPlugin(kinds.WEBSEARCH_PLUGIN, SAMPluginClasses.WEBSEARCH, "websearchData"),
        SAMPlugin(kinds.IMAGE_SEARCH_PLUGIN, SAMPluginClasses.IMAGE_SEARCH, "imageSearchData"),
        SAMPlugin(kinds.FILE_LIBRARY_PLUGIN, SAMPluginClasses.FILE_LIBRARY, "fileLibraryData"),
        # deprecated. SAMKinds.plugin_of_class() returns the first row of a class, so this one follows StaticPlugin's.
        SAMPlugin(kinds.STATIC_PLUGIN, SAMPluginClasses.STATIC, "data"),
    )


__all__ = ["SAMPlugin", "SAMPluginClasses", "plugins_table"]
