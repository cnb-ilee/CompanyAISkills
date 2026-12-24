---
name: "menu-ai-converter"
version: 1.4.1
description: "Convert restaurant menu PDFs, photos and online ordering pages into a 4-tier POS menu JSON (category, item, modifier group, modifier) for MenuVisualizer, plus a QA audit report of anything that needs the owner's confirmation."
---

# Menu AI Converter

> **Purpose:** Instructions, architectural rules, and copy-paste prompt templates for AI Vision models (Gemini, Claude, GPT-4o) to accurately convert unstructured menu PDFs and photos (JPEG/PNG) into a streamlined 4-tier JSON tree containing **only necessary attributes** for POS import (KwickPOS, Clover, etc.).

## How to use

1. **Input:** the user attaches menu photos or PDFs (several pages or photos make up one menu), or gives an online ordering link. If you cannot open the link, ask the user for screenshots or the copied menu text instead. Never guess a menu you could not read.
2. **Work through the 4 phases** in section 3, in order. In a single chat you can run all four yourself; the prompts there can also be pasted one by one into any AI chat.
3. **Deliver** the JSON file and the audit report described in section 4.
4. **Show the menu:** as soon as the JSON is saved, show it to the user. Try A, then B, then C, and stop at the first that works. Showing the menu is a convenience: whatever fails here, the JSON and audit report from step 3 stand, and steps 5–7 still happen. Every time you fall back, tell the user in one plain sentence what did not work and why (from the script's `RESULT:` line), plus the fix if there is one. Do not install anything and do not ask the user to.
   - **A. MenuVisualizer desktop app (preferred, Windows):** run
     ```
     powershell -ExecutionPolicy Bypass -File "<this skill's folder>\scripts\open-in-visualizer.ps1" -Path "<full path to the .json>"
     ```
     It opens MenuVisualizer in live mode at its own default size and position; never move or resize the MenuVisualizer or Claude windows. MenuVisualizer then **reloads the menu by itself within about two seconds of every save** and keeps the selected node, so run the script once per menu, not after each edit; run it again only for a different JSON file (an open live-mode app just switches to it). The script finds the app at `-Exe`, else the `MENU_VISUALIZER_EXE` environment variable, else `Downloads\MenuVisualizerEXE\MenuVisualizer.exe`, and its last line is `RESULT: <code> <explanation>`:
     | Code | Meaning | What to do |
     | --- | --- | --- |
     | 0 | Showing | Go on to step 5. |
     | 3 | App not found | **Ask the user** (with a question tool if you have one, as one question): say where you looked, then offer *I'll give the path to MenuVisualizer.exe* (they type it) or *Use the browser preview instead*. With a path, run the script again with `-Exe "<path>"`; if that works, offer to remember it for next time by setting the user's `MENU_VISUALIZER_EXE` environment variable (only on their yes; on Windows `setx MENU_VISUALIZER_EXE "<path>"`, which takes effect in new sessions). If the path also fails, say why and go to B. If they choose the browser, go to B. |
     | 4 | App too old for live mode | Tell the user their MenuVisualizer.exe needs updating for live preview. Go to B. |
     | 5 | App is open in normal mode | Ask the user to close MenuVisualizer (after saving anything they need), then run the script again. Never close it yourself. If they would rather not, go to B. |
     | 1 or no PowerShell | Other failure, or not Windows | Tell the user the error in one sentence (skip this on Mac/Linux, where the app does not run). Go to B. |
   - **B. Browser preview (no install, any OS):** render a preview page next to the JSON with the script in this skill's `scripts/` folder (it needs only Python 3, or PowerShell on Windows):
     ```
     python  "<this skill's folder>/scripts/render_preview.py" "<path to the .json>"
     powershell -ExecutionPolicy Bypass -File "<this skill's folder>\scripts\render_preview.ps1" -Path "<path to the .json>"
     ```
     It writes `<name>.preview.html` beside the JSON and prints its path and `file://` URL. Open that URL in the browser your agent can drive (in the Claude desktop app, the built-in browser pane beside the chat). After each round of edits, run the script again and reload the page.
     - **If the browser will not open the `file://` URL** (some agent browsers only open web addresses): render into a new empty folder (`-o <new folder>/<name>.preview.html`, or `-Out` for the PowerShell script) so it holds nothing else, serve only that folder on this computer with `python -m http.server <free port> --bind 127.0.0.1 --directory "<new folder>"`, and open `http://127.0.0.1:<port>/<name>.preview.html`. Stop the server once the page has loaded (the page stays open); start it again for each reload. Never serve the user's own folders.
     - If you cannot run either script or have no browser you can drive, go to C.
   - **C. Manual:** tell the user to open `viewer/menu-viewer.html` from this skill's folder (give the full path) in any browser and load the JSON with its **Import** button (and import it again after each change). It works offline and needs nothing installed.
   - **Finally**, tell the user in one line what is showing (A, B or C) and where the JSON and audit report are. Example: *"Showing in MenuVisualizer (live). Files: C:\Menus\sakura_menu.json and sakura_audit.md."*

   In A and B the user sees MenuVisualizer's own interface (menu hierarchy tree, Node Inspector, Issues tab). The browser page is built into one file from the MenuVisualizer project, so it looks and audits the same as the desktop app, and its Issues tab also checks the rules in section 2: items that would ring up at 0.00, shared group names with different options, "choice of" with no options, broken min/max, empty groups and leftover `raw_options`. "No printers / routing" issues are expected in both, since a printed menu has no printer setup. Excel import and export need the desktop app.
5. **Ask the open questions:** right after step 4, **whether or not a preview could be shown**, go through the audit report's open questions (everything it lists for confirmation: missing or blurry prices, market-price items, placeholder option lists, scope questions, suspected typos) and **ask them in the chat**. Do not just point the user at the `.md` file.
   - **Order:** ask the ones that change what a customer pays first (missing, blurry or 0.00 prices, market price), then which items an option applies to, then placeholder lists, then spelling.
   - **Each question** stands on its own: name the item (and category), quote what the menu shows in a few words, say what the JSON does now, and offer 2–4 concrete answers drawn from the menu, the current choice first. Example: *"Sandwiches: the menu says 'Add fries +2' under Burgers only. Right now it is on the 3 burgers. Should it also go on the 4 sandwiches?"*: *Burgers only (as now)* / *Burgers and sandwiches*.
   - **How to ask:** if you have a question tool (such as AskUserQuestion), use it, up to 4 questions per round. Otherwise send one numbered list, each with its options, so the user can answer briefly ("1 B, 2 keep, 3 price 4.50"). Ask in rounds until nothing is left or the user says to stop.
   - **After each round:** apply the answers to the JSON (with option B, re-render and reload the page; with C, ask the user to import it again), and update the audit report (see section 4). An answer like "skip", "not sure" or "ask the owner" leaves that question open, marked *Ask the owner*. Never fill in a price or choice the user did not give: keep the current value and leave the question open.
6. **Fix loop:** while the user reviews the menu, make every correction **in the same JSON file** (edit it in place; do not save a new file per revision). MenuVisualizer (option A) picks up each save by itself; with the browser page (option B), run the script again and reload; with C, the user imports the file again. If the JSON no longer parses, A and B show the line and column of the error. Use the Issues list as your own checklist too, and keep the audit report in step with the fixes.
   - `viewer/menu-viewer.html` is generated: do not edit it by hand. To pick up MenuVisualizer changes, run `tools/standalone_preview/build_preview.py --out <this skill>/viewer/menu-viewer.html` in the MenuVisualizer project.
7. **Next step for the user:** once they are satisfied, export the Clover or KwickPOS import spreadsheet from MenuVisualizer (with B or C, first load the `.json` there with **Import**, on any computer that has the app).

## 1. System Architecture & The Streamlined 4-Tier Tree

MenuVisualizer strictly enforces a 4-tier hierarchical tree:

```
Level 0: Root (type: "root")
  └── Level 1: Category (type: "category")
        └── Level 2: Item (type: "item")
              └── Level 3: Modifier Group (type: "modifier_group")
                    └── Level 4: Modifier Choice (type: "modifier")
```

### Streamlined JSON Schema Contract (Essential Attributes Only)

The JSON structure is stripped of unnecessary boilerplate, synthetic IDs, and default flags. The backend ingestion engine automatically applies system defaults upon import.

```json
{
  "name": "Restaurant Name Menu",
  "children": [
    {
      "name": "Appetizers",
      "type": "category",
      "children": [
        {
          "name": "Pork Gyoza (6 pcs)",
          "type": "item",
          "alt_name": "焼き餃子",
          "details": {
            "base_price": 7.95,
            "price_type": "Fixed",
            "description": "Pan-fried pork and vegetable dumplings"
          },
          "children": [
            {
              "name": "Preparation Style",
              "type": "modifier_group",
              "details": {
                "min_select": 1,
                "max_select": 1
              },
              "children": [
                {
                  "name": "Pan Fried",
                  "type": "modifier",
                  "details": {
                    "price": 0.00
                  }
                },
                {
                  "name": "Steamed",
                  "type": "modifier",
                  "details": {
                    "price": 0.00
                  }
                }
              ]
            }
          ]
        }
      ]
    }
  ]
}
```

### Unnecessary Structure Removed

* ❌ **No `id` or `"id": null`:** POS systems auto-generate their own unique internal IDs during bulk import.
* ❌ **No synthetic default flags:** Eliminated `cost`, `sku`, `printers`, `hidden`, `show_on_pos`, `taxable`, `discountable`, `errors` from items.
* ❌ **No nested `extra_fields.Description`:** Clean `"description"` directly in `details`.
* ❌ **No `required_qty`, `max_qty`, or `errors` on modifiers:** Modifiers only need `name`, `type: "modifier"`, and `details: { "price": <number> }`.
* ❌ **No empty `details: {}` on categories:** Categories only need `name`, `type: "category"`, and `children`.
* ❌ **No empty `children: []` on modifiers:** Modifiers are leaf choices and do not declare children.
* ❌ **No `"alt_name": null`:** `alt_name` is omitted entirely unless an alternative foreign language is physically printed on the menu.

## 2. Mandatory Architectural Rules

> Prices in this skill's examples are US dollar amounts written without the dollar sign ("Tofu 13.00" means 13 dollars). Read the menu's own currency symbols as usual.

1. **Only Necessary Attributes:**
   * Output only what is physically printed on the menu: names, prices, descriptions, and choices.
   * Do NOT populate dummy SKUs, inventory counts, costs, or printer lists.

2. **Strict Placement (No Modifiers on Categories & No Fake "Sides" Categories):**
   * Categories can **ONLY** contain items in their `children` array.
   * Modifiers and Modifier Groups can **NEVER** be attached directly to a category; they must strictly belong to an `item`.
   * **Sides Boxes Are Modifiers, Not Menu Categories:** When a menu prints a *"SIDES"* box on the Breakfast or Dinner page (e.g. Breakfast Sides vs. Dinner Sides), do **not** create top-level `"Breakfast Sides"` or `"Dinner Sides"` categories unless they are explicitly sold as standalone items. Instead, treat them as **modifier choices** (`price: 0.00` when included with an entrée) and attach them to the specific Breakfast or Dinner items that state *"choice of side"* or *"served with two sides"*.

3. **Category-Wide Inheritance:**
   * If a menu note applies to a whole section (e.g. *"All Entrees served with choice of Somen or Kal-Guksu"*, or *"Choice of Dressing with all Salads"*), you **must clone and attach that modifier group to every single item** in that category.

4. **Menu-Faithful Pricing Partitioning (Full-Price Options vs. Base + Surcharge):**
   * Always stick strictly to how prices are printed on the physical menu—never perform subtraction math to invent synthetic deltas when full option prices are explicitly printed:
   * **Case A — Full Prices Listed per Option (Zero Base Price):** When a dish or drink lists multiple options/sizes/proteins with each option's **full price** printed on the menu (e.g. *"Pad Thai: Tofu 13.00, Chicken 14.50, Beef 16.00, Shrimp 17.50"* or *"Small 5.50 / Large 6.75"*):
     * Set the item `base_price` to `0.00`.
     * Put the exact **full printed price** directly on each modifier choice:
       * *Tofu:* `13.00`
       * *Chicken:* `14.50`
       * *Beef:* `16.00`
       * *Shrimp:* `17.50`
     * Set `min_select: 1, max_select: 1` (required choice so an order cannot be rung up at `0.00`).
   * **Case B — Base Item Price + Incremental Add-On / Topping Surcharges:** When the item has its own printed base price and modifiers represent optional toppings, upgrades, or add-ons printed with incremental `+` prices (e.g. Boba toppings `+0.75`, *"Add bacon +5"*, *"Beef bacon +1"*, *"Add cheese 1.50"*):
     * Keep the item's printed `base_price` on the item (e.g. `13.00` or `5.00`).
     * Put only the printed **additional surcharge** on each modifier choice (`0.75`, `5.00`, `1.00`, `1.50`).

5. **"Choice Of" Reference Resolution & Shared Option Pools:**
   * Whenever an item description states **"choice of \[X\]"** (e.g. *"choice of meat"*, *"choice of cheese"*, *"choice of egg"*, *"choice of side"*), it **always requires a `modifier_group`** for that specific choice—never leave it text-only in the description.
   * **Cross-Item Reference Lookup:** If the item itself does not list the options inline, check the rest of the menu (such as a *"Create Your Own"* builder section or a page-level *"SIDES"* box) for the canonical list of choices and their printed dollar upcharges:
     * **Eggs:** Use the printed egg styles (e.g. *Sunny side, Scrambled, Over easy, Over medium, Over hard, Egg whites, Fried* at `0.00`). Match `min_select` / `max_select` to the egg count (*"Two eggs"* $\rightarrow$ `min_select: 2, max_select: 2`; *"Three eggs"* $\rightarrow$ `min_select: 3, max_select: 3`).
     * **Meats:** Use the printed meat list and carry over any specified upcharges (e.g. *Pork bacon, Pork patty, Ham, Turkey bacon, Turkey patty* at `0.00`; *Beef bacon* at `+1.00`).
     * **Cheeses:** Use the printed cheese list (e.g. *American, Cooper Sharp, Provolone, Cheddar, Pepper jack* at `0.00`).
     * **Sides (Meal-Period Scoped):** Match Breakfast *"choice of side"* items to the Breakfast Sides list, and Dinner *"choice of side"* / *"served with two sides"* items to the Dinner Sides list (`min_select: 1, max_select: 1` for one side; `min_select: 2, max_select: 2` for two sides).
   * **Inline Restricted Choices:** If an item explicitly restricts its options inline (e.g. *"Canadian bacon or pork roll"*, *"Scrambled or fried"*, *"Choice of bacon, ham, or pork roll"*), use **only** those specific inline options rather than the full global list.

6. **Included Choices vs. Optional Add-ons (Split by Tier/Price):**
   * **Included Choices (e.g., Choice of Side, Choice of Cheese):** `min_select: 1, max_select: 1`. Default option is `price: 0.00` (plus any printed item-specific upcharge like `+1.00`).
   * **Optional Add-ons with Different Price Points:** When an item lists multiple add-on categories at different base prices (e.g. *"Add cheese 1.50, Add meat 2.75, Add veg 1.00"* on a Build-Your-Own Omelet), create **separate modifier groups** (`Add Cheese`, `Add Meat`, `Add Veg`, each with `min_select: 0`) populated with the corresponding options at each group's printed base price point—do **not** lump them into a single generic `"Add-ons"` group.
   * **Missing Sub-Option Lists (Placeholder Rule):** If a menu specifies an add-on category without listing individual options (e.g. *"Add veg 1.00"* on an omelet), populate standard, menu-appropriate placeholder options (e.g. *Spinach, Onions, Peppers, Mushrooms, Tomatoes, Jalapeños* at `1.00`) and flag the list in the Phase 4 Audit Report for owner confirmation.
   * **Removals / Exclusions (e.g., "No Onions"):** `price: 0.00`.

7. **Strict `alt_name` Policy:**
   * `alt_name` is **ONLY** included when an alternative language (Korean, Japanese, Chinese, Spanish) is explicitly printed on the physical menu alongside the English name.
   * If only an English name is printed, **omit `alt_name` completely**. Never machine-translate or invent foreign text.

8. **Pricing Policy (Single Base, Variable/Market Price & Dual Pricing):**
   * **Default (`Fixed`):** Retrieve the single printed price as `base_price` (float) and set `"price_type": "Fixed"`. When full option prices are placed directly on required modifiers (Rule 4, Case A), set `"base_price": 0.00` and `"price_type": "Fixed"`.
   * **Variable / Market Price (`Variable`):** Whenever a menu uses a non-fixed price indicator (such as `M.P.`, `MP`, `Market Price`, `Seasonal`, `Daily Price`, `Ask`, or an unlisted price on an item without priced option tiers), set `"base_price": 0.00` and `"price_type": "Variable"` in `details`. Always flag `"Variable"` items in the Phase 4 Audit Report for owner confirmation.
     * *POS Export Mapping:* Clover maps `price_type: "Variable"` to `Price Type = "Variable"` (with blank `Price`); KwickPOS maps it to `Unit = "Ask Price"` (with `Price = "0.00"`).
   * **Dual Pricing:** Only if the menu explicitly prints separate Cash and Card prices side-by-side (e.g., *"Cash 10.00 / Card 10.40"*), populate `details.pricing_vectors: {"cash": 10.00, "card": 10.40}`.

9. **Preserve Menu Grouping & Disambiguate Modifier Group Names (POS Export Safety):**
   * When a customization box or section header exists on the physical menu (e.g. *"ROLL CUSTOMIZATIONS & ADD-ONS"*), keep it as **ONE unified modifier group** matching the printed title, rather than artificially fragmenting it into many micro-groups.
   * **Unique Group Naming Across Different Option Sets:** Never reuse generic group names (such as `"Add-ons"`, `"Meat Choice"`, or `"Flavor Choice"`) across items that have **different** underlying modifier lists. Prefix or scope the group name to the item/context (e.g. `"Waffle Add-ons"`, `"Salad Add-ons"`, `"Benedict Meat Choice"`, `"Ice Cream Flavor"`, `"Vodka Seltzer Flavor"`).
   * **Why This Matters for POS Bulk Import (KwickPOS / Clover):** Tabular POS importers map modifier groups by `Group ID` and `Group Name`. Reusing identical generic names or leaving `Group ID` blank causes POS importers to overwrite option lists or collapse every modifier across the entire menu into a single group.

10. **Category Bundle & Platter Pickers (Cross-Category Selection Groups):**
    * When a combo, party platter, or boat specifies a bundle choice from an existing category (e.g. *"Any 5 Regular Rolls & 5 Special Rolls"*, *"Any 8 Special Rolls"*, *"Any 12 Regular Rolls"*, or *"Boat B: ... and any 1 special roll"*):
      * The AI must create modifier groups containing the items from that referenced category as choices with `price: 0.00`.
      * Set the exact selection constraints to match the requested quantity:
        * *"Any 5 Regular Rolls"*: `name: "Choose 5 Regular Rolls"`, `min_select: 5, max_select: 5, auto_popup: true`.
        * *"Any 5 Special Rolls"*: `name: "Choose 5 Special Rolls"`, `min_select: 5, max_select: 5, auto_popup: true`.
        * *"Any 8 Special Rolls"*: `name: "Choose 8 Special Rolls"`, `min_select: 8, max_select: 8, auto_popup: true`.
        * *"Any 12 Regular Rolls"*: `name: "Choose 12 Regular Rolls"`, `min_select: 12, max_select: 12, auto_popup: true`.
        * *"Any 1 Special Roll"*: `name: "Choose 1 Special Roll"`, `min_select: 1, max_select: 1, auto_popup: true`.

## 3. The 4-Phase AI Execution Workflow

Dense multi-page menus require a phased approach to prevent dropped items, incorrect modifier scoping, or missing options.

```
[ Menu Image / PDF ] 
       │
       ▼
[ Phase 1: Category & Item Skeleton ] ──► Extracts 100% of dishes & prices (streamlined)
       │
       ▼
[ Phase 2: Modifier & Option Hunting ] ──► Catalogs all customizations, side boxes & builder pools
       │
       ▼
[ Phase 3: Scope Resolution & Math ] ──► Resolves "choice of" pools, partitions prices & builds 4-tier JSON
       │
       ▼
[ Phase 4: Visual Audit & QA ] ────────► Cross-checks with menu & flags ambiguities
```

### Phase 1: Category & Item Skeleton Extraction

**Goal:** Establish the complete menu catalog without missing a single category or item, while keeping standalone side/builder boxes out of top-level categories.

#### Prompt for Phase 1:

```text
You are Phase 1 of a Restaurant Menu Digitization Pipeline: Skeleton Specialist.
Analyze the attached menu (image or PDF). Extract all categories and all items.

CRITICAL RULES:
1. ONLY NECESSARY ATTRIBUTES: Do NOT output "id", "printers", "sku", "cost", or boolean flags. Keep output minimal.
2. NO FAKE SIDE CATEGORIES: Do NOT turn meal-accompaniment "SIDES" boxes (e.g., Breakfast Sides or Dinner Sides meant for "choice of side" entrées) into top-level item categories. Capture them as reference notes for Phase 2.
3. ALT NAME: Only include "alt_name" if an alternate language (Korean, Japanese, Chinese, etc.) is printed on the physical menu. If only English is printed, do not include "alt_name".
4. PRICING: Extract numeric prices as floats (e.g. 12.50) with "price_type": "Fixed". If an item has no single base price because its options list full prices (e.g., Small 5 / Large 6, or Tofu 13 / Chicken 14.50), use 0.00 and "price_type": "Fixed". If the menu indicates Market Price (e.g., "M.P.", "MP", "Market Price", "Seasonal", "Ask"), use "base_price": 0.00 and "price_type": "Variable".
5. PRESERVE DESCRIPTIONS & OPTIONS:
   - "description": Item description text.
   - "raw_options": If an item or category has notes (e.g. "Choose Somen or Kal-Guksu", "choice of meat, choice of side", "Add Chicken +3.50"), capture that text in details["raw_options"] for Phase 2.
6. Keep category and item "children" arrays empty ([]).

OUTPUT FORMAT:
Return ONLY clean JSON conforming to this minimal structure:
{
  "name": "<Restaurant Name>",
  "children": [
    {
      "name": "<Category Name>",
      "type": "category",
      "children": [
        {
          "name": "<Item Name>",
          "type": "item",
          "details": {
            "base_price": <number>,
            "price_type": "<Fixed|Variable>",
            "description": "<Description>",
            "raw_options": "<Any detected options text>"
          },
          "children": []
        }
      ]
    }
  ]
}
```

### Phase 2: Modifier, Side Box & Builder Pool Discovery

**Goal:** Catalog every customization, size variation, protein/egg/cheese/side pool, add-on tier, and exclusion rule on the menu.

#### Prompt for Phase 2:

```text
You are Phase 2 of a Restaurant Menu Digitization Pipeline: Modifier & Option Hunter.
Examine the attached menu image/PDF and catalog every customization, option pool, side list, and add-on.

CATALOG INTO THREE LISTS:

1. Shared Option Pools & Side Boxes (Referenced by "choice of ..." items):
   - Breakfast vs. Dinner Sides boxes (note exact items and meal period).
   - Build-Your-Own / Create-Your-Own master lists (e.g., Breads, Egg styles, Meats, Cheeses) along with any upcharge prices (e.g., "Beef bacon +1", "Croissant +1").
   - Drink/boba topping lists and incremental topping prices (e.g., "Boba +0.75", "Cheese foam +1.00").

2. Category-Wide Options (Apply to all items in a section):
   - Header/footer notes (e.g., "All Entrees served with choice of Miso Soup or House Salad").
   - Section add-ons (e.g., "Add Chicken (+3) to any Salad").
   - Global choices (e.g., "Choose Somen or Kal-Guksu noodles for all noodle dishes").
   - Spice levels (e.g., "Spice 1-5 available on all curries").

3. Item-Specific Options (Apply only to a specific dish):
   - Full-price option tiers (e.g., "Pad Thai: Veggie 12, Chicken 14, Beef 16, Shrimp 17" or "Small 5, Large 6" — note that these carry full prices on the options with a 0.00 item base).
   - "Choice of" triggers in descriptions (e.g., "choice of meat", "choice of cheese", "choice of side", "two eggs your way", "served with two sides").
   - Multi-tier add-ons with incremental base prices (e.g., "Add cheese 1.50, Add meat 2.75, Add veg 1.00", "Add bacon +5").
   - Inline restricted choices & removals (e.g., "Canadian bacon or pork roll", "Scrambled or fried", "With or without onions").

Output a structured Markdown list organizing all discovered options by Shared Pools, Category, and Item.
```

### Phase 3: Scope Resolution & Menu-Faithful Pricing Assembly

**Goal:** Combine the Phase 1 skeleton and Phase 2 options list, resolve all `"choice of"` references from shared pools, split tiered add-ons, disambiguate group names, apply menu-faithful pricing rules, and assemble the streamlined 4-tier JSON.

#### Prompt for Phase 3:

```text
You are Phase 3 of a Restaurant Menu Digitization Pipeline: Synthesis & Pricing Engine.
Given the Phase 1 Skeleton JSON and the Phase 2 Options Catalog, build the complete streamlined 4-tier JSON tree.

CRITICAL RULES:
1. STREAMLINED ATTRIBUTES ONLY:
   - Root: "name", "children".
   - Category: "name", "type": "category", "children".
   - Item: "name", "type": "item", "details": { "base_price": <number>, "price_type": "<Fixed|Variable>", "description": "<text>" }, "children": [ ...modifier_groups... ].
   - Modifier Group: "name", "type": "modifier_group", "details": { "min_select": <number>, "max_select": <number> }, "children": [ ...modifiers... ].
   - Modifier Choice: "name", "type": "modifier", "details": { "price": <number> }.
   - Do NOT include "id", "cost", "sku", "printers", "hidden", or "errors".
   - Include "alt_name" ONLY when bilingual text is physically printed on the menu.
2. RESOLVE ALL "CHOICE OF" REFERENCES:
   - Every item stating "choice of [egg/meat/cheese/side]" MUST have a corresponding modifier_group attached.
   - If options are not listed inline on that item, populate them from the menu's master builder/sides list (e.g. Create Your Own Eggs/Meats/Cheeses, Breakfast Sides, Dinner Sides), preserving upcharge prices (e.g. Beef bacon +1.00) while keeping included choices at 0.00.
   - Match egg selection counts ("Two eggs" -> min_select: 2, max_select: 2; "Three eggs" -> min_select: 3, max_select: 3) and side counts ("choice of side" -> 1; "two sides" -> 2).
   - If options ARE listed inline (e.g. "Canadian bacon or pork roll"), use ONLY those inline options.
3. SPLIT TIERED ADD-ONS BY PRICE POINT:
   - When an item lists multiple add-on categories with distinct prices (e.g. "Add cheese 1.50, Add meat 2.75, Add veg 1"), create separate modifier groups ("Add Cheese", "Add Meat", "Add Veg", min_select: 0) using the corresponding options at each group's base price point.
4. DISAMBIGUATE MODIFIER GROUP NAMES:
   - Never reuse a generic group name (like "Add-ons", "Meat Choice", or "Flavor Choice") for different sets of options. Scope the group name to the item (e.g. "Waffle Add-ons", "Salad Add-ons", "Benedict Meat Choice", "Ice Cream Flavor", "Vodka Seltzer Flavor") so POS imports never merge or overwrite groups.
5. SCOPE RESOLUTION & MENU-FAITHFUL PRICING:
   - Category-Wide Options: Attach the modifier group to EVERY SINGLE ITEM under that category. Never attach to the category itself.
   - Full-Price Options on Menu (e.g., "Chicken 14, Beef 16, Shrimp 18" or "Small 5, Large 6"): Set item "base_price" to 0.00 and put the FULL printed price directly on each modifier choice (14.00, 16.00, 18.00), with min_select: 1, max_select: 1.
   - Base Price + Add-On / Topping Surcharges (e.g., Boba toppings +0.75, Add bacon +5, Beef bacon +1): Keep the item's printed "base_price" on the item and put ONLY the incremental surcharge price on the modifiers.
   - Variable / Market Price Items (e.g., "M.P.", "MP", "Market Price", "Seasonal", "Ask"): Set "base_price": 0.00 and "price_type": "Variable". All other items use "price_type": "Fixed".
6. CLEANUP:
   - Remove temporary "raw_options" from details.
   - If an item has no modifiers, leave "children" as [].

Output the complete, final streamlined 4-tier JSON tree.
```

### Phase 4: Visual Audit & Ambiguity Review (QA)

**Goal:** Cross-check the constructed JSON against the original menu image/PDF. Flag any ambiguities, blurry text, placeholder lists, or skipped items for human review.

#### Prompt for Phase 4:

```text
You are Phase 4 of a Restaurant Menu Digitization Pipeline: Quality Assurance & Visual Auditor.
Compare the generated Phase 3 JSON directly against the original menu image/PDF.

AUDIT TASKS:
1. Missing Items & No-Fake-Category Check:
   - Verify every printed dish on the menu appears in the JSON.
   - Verify that accompaniment "SIDES" boxes are modeled as modifier groups on the appropriate Breakfast/Dinner entrées, not standalone categories.
2. "Choice Of" & Modifier Completeness Check:
   - Verify every item mentioning "choice of meat/egg/cheese/side" or "two eggs/three eggs" has its required modifier groups attached with accurate min_select/max_select counts and upcharges.
   - Verify no two modifier groups with different options share the exact same generic Group Name.
3. Price Verification:
   - Verify that items with full-price option tiers use base_price: 0.00 with full prices on required modifiers (min_select: 1), while items with base prices + add-on surcharges (e.g. +1, +5, boba toppings) retain their base_price with incremental modifier prices.
   - Verify that items with Market Price / "M.P." / "Seasonal" / "Ask" indicators have "price_type": "Variable" and "base_price": 0.00.
   - Flag any items with 0.00 price that do NOT have priced required modifiers (e.g. Variable / Market Price or missing price).
   - Flag any blurry or illegible numbers where a guess was made.
4. Schema Verification:
   - Verify only necessary attributes are included (no dummy IDs, no default flags).
   - Verify "alt_name" is only included where bilingual text is printed on the physical menu.
5. Ambiguity, Placeholder & Scope Flags:
   - Flag any placeholder modifier lists added where the menu omitted sub-options (e.g., standard vegetables for "Add veg 1.00").
   - Flag ambiguous rules (e.g. "Does 'Add Fries +2' apply to all Sandwiches or only Burgers?").
6. Spelling & Grammar:
   - Note any typos found on the printed menu (e.g. "Avacado", "Chiken").

OUTPUT:
1. The Final Approved JSON (with any corrections applied).
2. An "AUDIT & ATTENTION REPORT" in Markdown detailing:
   - ⚠️ Ambiguities & Placeholder Lists Needing Human Confirmation
   - ❓ Suspected Missing Prices or Market Price Items
   - 🔍 Scope Questions for Restaurant Owner
```

## 4. Output Delivery & POS Export Rules

Once the AI generates the finalized menu tree:

1. **Deliver JSON for Download:** Return the complete, valid streamlined 4-tier JSON structure ready for the end user to download (e.g., `<restaurant_name>_menu.json`).
2. **Tabular POS Import Mapping (KwickPOS / Clover Excel/CSV):** When converting the 4-tier JSON tree into a flat spreadsheet import (such as `kwickpos.xlsx`):
   * Assign a unique integer **`Group ID`** (`1, 2, 3...`) to every distinct modifier group in the `Global Modifiers` sheet—never leave `Group ID` blank, or the POS importer will collapse all modifiers into a single group.
   * Ensure every `Group Name` is unique per distinct option set.
   * Separate multiple modifier groups on an item using a clean semicolon delimiter (`;`) with **no trailing spaces** (e.g., `Choose 2 Eggs;Choice of Side;Choice of Meat`).
3. **Deliver Audit Report as a Downloadable `.md` File:** Always populate and save the Section B "AUDIT & ATTENTION REPORT" as a standalone Markdown file (e.g., `<restaurant_name>_audit.md`) alongside `<restaurant_name>_menu.json` for the end user to download and review flagged items (e.g., Variable / Market Price items, unlisted prices, placeholder veggie lists, or ambiguous modifier scopes).
   * The report is also the record of the questions asked in the chat (How to use, step 5). Keep two sections and update the file after every round of answers:
     * **Open questions:** numbered, each with the item, what the menu shows, what the JSON does now, and the options. Mark the ones the user passed on as *Ask the owner*.
     * **Resolved:** each answered question with the answer and what changed in the JSON (e.g. *"Udon: added 'Broth Choice' (Pork, Miso, Soy at 0.00), confirmed in chat 2026-12-17"*).
   * Never delete a question: move it from Open to Resolved. When nothing is open, say so at the top of the report.
