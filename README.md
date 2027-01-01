# Signet

One link where customers can ask a brand: "Did you really send me this?"

**Try it:** https://suhani2808.github.io/signet/

**Status:** working prototype, no customers yet. Northlane is an invented brand.

![Signet](docs/screen.png)

## The problem
Scam checkers ask "does this look like a scam?" and have to guess. A brand doesn't need to guess. It knows its own websites, UPI IDs, phone numbers and message wording.

## What it does
- A brand lists what is really its own and gets a check link for its Instagram bio and order messages
- A customer pastes a message and gets **Yes**, **No** or **Ask the brand**, with reasons
- Customer reports that share a website, number or UPI ID are joined into one incident, with a takedown request ready to send

## How it decides
- **Yes** needs an exact match to a listed message, and every contact in it must be the brand's
- **No** means a contact is not the brand's, or the message uses a known trick in English or Hinglish
- Everything else is **Ask the brand**. It never says a message is safe

A small text model (TF-IDF and logistic regression, trained in Python and exported to JavaScript) adds a caution when the wording is close to known scams. It can't approve anything, because alone it caught only 13 of 25 handwritten scams, with 1 false alarm in 25.

The brand's public details travel inside the link, so there is no server and the customer's message never leaves their phone.

## Results on the sample brand
| Messages | Result |
|---|---|
| Genuine | 100 of 100 confirmed |
| Link changed | 25 of 25 flagged |
| Phone number changed | 25 of 25 flagged |
| Payment request added | 100 of 100 flagged |
| Asks for a code | 100 of 100 flagged |
| New wording, no contact in it | 0 of 20 flagged, 0 of 20 wrongly confirmed |

I generated these from the brand's own templates, so they test the logic. They don't predict results on real scams.

## The bot and its proof
Worried customers can ask things like "I already paid, what now?" It reads only the brand's details, the brand's own answers and basic scam safety, all carried inside the link. It finds the right passage (BM25 search, word families, spelling tolerance), answers in that passage's own words and names it. When nothing fits, it says "I don't know". Meaning search (MiniLM embeddings, 23 MB, runs in the visitor's browser) is an optional button.

I wrote the test questions after the bot was finished and did not tune on them.

| Test | Word search | With meaning search |
|---|---|---|
| Found the right answer | 5 of 11 | 7 of 11 |
| Said "I don't know" to trick questions | 6 of 6 | 6 of 6 |
| Answered from the wrong source | 2 | 2 |

Meaning search finds more with no extra wrong answers here. It stays optional because of the download. [Run the test yourself](https://suhani2808.github.io/portfolio/bot/lab/).

One miss was unsafe: "I sent them money by mistake" got the wrong answer. Since this test I added a fixed rule, so money already sent always gets the 1930 steps first. It is not counted in the scores.

## Business in India
- **Who pays:** small online brands whose names scammers use
- **Price I would test first:** ₹999 a month
- **Market:** reported cybercrime cases rose 24% in 2025 to 28.15 lakh, while money lost fell slightly ([ThePrint, Home Ministry data](https://theprint.in/india/cybercrime-saw-24-spike-in-2025-indians-lost-rs-22495-crore-mainly-in-investment-scams/2859930))

## Product thinking
| | |
|---|---|
| User | A customer with a worrying message, and the brand's support team |
| Decision | Answer "ask the brand" when unsure. A false yes costs someone money |
| Left out | A general scam checker. Those already exist |
| Success | Share of customers who check before they pay |

## Limits
- A scammer can copy the check page, so customers must open it from the brand's own profile or website
- The brand must keep its message list up to date
- The link carries the brand's details, so it is long, and changing them means sharing a new link

## Run it
No install and no build step.
```bash
python3 -m http.server 8000     # open http://localhost:8000
node --test test/*.test.js      # tests
node test/eval.js               # the table above
```

## Where it could go
- First proof: 3 brands put the link in their bio and customers use it
- Next: short hosted links, a WhatsApp number to forward messages to, a shared list of reported contacts

`research/` holds an earlier Python scam classifier. It caught 19 of 25 handwritten test scams with 2 false alarms in 25, which is why this version checks facts instead of guessing.

Built by Suhani Malhotra.
