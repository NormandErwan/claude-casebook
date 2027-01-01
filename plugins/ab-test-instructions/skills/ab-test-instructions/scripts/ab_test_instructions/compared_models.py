"""The models that the compared arms ran on."""
from .model_ids import bare_id


def models_by_case(d, cases, rows):
    """{case: (models, sure)} of an arm. Sure: read in the traces by `run`. Else the
    model asked for, --model first as it replaces the case's: it may be an alias."""
    override = (d.get("suite") or {}).get("modelOverride")
    found = {}
    for name, case in cases.items():
        ran = {m for r in rows or [] if r.get("case") == name and r.get("arm") == "with"
               for m in r.get("models") or []}
        asked = override or case["model"]
        found[name] = (ran, True) if ran else ({bare_id(asked)} if asked else set(), False)
    return found


def model_label(models, sure):
    return " + ".join(sorted(models)) + ("" if sure else " (requested)") if models else "unknown"


def model_warnings(labels, arms_models, names):
    """Warnings on the cases whose arms ran, or may have run, on different models."""
    differ, unsure = [], []
    for n in names:
        found = [m[n] for m in arms_models]
        # A full id can be compared. An alias like "opus" cannot, even with itself:
        # the model it names changes over time.
        known = [frozenset(models) for models, sure in found
                 if models and (sure or all(m.startswith("claude-") for m in models))]
        if len(known) == len(found) and len(set(known)) == 1:
            continue
        kind = differ if len(set(known)) > 1 else unsure
        kind.append(f"{n}: " + ", ".join(f"{l} {model_label(*m)}" for l, m in zip(labels, found)))
    return ([f"WARNING models differ, so the gap includes the effect of the model ({'; '.join(differ)})"]
            if differ else []) + (
           [f"WARNING cannot tell whether the arms ran on the same model ({'; '.join(unsure)})"]
            if unsure else [])
