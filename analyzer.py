import csv
import os

# ============================================================
# RULES CONFIGURATION — This is the ONLY section you ever edit.
# Each rule is a dictionary. The engine below applies every rule
# to every row automatically. To add new analysis, add a new rule.
# ============================================================
RULES = [
    {
        "name": "Wasted Spend",
        "emoji": "💸",
        "description": "Cost above threshold with zero conversions",
        "conditions": [
            {"column": "cost",        "operator": ">=",           "value": 500},
            {"column": "conversions", "operator": "==",           "value": 0},
        ],
        "display_columns": ["search_term", "cost", "conversions", "clicks"],
    },
    {
        "name": "Negative Keyword Suggestions",
        "emoji": "🚫",
        "description": "All zero-conversion terms worth blocking",
        "conditions": [
            {"column": "conversions", "operator": "==", "value": 0},
        ],
        "display_columns": ["search_term", "cost", "clicks"],
    },
    {
        "name": "High Intent Terms",
        "emoji": "✅",
        "description": "Converting terms containing buying-signal words",
        "conditions": [
            {"column": "conversions",  "operator": ">",            "value": 0},
            {"column": "search_term",  "operator": "contains_any", "value": ["buy", "price", "demo", "purchase", "software", "system"]},
        ],
        "display_columns": ["search_term", "conversions", "cost"],
    },
    {
        "name": "High Cost Low ROAS Terms",
        "emoji": "📉",
        "description": "Spending significantly but returning poor ROAS (below 2x)",
        "conditions": [
            {"column": "cost",  "operator": ">=", "value": 500},
            {"column": "roas",  "operator": "<",  "value": 2},
        ],
        "display_columns": ["search_term", "cost", "roas", "conversions"],
    },
    {
        "name": "High CTR Low Conversion Terms",
        "emoji": "⚠️",
        "description": "People click but don't convert — possible landing page or intent mismatch",
        "conditions": [
            {"column": "ctr",         "operator": ">=", "value": 0.05},
            {"column": "conversions", "operator": "==", "value": 0},
        ],
        "display_columns": ["search_term", "ctr", "clicks", "conversions"],
    },
]
# To add a new rule for a new column (e.g. "Quality Score < 5 with high cost"):
# Just add a new dictionary here following the same structure.
# The engine will pick it up automatically — no other code changes needed.


# ============================================================
# ENGINE — Do not edit this section unless you want to add
# a new type of operator (like "starts_with" or "ends_with").
# ============================================================

def normalize_column_name(name):
    """Converts any column name to lowercase with underscores.
    'Search Term', 'search term', 'Search_Term' all become 'search_term'.
    This means rules don't break when CSV formatting varies."""
    return name.strip().lower().replace(" ", "_")

def load_csv(filename):
    """Reads the CSV and normalizes all column names immediately on load.
    From this point on, the rest of the code never sees the original column names."""
    rows = []
    with open(filename, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            normalized_row = {normalize_column_name(k): v.strip() for k, v in row.items()}
            rows.append(normalized_row)
    return rows

def evaluate_condition(row, condition):
    """Applies a single condition to a single row.
    This is the core of the engine — it handles every operator type.
    If you need a new operator (e.g. 'starts_with'), add it here once."""
    column   = condition["column"]
    operator = condition["operator"]
    value    = condition["value"]

    # If the column doesn't exist in this row, the condition automatically fails
    # This handles 'exceptional columns' — the rule just won't match rows missing that column
    if column not in row:
        return False

    raw = row[column]

    # Text-based operators — no number conversion needed
    if operator == "contains_any":
        return any(kw in raw.lower() for kw in value)
    if operator == "contains":
        return value.lower() in raw.lower()
    if operator == "not_contains":
        return value.lower() not in raw.lower()

    # Numeric operators — convert the cell value to a float for comparison
    try:
        numeric_value = float(raw)
    except ValueError:
        return False  # Cell isn't a number, so numeric condition can't apply

    if operator == ">=": return numeric_value >= value
    if operator == "<=": return numeric_value <= value
    if operator == ">":  return numeric_value >  value
    if operator == "<":  return numeric_value <  value
    if operator == "==": return numeric_value == value
    if operator == "!=": return numeric_value != value

    return False  # Unknown operator — fail safely

def apply_rule(rows, rule):
    """Returns all rows where EVERY condition in a rule is satisfied.
    This is what makes it a proper rule engine — all conditions must pass."""
    matched = []
    for row in rows:
        if all(evaluate_condition(row, cond) for cond in rule["conditions"]):
            matched.append(row)
    return matched

def print_results(rule, matched_rows):
    """Prints results for one rule. Uses display_columns from the rule config
    so each rule controls its own output format."""
    print(f"\n{rule['emoji']}  {rule['name'].upper()} ({len(matched_rows)} terms)")
    print(f"    Rule: {rule['description']}")
    print()
    if not matched_rows:
        print("    No matches found.")
        return
    for row in matched_rows:
        # Only show columns that (a) the rule wants to display AND (b) actually exist in the CSV
        parts = []
        for col in rule["display_columns"]:
            if col in row:
                parts.append(f"{col}: {row[col]}")
        print("    - " + " | ".join(parts))


# ============================================================
# STARTUP — Get file from user, run all rules, print results
# ============================================================

def get_filename():
    csv_files = [f for f in os.listdir(".") if f.endswith(".csv")]
    print("\nCSV files found in this folder:")
    for f in csv_files:
        print(f"  - {f}")
    filename = input("\nType the filename to analyze: ").strip()
    if not os.path.exists(filename):
        print(f"ERROR: '{filename}' not found.")
        exit()
    return filename

def show_available_columns(rows):
    """Shows the user what columns were detected after normalization.
    Useful for writing new rules — you need to know the exact normalized name."""
    print("\nColumns detected in your CSV (use these names in RULES):")
    for col in rows[0].keys():
        print(f"  - {col}")

def save_html_report(all_results, source_filename):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    output_filename = f"analysis_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

    rule_colors = {
        "💸": "#fff3cd",
        "🚫": "#f8d7da",
        "✅": "#d1e7dd",
        "📉": "#fde8d8",
        "⚠️": "#fff3cd",
    }

    sections_html = ""
    for rule, matched_rows in all_results:
        emoji = next((r["emoji"] for r in RULES if r["name"] == rule), "")
        description = next((r["description"] for r in RULES if r["name"] == rule), "")
        color = rule_colors.get(emoji, "#f0f0f0")

        if not matched_rows:
            rows_html = "<tr><td colspan='100' style='color:#888'>No matches found.</td></tr>"
        else:
            headers = "".join(f"<th>{col}</th>" for col in matched_rows[0].keys())
            rows_html = f"<tr>{headers}</tr>"
            for row in matched_rows:
                cells = "".join(f"<td>{v}</td>" for v in row.values())
                rows_html += f"<tr>{cells}</tr>"

        sections_html += f"""
        <div class="section" style="background:{color}">
            <h2>{emoji} {rule} <span class="count">({len(matched_rows)} terms)</span></h2>
            <p class="desc">{description}</p>
            <table>{rows_html}</table>
        </div>
        """

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Search Term Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 1100px; margin: 40px auto; color: #222; }}
        h1 {{ color: #1a1a2e; border-bottom: 3px solid #4a90d9; padding-bottom: 10px; }}
        .meta {{ color: #666; margin-bottom: 30px; font-size: 14px; }}
        .section {{ border-radius: 8px; padding: 20px; margin-bottom: 25px; }}
        .section h2 {{ margin-top: 0; }}
        .count {{ font-size: 14px; color: #555; font-weight: normal; }}
        .desc {{ font-size: 13px; color: #555; margin-bottom: 12px; }}
        table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 6px; overflow: hidden; }}
        th {{ background: #1a1a2e; color: white; padding: 10px; text-align: left; font-size: 13px; }}
        td {{ padding: 9px 10px; border-bottom: 1px solid #eee; font-size: 13px; }}
        tr:last-child td {{ border-bottom: none; }}
    </style>
</head>
<body>
    <h1>🔍 Search Term Analyzer Report</h1>
    <div class="meta">
        Source file: <strong>{source_filename}</strong> &nbsp;|&nbsp; Generated: <strong>{timestamp}</strong>
    </div>
    {sections_html}
</body>
</html>"""

    with open(output_filename, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"📊 HTML report saved to: {output_filename}")
    return output_filename

# --- Run ---
filename = get_filename()
rows     = load_csv(filename)

def add_computed_columns(rows):
    """Calculates CTR, CPC, and ROAS for every row and adds them as new columns.
    This runs once after loading, so rules can reference 'ctr', 'cpc', 'roas'
    just like any column that came directly from the CSV."""
    for row in rows:
        try:
            clicks      = float(row.get("clicks", 0))
            impressions = float(row.get("impressions", 0))
            cost        = float(row.get("cost", 0))
            conv_value  = float(row.get("conversion_value", 0))

            row["ctr"]  = round(clicks / impressions, 4) if impressions > 0 else 0
            row["cpc"]  = round(cost / clicks, 2)        if clicks > 0      else 0
            row["roas"] = round(conv_value / cost, 2)    if cost > 0        else 0
        except:
            row["ctr"] = row["cpc"] = row["roas"] = 0
    return rows

rows = add_computed_columns(rows)
show_available_columns(rows)

import csv as csv_module
import datetime

def save_results_to_csv(all_results):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"analysis_output_{timestamp}.csv"
    with open(output_filename, "w", newline="", encoding="utf-8") as f:
        writer = None
        for rule_name, matched_rows in all_results:
            for row in matched_rows:
                row_to_write = {"Rule": rule_name, **row}
                if writer is None:
                    writer = csv_module.DictWriter(f, fieldnames=row_to_write.keys())
                    writer.writeheader()
                writer.writerow(row_to_write)
    print(f"\n✅ Results saved to: {output_filename}")

print("\n\n========== SEARCH TERM ANALYZER REPORT ==========")
all_results = []
for rule in RULES:
    matched = apply_rule(rows, rule)
    print_results(rule, matched)
    all_results.append((rule["name"], matched))

save_results_to_csv(all_results)
save_html_report(all_results, filename)
print("\n==================================================\n")