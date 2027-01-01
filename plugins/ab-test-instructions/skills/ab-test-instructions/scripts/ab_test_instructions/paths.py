"""Where one path lies against another, and where the user's cache is."""
import os


def under(p, prefix):
    return p == prefix or p.startswith(prefix + "/")


def cache_dir(name):
    cache = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return os.path.join(cache, name)
