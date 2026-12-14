# Lusana Ledger

![tests](https://github.com/Mvinjelwankosana-ai/lusana-ledger/actions/workflows/tests.yml/badge.svg)

**An agent that makes branded event invoices and drafts a friendly deposit reminder when the deposit hasn't come in.**

**Who it's for:** DJs, sound and lighting crews, photographers, equipment-hire businesses and other event freelancers who invoice per booking, take a deposit, and lose time chasing it.

Lusana Ledger turns a booking into a clean PDF invoice in your colours, with the deposit and balance worked out and your bank details in one place. Three days after the invoice goes out, if you haven't confirmed the deposit, it drafts a short, polite nudge for you to send.

Part of the **Lusana** family of agents, each named for the job it does. Ledger invoices and follows up on deposits.

![A sample invoice for a fictional business](docs/invoice.png)

## Why

Event work runs on deposits. A late invoice or a forgotten follow-up means a booking that isn't really confirmed. Most invoicing tools are built for monthly accounting, not for a Friday-night gig booked on WhatsApp.

- **One business file.** Name, logo, colours, bank details, deposit and terms are set once.
- **Never an invented price.** Prices come from your earlier invoices or your price list; an unknown price is a question, and the code refuses an item without one.
- **Deposit maths done for you.** Subtotal, deposit and balance on every invoice.
- **Kind reminders.** One or two friendly lines, no pressure tactics, and nothing goes out without your yes.
- **No banking access.** The agent never logs in to a bank or moves money.

## How it works

```mermaid
flowchart LR
    B[business.json<br/>brand, bank, terms] --> I
    J[The booking<br/>client, event, items] --> P[Price check<br/>earlier invoices, price list]
    P -- unknown price --> Q[Ask you]
    P --> I[ledger-invoice<br/>builds the PDF]
    I --> Y{You check it}
    Y -- yes --> S[Sent to client]
    S --> W[3 days later:<br/>deposit confirmed?]
    W -- no --> D[Friendly reminder draft]
    D --> Y2{Your yes} --> SEND[Reminder sent]
```

| Part | File | What it does |
|---|---|---|
| Playbook | `PLAYBOOK.md` | The rules and steps the agent follows |
| Claude Code agent | `.claude/agents/lusana-ledger.md` | Lets Claude Code hand invoicing to Lusana Ledger |
| Claude skill | `skill/SKILL.md` | The same playbook as an Agent Skill for Claude apps |
| Invoice builder | `src/lusana_ledger/invoice.py` | Builds the PDF and refuses an item with no price |
| Examples | `examples/` | A fictional business file and booking |

## Quick start

```bash
git clone https://github.com/Mvinjelwankosana-ai/lusana-ledger.git
cd lusana-ledger
pip install -e ".[dev]"

ledger-invoice examples/business.example.json examples/invoice.example.json -o out/
```

That writes `out/Year-end function January 2027 - Invoice.pdf`. Then copy `examples/business.example.json` to `business.json`, put in your own details, and you're set.

## Use it with an AI

**With Claude Code:** keep this repository in your project and ask Claude to "invoice <client> for <event>". The agent in `.claude/agents/` follows the playbook and runs the builder.

**With the Claude apps:** zip the `skill/` folder and add it as a skill.

**With another AI:** paste `PLAYBOOK.md` into its instructions and let it run `ledger-invoice`.

## Tests

```bash
pytest -q
```

The suite covers the deposit and balance maths, that an item without a price is refused, invoice numbers and file names, and that a PDF is built. GitHub Actions runs it on every push.

## Notes

- All names, numbers and bank details in `examples/` are fictional.
- Built by Nkosana Mvinjelwa ([Studio44 Cape Town](https://linktr.ee/mvinjelwankosana)), with Claude as a pair programmer. It started as the agent that invoices my own sound, lighting and DJ bookings.
- More agents from the same family, such as [Lusana Ask](https://github.com/mvinjelwankosana-ai/lusana-ask) and [Lusana Chase](https://github.com/mvinjelwankosana-ai/lusana-chase), are on my profile: [github.com/mvinjelwankosana-ai](https://github.com/mvinjelwankosana-ai). Follow along if they're useful to you.

## License

MIT
