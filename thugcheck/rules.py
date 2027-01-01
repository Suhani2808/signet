"""Hand-written rules for scams seen in India. Each one gives a reason and safe advice."""
import re

# code, weight, pattern, reason. English and Hinglish.
RULES = [
    ("pin_to_receive", 0.9, r"(pin.{0,40}(receive|credit|refund|cashback|milega|prapt))|((receive|credit|refund|cashback|paise).{0,60}(enter|dal\w*|dijiye).{0,20}pin)", "Asks for a UPI PIN to receive money. A PIN is only ever needed to pay."),
    ("digital_arrest", 0.9, r"digital(ly)? arrest|(cbi|ed|narcotics|police|customs|trai).{0,80}(arrest|warrant|video call|skype|case (is )?registered|fir)", "Claims to be an authority and threatens arrest. Police do not arrest people over a call."),
    ("asks_secret", 0.75, r"(share|send|tell|bata\w*|bhej\w*|provide|confirm|enter|dijiye).{0,30}\b(otp|cvv|pin|password)\b|\b(otp|cvv)\b.{0,25}(share kar|bata|bhej|send)", "Asks for a secret code."),
    ("remote_app", 0.8, r"any ?desk|team ?viewer|quick ?support|rust ?desk|screen ?shar", "Asks for a screen-sharing app, which hands over control of the phone."),
    ("apk", 0.75, r"\.apk\b|\bapk\b|install (this|the) (app|file)", "Asks to install an app outside the official store."),
    ("task_job", 0.6, r"(part.?time|work from home|ghar baithe|telegram|like (youtube|videos)|rat(e|ing) (hotels|products)).{0,90}(rs|₹|inr|earn|kama\w*|per day|daily|salary)", "Easy paid tasks are a common way to collect deposits."),
    ("advance_fee", 0.65, r"(pay|deposit|transfer|jama|send).{0,40}(processing|registration|clearance|customs|gst|refundable|security|insurance) ?(fee|charge|amount|deposit)?", "Wants a fee before giving something."),
    ("guaranteed", 0.65, r"(guaranteed|pakka|assured|100%).{0,30}(return|profit|income|munafa)|(double|3x|5x|10x).{0,15}(money|paisa|profit|returns)", "No honest investment guarantees a return."),
    ("prize", 0.65, r"(won|winner|jeet\w*|selected).{0,50}(lottery|prize|lakh|crore|kbc|lucky draw|iphone)|kbc.{0,30}lottery", "Says you won something."),
    ("disconnect", 0.55, r"(electricity|bijli|power|gas|sim|number).{0,60}(disconnect\w*|cut|kat\w*|blocked|deactivat\w*|band)", "Threatens to cut off a service."),
    ("account_block", 0.5, r"(account|card|kyc|pan|wallet|yono|net ?banking).{0,50}(block\w*|suspend\w*|expir\w*|deactivat\w*|band|update)", "Threatens to block an account."),
    ("urgent", 0.25, r"\b(immediately|urgent\w*|within \d+ (hours?|minutes?|hrs?)|today only|tonight|turant|jaldi|aaj raat|last chance|final notice)\b", "Pushes you to act fast."),
]
# A real OTP or debit alert tells you NOT to share. Remove those phrases before matching.
SAFE = re.compile(r"(do not|don't|never|kisi ko (bhi )?(na|mat)|not)\s+(share|disclose|send|tell|bata\w*|asks? for)[^.!]{0,60}|kisi (se|ko)[^.!]{0,25}(share|bata\w*) (na|mat)[^.!]*|not you\?[^.]*", re.I)
COMPILED = [(c, w, re.compile(p, re.I | re.S), y) for c, w, p, y in RULES]


def check(text):
    t = SAFE.sub(" ", text)
    return [{"code": c, "weight": w, "why": y} for c, w, p, y in COMPILED if p.search(t)]
