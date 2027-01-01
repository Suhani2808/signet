"""Combine three opinions: a text model, scam rules and link checks."""
import json
import re
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import linear_kernel
from sklearn.pipeline import make_pipeline, make_union

from . import links, rules
from .data import make

OFFICIAL = json.loads((Path(__file__).parent / "brands.json").read_text())


@lru_cache(1)
def model():
    X, y = make()
    f = make_union(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True), TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True))
    return make_pipeline(f, LogisticRegression(C=2, max_iter=500)).fit(X, y)


def ml(text):
    return float(model().predict_proba([text])[0, 1])


def evidence(text, official=OFFICIAL):
    return rules.check(text) + links.check(text, official)


def combine(p, items):
    """Independent clues add up: risk = 1 - product of (1 - weight).

    The text model is capped at 0.45, so it can raise suspicion but can never
    condemn a message without a reason that a person can read.
    """
    safe = 1 - 0.45 * max(0.0, (p - 0.5) * 2)
    for e in items:
        safe *= 1 - e["weight"]
    return min(0.99, 1 - safe)


def verdict(risk):
    return "scam" if risk >= 0.6 else "suspicious" if risk >= 0.3 else "no warning signs"


ACTIONS = {
    "scam": ["Do not click, pay, call back or share a code.", "If money has already gone, call 1930 now and report at cybercrime.gov.in.", "Contact the company using the number in its official app."],
    "suspicious": ["Do not use the link or number in the message.", "Check with the company through its official app or website."],
    "no warning signs": ["Nothing matched, but no checker is perfect. Never share an OTP or PIN."],
}


def reply(brand, v):
    """Draft for a support agent. A person reviews and sends it."""
    who = brand or "our team"
    if v == "no warning signs":
        return f"Thank you for checking with us. We found no warning signs, but we are confirming whether {who} sent this message."
    return (f"Thank you for reporting this. Please do not click the link, pay or share any code. We are checking whether it misuses the name of {who}. "
            "If you have already paid, please call 1930 straight away and report it at cybercrime.gov.in.")


def scan(text, official=OFFICIAL):
    p, items = ml(text), evidence(text, official)
    risk = combine(p, items)
    brand = next((e["brand"] for e in items if "brand" in e), None)
    v = verdict(risk)
    return {"risk": round(risk, 2), "verdict": v, "evidence": sorted(items, key=lambda e: -e["weight"]), "text_model": round(p, 2),
            "brand": brand, "actions": ACTIONS[v], "reply_draft": reply(brand, v)}


def fingerprint(text):
    t = re.sub(r"\S*(?:https?://|\w\.\w{2,}/)\S*", " link ", text.lower())
    return re.sub(r"[\dx]{2,}", " num ", t)


def campaigns(messages, same=0.55):
    """Group near-identical reports, so 40 tickets become one incident."""
    if not messages:
        return []
    m = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit_transform([fingerprint(t) for t in messages])
    s, group = linear_kernel(m, m), {}
    for i in range(len(messages)):
        group[i] = next((group[j] for j in range(i) if s[i, j] >= same), i)
    out = {}
    for i, g in group.items():
        out.setdefault(g, []).append(i)
    rows = []
    for g, ids in out.items():
        r = scan(messages[g])
        rows.append({"example": messages[g], "reports": len(ids), "risk": r["risk"], "verdict": r["verdict"], "brand": r["brand"],
                     "domains": sorted({links.registered(links.host(u)) for i in ids for u in links.urls(messages[i])})})
    return sorted(rows, key=lambda r: (-r["risk"] * r["reports"], r["example"]))
