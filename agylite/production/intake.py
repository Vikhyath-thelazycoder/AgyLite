"""Production intake (plan PP2): the catalogue's *decision* rules for a product become intake questions.

The answers go to the decisions log (`agylite decide add`); a decision already logged under the topic is not asked.
"""
from . import catalogue

SECURITY_MODULES = {"AUTH", "SESSION"}
ANSWERED_BY_PRODUCT = {"gdpr-scope": "markets"}   # a stored market list already says which countries may sign up


def decision_questions(product, decided=(), cat=None):
    """Bank-style IMPORTANT questions for the rules selected for this product that carry a `decision`."""
    if not product or not product.get("type"):
        return []
    out = {}
    for r in catalogue.select(product, cat)["rules"]:
        key = r.get("decision")
        if not key or key in out or key in decided or product.get(ANSWERED_BY_PRODUCT.get(key, "")):
            continue
        kind = "security" if r["module"] in SECURITY_MODULES else "product"
        out[key] = {"id": key, "priority": "IMPORTANT", "question": r["question"], "affects": f"{r['id']} {r['title']}",
                    "ask_when_product": {"any": True},
                    "answer_with": f'agylite decide add --kind {kind} --topic {key} --decision "…" --reason "…"'}
    return list(out.values())
