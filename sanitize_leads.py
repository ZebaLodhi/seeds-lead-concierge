"""
Sanitize a Meta lead form CSV by replacing PII with realistic fake data.
Preserves structure so the agent works identically on sanitized data.
"""
import csv
import random

INPUT_FILE = "summer_camp_leads.csv"
OUTPUT_FILE = "summer_camp_leads_sanitized.csv"

FAKE_FIRST_NAMES = ["Jordan", "Casey", "Morgan", "Riley", "Avery", "Quinn", "Sage",
                    "Rowan", "Parker", "Drew", "Ellis", "Hayden", "Reese", "Skyler",
                    "Cameron", "Blake", "Finley", "Emerson", "Logan", "Taylor"]
FAKE_LAST_NAMES = ["Carter", "Bennett", "Hayes", "Reed", "Foster", "Murphy", "Coleman",
                   "Ross", "Sullivan", "Powell", "Brooks", "Howard", "Watson", "Bryant",
                   "Russell", "Diaz", "Hughes", "Price", "Myers", "Long"]
FAKE_CHILD_NAMES = ["Emma", "Liam", "Olivia", "Noah", "Ava", "Elijah", "Sophia",
                    "Mateo", "Isabella", "Lucas", "Mia", "Levi", "Charlotte", "Asher",
                    "Amelia", "Leo", "Harper", "Ezra", "Evelyn", "James"]

def sanitize_row(row, idx):
    """Replace PII fields with deterministic fake data based on row index."""
    random.seed(idx)  # Same row = same fake name every run (reproducible)

    first = random.choice(FAKE_FIRST_NAMES)
    last = random.choice(FAKE_LAST_NAMES)
    fake_parent = f"{first} {last}"
    fake_child = random.choice(FAKE_CHILD_NAMES)
    fake_email = f"{first.lower()}.{last.lower()}@example.com"
    fake_phone = f"+1555{random.randint(1000000, 9999999)}"

    if 'full_name' in row:
        row['full_name'] = fake_parent
    if 'email' in row:
        row['email'] = fake_email
    if 'phone_number' in row:
        row['phone_number'] = fake_phone
    if "what_is_your_child's_name?" in row:
        row["what_is_your_child's_name?"] = fake_child
    if 'inbox_url' in row:
        row['inbox_url'] = ''  # Strip the Facebook inbox link entirely
    return row

def main():
    with open(INPUT_FILE, encoding='utf-16') as f:
        reader = csv.DictReader(f, delimiter='\t')
        rows = [sanitize_row(row, i) for i, row in enumerate(reader)]
        fieldnames = reader.fieldnames

    # Write as standard UTF-8 CSV (cleaner than UTF-16 TSV for GitHub viewing)
    with open(OUTPUT_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Sanitized {len(rows)} leads → {OUTPUT_FILE}")
    print(f"   Real names, emails, phones replaced with fake data.")
    print(f"   Facebook inbox URLs stripped.")

main()