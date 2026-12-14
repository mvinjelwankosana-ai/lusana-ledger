---
name: lusana-ledger
description: "Make branded event and equipment-hire invoices (PDF) and draft a friendly deposit reminder three days after an unpaid invoice. Use when asked to invoice a client or chase a deposit."
---

# Lusana Ledger playbook

The rules and steps the AI agent follows to make event and equipment-hire invoices in your brand style, and to draft a friendly deposit reminder when a deposit hasn't come in.

## Your business file

Everything about the business lives in one file, `business.json` (copy `examples/business.example.json`): name, contact details, tax number, logo, currency, colours, bank details, deposit percentage, when the balance is due, the invoice number format and the payment terms. The agent reads it on every run and never writes bank details anywhere else.

Keep your real `business.json` out of version control (it is in `.gitignore`).

## Make the invoice

1. **Collect the job.** Client name or organisation, event name, venue and date, and the items. Ask only for what is missing.
2. **Price each item.**
   - Reuse the price from earlier invoices for the same item.
   - Use the standard rates in your own price list, if you keep one.
   - For an item you don't own, find a local hire price, add your markup, and show the source and the price to you before using it.
   - **Never invent a price.** If one is unknown, ask.
3. **List only equipment you own or have sourced.**
4. **Number it.** The next number after the last invoice, in the format set in `business.json`. Check earlier invoices so a number is never reused.
5. **Build the PDF:** `ledger-invoice business.json invoice.json -o out/`. The layout is a header with logo, "INVOICE", number and date; "Invoice from" and "Invoice for"; the event line; the item table with subtotal, deposit and balance; bank details; payment terms.
6. **Show it to you first.** The file is named `<Event> <Month Year> - Invoice.pdf`. It goes to the client only after you've checked it and said so.

Default terms: a deposit (50% unless set otherwise) confirms the booking, and the balance is due a set number of days before the event.

## Deposit reminder

- Three days after an invoice is sent, if you haven't confirmed the deposit, draft a short nudge on the same channel the invoice went on (email or WhatsApp).
- Shape: friendly, one or two lines. "Hi <name>, just checking when you'll be able to pay the deposit to secure the booking for <date>."
- No pressure lines such as "busy season" or "other enquiries".
- Show you the draft. It goes only after your yes.
- Emails end with your normal signature.

## Rules

- Never move money, log in to banking or check a bank balance. You confirm deposits.
- Never put one client's details in another client's documents.
- Never invent a price, a quantity or an item.
- Every invoice and every reminder waits for your yes before it goes out.
