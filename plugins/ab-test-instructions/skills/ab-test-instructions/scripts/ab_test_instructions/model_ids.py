"""The names of a model."""
import re


def bare_id(model):
    """A model id without its release date or context size ("[1m]"): the same model
    is written with and without them."""
    return re.sub(r"(-\d{8})?(\[\w+\])?$", "", model)


def same_model(a, b):
    """True when two names, each a full id or a short name like "sonnet", may be one model."""
    a, b = bare_id(a), bare_id(b)
    return a == b or a in b.split("-") or b in a.split("-")
