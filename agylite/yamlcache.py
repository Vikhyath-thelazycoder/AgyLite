"""Parse each YAML text once per process (O57-5): one prompt read all capability cards about five times.

Keyed by the text, not the path, so an edited file is never stale. Every call returns its own copy: callers change what
they load (`load_cards` merges defaults into the cards).
"""
import pickle
from functools import lru_cache

import yaml

_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)   # libyaml when PyYAML was built with it


@lru_cache(maxsize=1024)
def _parsed(text: str) -> bytes:
    return pickle.dumps(yaml.load(text, Loader=_LOADER))


def safe_load(text: str):
    return pickle.loads(_parsed(text))
