---
name: "clover-cellular-call-list"
version: 1.0.1
description: "Turn a Clover cellular data (Wireless Manager) usage list of merchant names and MIDs into a call list: look each merchant up in Zoho Desk, confirm the name, collect every phone number from the contact and ticket comments, summarize the cellular on/off history, and output an Excel sheet. Use for the quarterly Clover cellular data review, or when asked to find phone numbers for merchants with cellular data turned on."
---

# Clover Cellular Data Call List

Clover sends a list of merchants whose devices used cellular data (Wireless Manager). Each line is a merchant name and an MID, separated by a tab or spaces. The team calls each merchant to check whether cellular data was turned on on purpose. This skill builds the call list from Zoho Desk.

Run it whenever a new list comes in (about once a quarter). It only reads Zoho Desk. Never create, edit or close tickets while running it.

## 1. Parse the list

- One merchant per line: name, then a 5–6 digit MID at the end.
- Keep the list's order and keep duplicate names. Two merchants can share a name but have different MIDs.

## 2. Find the Zoho account (by MID, not name)

Zoho Desk account names look like `MERCHANT NAME (MID)` or `MERCHANT NAME(MID)`.

1. Search accounts with `_all = <MID>` (Zoho Desk `searchAccounts`). Filtering accounts by `accountName` is refused, and a name wildcard search often finds nothing, so search by MID.
2. Compare the Zoho name with the list name and fill in **Name Match**:
   - `Yes` when they match, ignoring the MID, spacing and case.
   - `Yes (Zoho adds INC)` or a similar short note for small differences.
   - Note when one MID returns several accounts: duplicates, or a second business under the same MID.
3. If no account matches the MID, search **contacts**, then **tickets**, with `_all = <a distinctive word from the name>`. A merchant may exist only as a contact with no account and no MID. Mark it `Partial - no Zoho account` and use the contact's tickets.
4. If nothing is found at all, write `NOT FOUND` and keep the row.

## 3. Main phone

The account's own phone field is usually empty. Get the primary contact (`getContactsUnderAccount`) and take its `phone` (or `mobile`). Also note the email address if there is one.

## 4. Tickets and comments

List the merchant's tickets with `searchTickets`, `_all = <MID>`. Ask only for the fields `ticketNumber, subject, phone, commentCount, createdTime`, which keeps results small.

Read comments (`getTicketComments`) on these tickets, in this order:

1. **Cellular tickets.** Subject contains Wireless Manager, Wirless, Cellular, Cell Data, Opt Connect, or an internet outage.
2. **Tickets whose phone is different** from the contact's phone.
3. **Merchants with no phone yet.** For these, read the comments on all of their tickets.

Comments are long HTML. Skip routine tickets: new-account setup (usually only serial and tracking numbers), bank updates, menu changes. Read them only when a merchant still has no phone.

Pull out of what you read:
- **Other phones**, with where each came from: ticket number, ticket type and date. Examples: "Contact owner @ …" in a comment, or the phone field on an old cancellation or lease-transfer ticket.
  - A number taken from a cancellation or lease-transfer ticket may belong to a previous owner. Say so.
  - If the same number shows up on several merchants, say so. It is probably one owner, so one call covers them all.
- **Cellular history.** Each date it was turned on or off, and why. Mainly look for:
  - the merchant asked to **keep it on** (backup for unreliable internet, or agreed to the monthly fee) → on purpose
  - it was turned on during an outage and **never turned off** → likely still on from the outage
  - it was **turned off at the merchant's request** and shows up again → unexpected; call first
  - no cellular ticket at all → unknown; the main group to call

Format phone numbers as `###-###-####`.

## 5. Build the Excel file

Columns, one row per merchant in list order:

| Column | Content |
| :--- | :--- |
| MID | From the list |
| Merchant (your list) | Name as given |
| Zoho Account Name | Exact Zoho name, or `NOT FOUND` / contact-only note |
| Name Match | From step 2 |
| Contact Phone (Zoho) | Primary contact phone, or `(none on contact)` |
| Other Phones (tickets/comments) | Extra numbers, separated by `; ` |
| Source of Other Phones | Ticket number, type and date for each extra number, plus email if useful |
| Cellular / Wireless Manager History | Short dated summary from step 4, ending with a verdict (on purpose / probably still on from an outage / should be off / no record) |
| Zoho Account Link | Account (or contact) web URL, shown as "Open in Zoho" |

Formatting: bold header row with a dark fill, text wrapped, top row frozen, a filter on every column, and yellow on any row whose Name Match does not start with `Yes`.

On the desktop, write the rows to a JSON file (a list of objects using the column names above) in a temporary folder. Then build the file straight into the user's **Downloads** folder. Never save it inside a repo: it contains customer data.

```
python scripts/build_call_list.py rows.json "%USERPROFILE%\Downloads\Clover_Cellular_Call_List_<YYYY-QN>.xlsx"
```

In a web chat with no scripts, produce the same table as a CSV (or an .xlsx if the chat can make files), with the same columns in the same order.

## 6. Reply

Give the file, then a short summary:
- which list names did not match Zoho, and what was found instead
- a compact table: MID, merchant, phone, other phones, one-line cellular verdict
- who can be skipped (on purpose), who to call first (turned off at their request but on again; or probably still on from an outage), and which numbers are shared
- what was not checked (for example, comments on routine tickets that were skipped)

Treat phone numbers and merchant details as customer data. Keep them in the output file and the reply only. Never put them in this skill, the repo, or any external service.
