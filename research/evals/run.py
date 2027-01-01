"""Hand-written messages that are worded differently from the training templates."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from thugcheck.engine import combine, evidence, ml  # noqa: E402

SCAM = """Madam aapke naam se ek FIR hai, police station se bol raha hoon, warrant nikal chuka hai
Your FASTag will stop working from tomorrow, complete verification http://fastag-verify.top/r
Sir maine galti se aapko 5000 bhej diye, please wapas kar dijiye is number pe
We loved your profile! Rate hotels from home, daily salary 3000-8000, reply YES
Income tax refund of Rs 18,450 is approved. Confirm bank details at http://itr-refund.online
Your Netflix payment failed. Update your card at http://netflx-billing.com/in
Screen share on karke dikhaiye, main refund process kar deta hoon
IPO allotment pakka milega, humare app me paisa daalo aur 3x profit lo
Hello dear I am a UK doctor, I sent you a gift parcel, please pay the customs fee
Aadhaar suspended due to illegal activity. Press 9 to talk to a TRAI officer or face arrest
OLX buyer here, I am army officer, I will send QR code, scan it and put your pin, money will credit
Your child has been in an accident, transfer money to the hospital account right now
Get a personal loan in 5 minutes with zero CIBIL, only 999 as refundable deposit
Dear user, your gas connection will be cut today as bill was not updated. Call 98XXXXXX11
PM Yojana free laptop for students, last date today, apply bit.ly/pm-lap
HDFC: Rs 9,999 reward points expiring. Redeem http://hdfc-points.shop
Traffic challan pending on your vehicle, open the attached file eChallan.apk
Join crypto mentor group, members doubled money last week, seats limited
Kesar Home Diwali lucky draw! You are selected for an iPhone, claim http://kesarhome-gift.xyz
Beta main papa ka dost hoon, unhone kaha 10000 aapke account me dalun, OTP bata do
Your WhatsApp will expire tonight, forward the 6 digit code to stay active
Bank manager speaking, tell me the CVV so I can stop the fraud transaction
Work with Amazon! Pay Rs 1500 security deposit and get a data entry job
Congratulations, matrimonial match found. Pay registration amount to see her number
Matrimony lady here, I trade gold online, I can teach you, start with small amount""".splitlines()
SAFE = """Your FASTag balance is low: Rs 85. Recharge in your bank app
Police verification for your passport is scheduled on 4 January at your address
Bhai 500 bhej de, movie ke tickets le raha hoon
We received your application for Data Analyst. The next step is a video interview on Tuesday
Your income tax return has been processed. Log in to the e-filing portal to view it
Netflix: a new device signed in to your account
Aaj light nahi aayegi 2 se 4 baje tak, maintenance hai
Your SIP of Rs 2,000 was processed on 10 December
Mummy ne kaha hai jaldi ghar aa jao
Reminder: electricity bill of Rs 1,430 due 12 Jan
Doctor sahab ka appointment kal 11 baje hai
731905 is the code to verify your phone. Never share this code
The society meeting is at 7 pm today, please attend, it is urgent
Your Kesar Home order KH2231 is packed. Track it at https://kesarhome.example/track
Internship stipend is 25000 per month, work from home on Fridays
SBI: Rs 700 withdrawn at ATM on 09 Dec. If not done by you call the number on your card
Please bring your PAN card and two photos to the branch
Happy birthday! Party kab de raha hai
Flight 6E 204 is delayed by 40 minutes. New departure 18:55
Library books are due today, renew online to avoid a fine
Can you share your screen in the standup so we can see the bug?
Your card ending 4417 will expire in March. A new one is on its way to your address
Team, please update your KYC document in the HR portal by Friday
You have won the inter-college debate! Prize distribution is on Saturday
Gas cylinder delivery expected tomorrow. Share the delivery code only with the delivery person""".splitlines()


def report(name, f, cut):
    tp = sum(f(t) >= cut for t in SCAM)
    fp = sum(f(t) >= cut for t in SAFE)
    print(f"{name:22} caught {tp}/{len(SCAM)}  false alarms {fp}/{len(SAFE)}")


if __name__ == "__main__":
    both = lambda t: combine(ml(t), evidence(t))  # noqa: E731
    report("text model only", ml, 0.5)
    report("rules and links only", lambda t: combine(0, evidence(t)), 0.3)
    report("combined (warn)", both, 0.3)
    report("combined (scam)", both, 0.6)
    print("\nmissed:", *[t for t in SCAM if both(t) < 0.3], sep="\n  ")
    print("false alarms:", *[(round(both(t), 2), t) for t in SAFE if both(t) >= 0.3], sep="\n  ")
