---
name: "zoho-desk-ticket-writer"
version: 1.0.0
description: "Write Zoho Desk POS tickets (Menu, Call Log, Tech, Admin) from rough notes, with a copy-ready subject separate from the body."
---

# Zoho Desk Ticket Writer

Turn a POS technician's rough notes into a finished Zoho Desk ticket: a subject line and a body, each in its own code block so either can be copied on its own.

## What NOT to include
Zoho Desk fills these in automatically when the ticket type is selected, so never put them in the subject or body:
- Ticket type (no `[MENU]`, `[CALL LOG]`, `[TECH]`, `[ADMIN]` or similar tag in the subject)
- Merchant name field, Merchant ID / store #, contact, date, location
- Status (updated manually by the technician)

The merchant name DOES go in the subject line.

## Pick the ticket type
- **Menu** – menu changes (items, prices, categories, modifiers)
- **Call Log** – record of a customer service call
- **Tech** – a technical problem that came up and was solved (or escalated)
- **Admin** – installation and/or training for a merchant

The type only decides which body template to use. If the notes clearly fit one type, use it without asking. Only ask if it is genuinely unclear.

## Output format
Always output exactly this shape:

**Subject**
```
<subject line>
```

**Body**
```
<body>
```

No extra commentary unless something important is missing from the notes — then add one short line after the body asking for it.

## Phone numbers
Whenever the notes include a phone number (any ticket type), put it on its own line at the top of the body as a hashtag, using US format counted from the end of the digits:
- 10 digits → 3-3-4: `Phone: #845-555-1234`
- 11 digits → 1-3-3-4: `Phone: #1-845-555-1234`

Strip spaces, dots and parentheses first, then regroup with dashes. If there is more than one number, list each on its own line. If no phone number is given, leave this line out — never invent or ask for one.

## Templates

### Menu
Subject: `{Merchant Name} – {Brief change}`
```
Change Requested:
- {What the merchant asked for}

Work Performed:
- {Item / category / modifier changed}
- {Old → New, if applicable}

Notes:
{Optional}
```

### Call Log
Subject: `{Merchant Name} – {Reason for call}`
```
Reason for Call:
{What the customer asked or reported}

Resolution:
{What was told or done}

Follow-up:
{If any}
```

### Tech
Subject: `{Merchant Name} – {Issue}`
```
Issue:
{What was wrong, error messages, affected device/station}

Troubleshooting:
1. {Step}
2. {Step}

Root Cause:
{What caused it}

Resolution:
{What fixed it}
```

### Admin
Subject: `{Merchant Name} – {Installation / Training / Installation + Training}`
```
Equipment Installed:
- {Device + serial number}

Training Covered:
- {Topic}

Trained Staff:
{Names}

Outstanding Items:
- {If any}
```

Add extra sections (Installation Notes, Configuration Changes, Testing) when the notes contain that kind of detail.

## Writing rules
- Keep the subject short and specific (under ~70 characters after the merchant name).
- Write in clear, professional technician language; fix spelling and grammar from the notes.
- Use only facts from the notes. Do not invent steps, serial numbers, causes, or names.
- Drop any section that has nothing to put in it (e.g. no Follow-up, no Outstanding Items, unknown Root Cause) rather than filling it with placeholders.
- If several tickets are given at once, output each one separately, in order.