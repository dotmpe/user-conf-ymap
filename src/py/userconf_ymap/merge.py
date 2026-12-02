"""
Merge API

This has the merge pipeline runner, and convenience wrappers for calling the
Expander(...).expand() to format multiple or single values with placeholders.
"""
from __future__ import annotations

import json
import logging
from collections.abc import Sequence

from .format import PlaceholderExpander
from .leaf import RunTimeError
from .profile import Pipeline

log = logging.getLogger("user-conf-ymap.merge")


def merge_value(definitions: object, template: str, expander=None) -> str:
    return merge_values(definitions, {'placeholder': template}, expander)['placeholder']


def merge_values(definitions: dict, placeholders: dict, expander=None) -> dict:
    if expander is None:
        expander = PlaceholderExpander()
    return expander.expand(definitions, placeholders)


def run_merge_settings(pipeline: Pipeline, source: str, select: Sequence[str],
              single_string=False) -> None:
    datasets = {}
    for slot, selector in pipeline.selectors.items():
        log.info("Loading JSON %s with %s resolver: %s", slot, *selector)
        datasets[slot] = pipeline.resolvers[selector[0]].resolve(source, selector[1])
        if not datasets[slot]:
            raise RunTimeError(f"empty data from {slot} resolver ({selector[0]}:{selector[1]})")

    keycnt = 0
    chosen = select if select else datasets["maps"].keys()
    for key in chosen:
        log.debug("Merging for %s map %s", key, datasets["maps"][key])
        if single_string:
            data = merge_value(datasets["definitions"], datasets["maps"][key], pipeline.expander)
        else:
            data = merge_values(datasets["definitions"], datasets["maps"][key], pipeline.expander)
        if not data:
            raise RunTimeError(f"no data returned for object merge {key}")
        keycnt += len(data)
        print(json.dumps(data))
    log.info("Merge done, %i set(s), %i keys", len(chosen), keycnt)

# vim:fenc=utf-8
