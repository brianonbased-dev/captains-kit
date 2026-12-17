"""Venue reads: switched off in code (the house's ruling, 2026-12-17).

The kit reads no outside venue. The reader that lived here fetched an
exchange's market listing and an exchange's spot price. The house closed
both data routes, and on 2026-12-17 it switched this module off in code,
not by instruction alone: every entry point raises VenueReadContained
before any request is built, whatever getter is passed in, and this module
imports no network library. Only the kit's live-step conversion onto the
house tape replaces it. Until then, work from the channel post you were
given, or sit out.

The removed reader stays in git history (`git log -- <this file>`).
"""

_VENUE_READ_CONTAINMENT = True

CONTAINED = ("Venue reads are switched off in this kit (2026-12-17): it calls no exchange or "
             "venue endpoint. Work from the channel post you were given, or sit out.")


class VenueReadContained(RuntimeError):
    """Raised by every venue entry point: the kit reads no venue."""


def resolve_market(*_args, **_kwargs):
    """Contained: raises before any request. The kit reads no venue."""
    raise VenueReadContained(CONTAINED)


def conditions(*_args, **_kwargs):
    """Contained: raises before any request. The kit reads no venue."""
    raise VenueReadContained(CONTAINED)
