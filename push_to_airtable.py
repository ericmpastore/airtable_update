"""
Airtable CSV Push
==================
Reads records from a CSV file and pushes them to Airtable.

  Base:  Digital Content Calendar
  Table: Social_Media_2026
  Fields: Name, Post Date, Notes

Setup:
  1. pip install requests
  2. Fill in AIRTABLE_API_KEY and BASE_ID below
  3. Place your CSV in the same directory as this script
  4. Run: python push_to_airtable.py

Where to find your credentials:
  - API Key:  https://airtable.com/create/tokens  (Personal Access Token)
              Scope: data.records:write on your Digital Content Calendar base
  - Base ID:  Open base in Airtable → Help → API documentation → appXXXXXXXX
"""

import csv
import time
import sys
import requests

# ── CONFIGURE THESE ──────────────────────────────────────────────────────────
AIRTABLE_API_KEY = open("airtable.txt").read() # "your_personal_access_token_here"
BASE_ID          = open("base.txt").read()         # e.g. appABC123XYZ
TABLE_NAME       = "Social_Media_2026"
CSV_FILE         = "content_calendar_may2026.csv"
# ─────────────────────────────────────────────────────────────────────────────

URL = f"https://api.airtable.com/v0/{BASE_ID}/{TABLE_NAME}"

HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_API_KEY}",
    "Content-Type": "application/json"
}

# Added field checking script
def print_fields():
    schema_url = f"https://api.airtable.com/v0/meta/bases/{BASE_ID}/tables"
    resp = requests.get(schema_url, headers=HEADERS)
    tables = resp.json().get("tables", [])
    for table in tables:
        if table["name"] == TABLE_NAME:
            print(f"\nFields in '{TABLE_NAME}':")
            for field in table["fields"]:
                print(f"  → '{field['name']}' (type: {field['type']})")

print_fields()

def load_csv(filepath: str) -> list[dict]:
    """Read records from CSV and return as a list of field dicts."""
    records = []
    try:
        with open(filepath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Strip whitespace from all values
                records.append({k: v.strip() for k, v in row.items()})
    except FileNotFoundError:
        print(f"\n❌ CSV file not found: {filepath}")
        print("   Make sure the file is in the same directory as this script.\n")
        sys.exit(1)
    return records


def push_records(records: list[dict]):
    total = len(records)
    print(f"\n{'='*55}")
    print(f"  Airtable CSV Push → {TABLE_NAME}")
    print(f"  Base:    {BASE_ID}")
    print(f"  Source:  {CSV_FILE}")
    print(f"  Records: {total}")
    print(f"{'='*55}\n")

    success, failed = 0, []

    for i, record in enumerate(records, start=1):
        payload = {"fields": record}
        try:
            response = requests.post(URL, headers=HEADERS, json=payload)
            if response.status_code in (200, 201):
                print(f"  ✅ {i:02d}/{total} – {record.get('Post Date', '')} | {record.get('Name', '')}")
                success += 1
            else:
                err = response.json().get("error", {})
                err_type = err.get("type", "unknown")
                err_msg  = err.get("message", response.text)
                print(f"  ❌ {i:02d}/{total} – {record.get('Name', '')} → {err_type}: {err_msg}")
                failed.append(record.get("Name", f"Row {i}"))
        except requests.exceptions.ConnectionError:
            print(f"  ❌ {i:02d}/{total} – Connection error. Check your internet connection.")
            failed.append(record.get("Name", f"Row {i}"))
        except Exception as e:
            print(f"  ❌ {i:02d}/{total} – {record.get('Name', '')} → Exception: {e}")
            failed.append(record.get("Name", f"Row {i}"))

        # Airtable rate limit: 5 requests/sec — pause to stay safe
        time.sleep(0.25)

    print(f"\n{'='*55}")
    print(f"  Done.  {success}/{total} records pushed successfully.")
    if failed:
        print(f"\n  Failed records:")
        for name in failed:
            print(f"    • {name}")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    records = load_csv(CSV_FILE)
    push_records(records)
