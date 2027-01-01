> Earlier research version. The product is in the folder above.

# ThugCheck

Helps Indian brands deal with scammers who use their name.

**Status:** working prototype, runs locally, no users yet.

![ThugCheck screen](docs/screen.png)

## The problem
Scammers copy a brand's name and message its customers about refunds, prizes or KYC. Small brands get scattered complaints and have no security team.

Consumer scam checkers already exist, including one from Truecaller. This project is aimed at the **brand's support team** instead.

## What it does
- Scores a reported message in English or Hinglish, with evidence for each point
- Spots lookalike web addresses without opening them
- Flags messages that name a bank but do not link to a `.bank.in` address
- Groups similar reports into one incident and drafts a reply for a person to review

## How it works
```mermaid
flowchart LR
  A[Customer report] --> B[Text model] --> E[Risk score]
  A --> C[12 India scam rules] --> E
  A --> D[Link and lookalike checks] --> E
  E --> F[Evidence, steps, draft reply]
  A --> G[Group similar reports] --> H[Incident list]
```

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py            # open http://localhost:5004
python -m pytest         # tests
python evals/run.py      # the results below
```

## Results
50 hand-written messages, worded differently from the training templates.

| Method | Scams caught | False alarms |
|---|---|---|
| Text model only | 12 of 25 | 3 of 25 |
| Rules and links only | 19 of 25 | 2 of 25 |
| Combined | 19 of 25 | 2 of 25 |

**What I learned:** a model trained on templates scores well on templates and poorly on new wording, and here it added nothing at the warning level. Rules do the work until there is real labelled data. The misses are mostly conversational scams, such as "I sent you money by mistake".

## Decisions and trade-offs
| Decision | Why | Cost |
|---|---|---|
| The text model cannot give a scam verdict alone | People need a reason they can read | Misses some new wording |
| Never open a link | Safer for staff and servers | Cannot inspect the page |
| Say "no warning signs", never "safe" | False comfort is dangerous | Less satisfying answer |
| A person sends the reply | Mistakes affect real customers | Slower than automation |

## Limits
- Small test set written by the same author as the rules. Real accuracy is unknown
- Training messages come from templates, not real reports
- Kesar Home and Loom and Leaf are invented brands
- If you have lost money in India, call **1930** or report at **cybercrime.gov.in**

## Where it could go
- Metric to prove first: time from first report to takedown request
- Next: collect consented reports from 3 brands, retrain, add screenshot reading and Hindi script

Built by Suhani Malhotra.
