# SentByUs

One link where customers can ask a brand: "Did you really send me this?"

**Try it:** https://suhani2808.github.io/sentbyus/

**Status:** working prototype, no customers yet. Northlane is an invented brand.

![SentByUs](docs/screen.png)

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
