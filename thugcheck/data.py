"""Template-generated training messages. Written for this project; none are real victim messages."""
import random

BRANDS = ["SBI", "HDFC", "ICICI", "Axis Bank", "Kotak", "PNB"]
LINKS = ["http://kyc-update.xyz/v", "bit.ly/3xKyc", "http://verify-now.top", "https://help-desk.online/a", "http://rewards-in.click"]
SHOPS = ["Kesar Home", "Loom and Leaf", "Myntra", "Amazon", "Flipkart", "Meesho"]
SCAM = [
    "Dear customer your {b} account will be blocked today. Update KYC now {l}", "{b} alert: your PAN is not linked. Account suspended in 24 hours. Click {l}",
    "Aapka {b} account band ho jayega, turant KYC karein {l}", "Your electricity will be disconnected tonight at 9:30 pm. Call officer {p}",
    "Bijli bill pending hai, aaj raat connection kat jayega. Call karein {p}", "You have received Rs {n} cashback. Enter UPI PIN to receive it in your account",
    "Refund of Rs {n} approved. Accept the collect request and enter your PIN to get credit", "This is CBI officer. A parcel in your name has drugs. You are under digital arrest, join video call",
    "Customs department: your parcel is held. Pay clearance charge Rs {n} at {l} or face arrest", "Part time job: like YouTube videos and earn Rs {n} per day. Message on Telegram",
    "Ghar baithe rating dekar roz Rs {n} kamaye. Registration fee sirf Rs 499", "Congratulations! You won KBC lottery of 25 lakh. Pay processing fee to claim",
    "Join our VIP stock group. Guaranteed 5x returns in 10 days. Deposit now {l}", "Instant loan of Rs {n} approved without documents. Pay insurance fee first {l}",
    "Your {s} order is on hold, address is incomplete. Pay Rs 25 to redeliver {l}", "Hi mum, my phone broke, this is my new number. Please send Rs {n} urgently",
    "To get your {s} refund, install AnyDesk and call our support {p}", "Your SIM will be deactivated in 2 hours. Share the OTP to continue service",
    "Download RTO challan app challan.apk to pay your pending fine", "{b} reward points worth Rs {n} expire today. Redeem at {l}",
]
SAFE = [
    "Rs {n} debited from A/c XX{k} on 12-Dec to VPA shop@upi. Not you? Call your bank", "{k} is your OTP for login to {s}. Do not share it with anyone",
    "Your {s} order has been shipped and will arrive by Thursday", "Your electricity bill of Rs {n} is due on 15 Jan. Pay in the official app",
    "Hey, are we still meeting for lunch tomorrow?", "Kal class kitne baje hai? Notes bhej dena please", "Your appointment with Dr Rao is confirmed for Monday 10 am",
    "{b}: your statement for November is ready. View it in the bank app", "Rs {n} credited to your account XX{k} by NEFT", "Reminder: your interview is on Friday at 3 pm. Reply if you need to reschedule",
    "Sale starts tonight at {s}. Up to 50% off on home and kitchen", "Papa, I reached safely. Will call at night", "Your cab is arriving in 4 minutes. Vehicle DL 1 {k}",
    "Your refund of Rs {n} for the {s} order was processed to the original payment method", "{b}: never share your OTP or PIN. Bank staff will not ask for it",
    "Can you send me the project file today, it is urgent", "Your parcel was delivered. Rate your experience in the app", "Your recharge of Rs {n} is successful. Validity 28 days",
    "KYC is due. Please visit your nearest {b} branch with your documents", "Salary for December has been credited. Payslip is on the HR portal", "Aaj ghar aate waqt doodh le aana",
]


def make(n=2400, seed=3):
    r = random.Random(seed)
    X, y = [], []
    for i in range(n):
        label = i % 2
        t = r.choice(SCAM if label else SAFE).format(b=r.choice(BRANDS), l=r.choice(LINKS), s=r.choice(SHOPS), n=r.choice([499, 1200, 2500, 5000, 12000]), k=r.randint(1000, 9999), p="98XXXXXX" + str(r.randint(10, 99)))
        if r.random() < 0.3:
            t = t.lower()
        if r.random() < 0.15:
            t = t.upper()
        X.append(t)
        y.append(label)
    return X, y
