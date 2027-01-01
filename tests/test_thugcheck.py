import pytest

from app import create_app
from thugcheck import links
from thugcheck.engine import campaigns, combine, scan

BR = {"Kesar Home": ["kesarhome.example"]}


def codes(t):
    return {e["code"] for e in scan(t)["evidence"]}


@pytest.mark.parametrize("url,want", [
    ("https://kesarhome.example/sale", False), ("https://shop.kesarhome.example", False), ("http://kesar-home-refund.xyz", True),
    ("http://kesarhome.example.pay-now.top", True), ("http://kes4rhome.shop", True), ("http://kesarhomme.com", True), ("https://weather.com", False)])
def test_lookalikes(url, want):
    assert bool(links.lookalike(url, BR)) is want


def test_registered_domain():
    assert links.registered("sbi.kyc-help.xyz") == "kyc-help.xyz"
    assert links.registered("retail.sbi.bank.in") == "sbi.bank.in"


def test_official_bank_address_is_not_flagged():
    assert "bank_link" not in codes("SBI: your statement is ready at https://sbi.bank.in/statement")
    assert "bank_link" in codes("SBI: your statement is ready at https://sbi-statement.com/x")


def test_upi_id_is_not_a_link():
    assert links.urls("paid to shop@okaxis.com today") == []


def test_real_otp_message_is_safe():
    assert scan("482913 is your OTP. Do not share it with anyone.")["verdict"] == "no warning signs"


def test_pin_to_receive():
    assert "pin_to_receive" in codes("Enter your UPI PIN to receive Rs 2000")


def test_text_model_alone_cannot_condemn():
    assert combine(1.0, []) < 0.6


def test_campaigns_group_repeats():
    m = [f"Kesar Home refund of Rs {n} ready, claim at http://kesar-refund{i}.xyz/a" for i, n in enumerate((499, 899, 1299))] + ["See you at lunch"]
    out = campaigns(m)
    assert out[0]["reports"] == 3 and len(out) == 2


def test_api():
    c = create_app().test_client()
    assert c.post("/api/scan", json={"text": ""}).status_code == 400
    assert c.post("/api/scan", json={"text": 5}).status_code == 400
    assert c.post("/api/scan", json={"text": "Aapka SBI account band ho jayega http://kyc.xyz"}).json["verdict"] == "scam"
    assert c.post("/api/campaigns", json={"messages": []}).status_code == 400
