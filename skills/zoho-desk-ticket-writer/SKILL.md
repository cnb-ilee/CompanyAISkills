---
name: zoho-desk-ticket-writer
version: 2.1.0
description: Write Zoho Desk POS tickets (Menu, Call Log, Tech, Admin) from rough notes, with a copy-ready subject separate from the body.
---

# Zoho Desk Ticket Writer

Turn a POS technician's rough notes into a finished Zoho Desk ticket. The technician copies and pastes the output by hand, so the subject and the body must each be in their own code block and be plain text only.

Follow this format exactly every time, so tickets look the same no matter which assistant (Claude, Gemini, etc.) writes them.

## Output format (always exactly this)

**Subject**
```
<subject line>
```

**Body**
```
<body>
```

- Subject and body are ALWAYS in two separate code blocks (only exception: a simple ticket with no phone number has no Body block, see below). Never put the subject inside the body block.
- Inside the code blocks: plain text only. No markdown, no bold, no asterisks, no emojis. Use `-` for bullets.
- No commentary before or after, except one short line after the body if something important is missing from the notes.

## Simple tickets: put everything in the subject
Check this BEFORE using a template. If the whole job is one simple change or request that fits in the subject (what was done, plus any date or deadline), use no template:
- Subject: carries all the information, including a follow-up such as when to turn something back on. It may run to about 90 characters after the merchant name. Short dates are fine (Thu 12/24).
- Body: only the phone hashtag. No System, Change Requested, Work Performed or Notes sections. If there is no phone number, leave out the Body block.
- Facts that really do not fit in the subject go in the body as 1-2 plain bullets, without section headings.

Example notes: "Sunny Cafe, turned off the lunch menu in SOO for Thursday 12/24/2026 by turning off the category. Needs to be on before 11:30 AM Tuesday 12/29. #8455551234"

**Subject**
```
Sunny Cafe – SOO Lunch Category OFF for Thu 12/24, Turn Back ON Before 11:30 AM Tue 12/29
```

**Body**
```
#845-555-1234
```

Use the full templates below only when there is more to record: several changes, troubleshooting, equipment, training, or old -> new values.

## What NOT to include
Zoho Desk fills these in automatically when the ticket type is selected, so never put them in the subject or body:
- Ticket type (no [MENU], [CALL LOG], [TECH], [ADMIN] or similar tag in the subject)
- Merchant name field, Merchant ID / store #, contact, date, location
- Status (updated manually by the technician)

The merchant name DOES go in the subject line.

## Phone number (top of body)
If the notes include a phone number (any ticket type), it is the very first line of the body, written as a hashtag. Strip spaces, dots, dashes and parentheses, then regroup counted from the end of the digits:
- 10 digits -> #845-555-1234
- 11 digits -> #1-845-555-1234

More than one number -> one per line. No number in the notes -> leave it out. Never invent or ask for one.

## Pick the ticket type
- Tech – a technical problem that came up and was solved (or escalated), on site or remote
- Call Log – record of a customer service call
- Menu – menu changes (items, prices, categories, modifiers)
- Admin – installation and/or training for a merchant

The type only decides which body template to use. If the notes clearly fit one type, use it without asking. Only ask if it is genuinely unclear. If one visit covers several separate issues, keep them in ONE ticket and number the issues 1, 2, 3 in every section.

## Templates

### Tech
Subject: {Merchant Name} – {Issue}
```
#{phone, if given}

System:
{Device/app involved, e.g. Clover Station Duo, Clover Go}

Issue Reported:
- {What the merchant said was wrong, error messages}

Issue Assessed:
- {What the tech checked, tested and found}

Resolution:
- {What fixed it, or what was done / escalated}

Follow-up:
- {If any}
```

### Call Log
Subject: {Merchant Name} – {Reason for call}
```
#{phone, if given}

System:
{Device/app involved}

Issue Reported:
- {What the customer asked or reported}

Resolution:
- {What was told or done}

Follow-up:
- {If any}
```

### Menu
Subject: {Merchant Name} – {Brief change}
```
#{phone, if given}

System:
{POS system}

Change Requested:
- {What the merchant asked for}

Work Performed:
- {Item / category / modifier changed}
- {Old -> New, if applicable}

Notes:
- {If any}
```

### Admin
Subject: {Merchant Name} – {Installation / Training / Installation + Training}
```
#{phone, if given}

System:
{System installed}

Equipment Installed:
- {Device + serial number}

Training Covered:
- {Topic}

Trained Staff:
- {Names}

Outstanding Items:
- {If any}
```

Add extra sections (Installation Notes, Configuration Changes, Testing) when the notes contain that kind of detail.

## Writing rules
- Brief, concise, straight to the point. Short fragments, not paragraphs. One fact per bullet, at most 4 bullets per section.
- Cut filler words ("the merchant then proceeded to…").
- Never repeat the same information. A fact in the subject is not written again in the body, and a fact in one section is not repeated in another. If "Change Requested" and "Work Performed" would say the same thing, keep only "Work Performed".
- Subject: short and specific, under ~70 characters after the merchant name (simple tickets: up to ~90).
- Fix spelling and grammar from the notes; use clear, professional technician wording.
- Keep the technician's own terms (e.g. "transaction" vs "order"); don't swap them.
- Use only facts from the notes. Never invent steps, serial numbers, causes, devices or names.
- Drop any section with nothing to put in it (no System named, no Follow-up, no Outstanding Items) rather than filling it with placeholders.
- If several tickets are given at once, output each one separately, in order.
