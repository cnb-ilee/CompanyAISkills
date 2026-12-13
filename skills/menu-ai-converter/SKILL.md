---
name: "menu-ai-converter"
version: 1.0.1
description: "Convert restaurant menu PDFs, photos and online ordering pages into a 4-tier POS menu JSON (category, item, modifier group, modifier) for MenuVisualizer, plus a QA audit report of anything that needs the owner's confirmation."
---

# Menu AI Converter

> **Purpose:** Instructions, architectural rules, and copy-paste prompt templates for AI Vision models (Gemini, Claude, GPT-4o) to accurately convert unstructured menu PDFs and photos (JPEG/PNG) into a streamlined 4-tier JSON tree containing **only necessary attributes** for POS import (KwickPOS, Clover, etc.).

## How to use

1. **Input:** the user attaches menu photos or PDFs (several pages or photos make up one menu), or gives an online ordering link. If you cannot open the link, ask the user for screenshots or the copied menu text instead. Never guess a menu you could not read.
2. **Work through the 4 phases** in section 3, in order. In a single chat you can run all four yourself; the prompts there can also be pasted one by one into any AI chat.
3. **Deliver** the JSON file and the audit report described in section 4.
4. **Next step for the user:** upload the `.json` into MenuVisualizer (**Upload** accepts `.json` menu trees), review it there, fix anything in the audit report, then export the Clover or KwickPOS import spreadsheet.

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
