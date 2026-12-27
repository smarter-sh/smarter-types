"""The kinds that are deprecated, until when they work, and what replaces them."""

from __future__ import annotations

import datetime
from collections.abc import Mapping
from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    # sam_kinds.py imports this module, so importing it here at run time would be circular.
    from .sam_kinds import SAMKinds


class SAMDeprecation(NamedTuple):
    """The deprecation of a kind: it still works, but nobody maintains it, and it is to be removed.

    :attr:`SAMKinds.deprecation` returns a kind's.
    """

    deprecated_on: datetime.date
    """The day on which the kind was deprecated, and its maintenance stopped."""

    removal_on: datetime.date
    """The day from which the kind may be removed."""

    replaced_by: SAMKinds
    """The kind to use instead."""


def deprecations_table(kinds: type[SAMKinds]) -> Mapping[SAMKinds, SAMDeprecation]:
    """
    Return the table of :meth:`SAMKinds.deprecations`.

    To deprecate a kind, add its replacement first, then a row here, e.g. of a kind ``OLD``:

    .. code-block:: python

        kinds.OLD: SAMDeprecation(
            deprecated_on=datetime.date(2027, 1, 15),
            removal_on=datetime.date(2028, 1, 15),
            replaced_by=kinds.NEW,
        )

    A deprecated kind keeps its value and its behavior, so deprecating one breaks nothing. Removing it does. The
    tests fail from ``removal_on``, as the reminder to remove it, or to choose a later date.

    :param kinds: The :class:`~smarter_types.kinds.SAMKinds` class.
    :type kinds: type[SAMKinds]
    :returns: Each deprecated kind's deprecation, read-only.
    :rtype: Mapping[SAMKinds, SAMDeprecation]
    """
    deprecated_on = datetime.date(2027, 1, 1)
    removal_on = datetime.date(2028, 1, 1)
    deprecations: dict[SAMKinds, SAMDeprecation] = {
        kinds.STATIC_PLUGIN: SAMDeprecation(deprecated_on, removal_on, kinds.STATIC_PLUGIN_V2),
        kinds.AUTH_TOKEN: SAMDeprecation(deprecated_on, removal_on, kinds.AUTH_TOKEN_V2),
    }
    return MappingProxyType(deprecations)


__all__ = ["SAMDeprecation", "deprecations_table"]
