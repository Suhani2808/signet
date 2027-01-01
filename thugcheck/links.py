"""Link checks. Works on the text of the address only: it never opens a suspicious link."""
import re
from difflib import SequenceMatcher

SHORT = {"bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "rb.gy", "t.ly", "shorturl.at"}
RISKY_TLD = {"xyz", "top", "click", "online", "site", "live", "shop", "icu", "buzz", "info", "cc", "vip"}
TWO_PART = {"co.in", "gov.in", "org.in", "net.in", "nic.in", "ac.in", "bank.in", "fin.in", "co.uk", "com.au"}
BANKS = ["sbi", "hdfc", "icici", "axis", "kotak", "pnb", "canara", "yesbank", "idfc", "indusind", "bank of baroda", "union bank"]
SWAP = str.maketrans("013457$@", "oieastsa")
URL = re.compile(r"(?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s]*)?", re.I)
NOT_HOSTS = ("apk", "pdf", "jpg", "png", "doc")


def urls(text):
    found = []
    for m in URL.finditer(text):
        if m.start() and text[m.start() - 1] == "@":
            continue
        u = m.group(0).rstrip(".,)!?")
        h = host(u)
        if "://" in u or "/" in u or h.rsplit(".", 1)[-1] in RISKY_TLD | {"com", "in", "org", "net", "co", "ly", "app", "io"}:
            if h.rsplit(".", 1)[-1] not in NOT_HOSTS:
                found.append(u)
    return found


def host(url):
    return re.sub(r"^https?://", "", url, flags=re.I).split("/")[0].split("?")[0].split(":")[0].lower()


def registered(h):
    """The part someone had to register: 'sbi.kyc-help.xyz' -> 'kyc-help.xyz'."""
    p = h.split(".")
    n = 3 if ".".join(p[-2:]) in TWO_PART else 2
    return ".".join(p[-n:])


def lookalike(url, official):
    """Return (brand, reason) if the address imitates a protected brand."""
    h = host(url)
    reg = registered(h)
    label = reg.split(".")[0]
    clean = label.translate(SWAP)
    for brand, domains in official.items():
        if any(h == d or h.endswith("." + d) for d in domains):
            return None
    for brand, domains in official.items():
        b = brand.lower().replace(" ", "")
        if b in h.translate(SWAP).replace("-", ""):
            return brand, f"{reg} uses the name {brand} but is not an official address"
        if len(b) >= 5 and any(SequenceMatcher(None, b, part).ratio() >= 0.85 for part in clean.split("-")):
            return brand, f"{reg} is spelled almost like {brand}"
    return None


def check(text, official):
    """Return evidence items: code, weight from 0 to 1, and a reason a person can read."""
    out, low = [], text.lower()
    bank = next((b for b in BANKS if re.search(rf"\b{b}\b", low)), None)
    for u in urls(text):
        h, reg = host(u), registered(host(u))
        hit = lookalike(u, official)
        safe = any(h == d or h.endswith("." + d) for ds in official.values() for d in ds)
        if hit:
            out.append({"code": "lookalike", "weight": 0.85, "why": hit[1], "brand": hit[0]})
        if safe or reg.endswith((".gov.in", ".nic.in", ".bank.in")):
            continue
        if bank:
            out.append({"code": "bank_link", "weight": 0.6, "why": f"Names {bank.upper()} but links to {reg}. RBI told Indian banks to move to .bank.in addresses."})
        if reg in SHORT:
            out.append({"code": "short_link", "weight": 0.3, "why": f"{reg} hides the real destination"})
        if reg.rsplit(".", 1)[-1] in RISKY_TLD:
            out.append({"code": "risky_tld", "weight": 0.35, "why": f"{reg} uses an ending that is common in throwaway sites"})
    return out
