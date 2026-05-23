import csv
import anyio
from datetime import datetime
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

CHILD_NAME_COL = "what_is_your_child's_name?"
CHILD_AGE_COL = "how_old_is_your_child?"

INPUT_FILE = "summer_camp_leads_sanitized.csv"
OUTPUT_FILE = "drafts.md"
MAX_LEADS = None  # Change this to None to process all leads, or set a number to limit

def load_leads(filepath):
    """Read either Meta's UTF-16 TSV export or a sanitized UTF-8 CSV."""
    # Detect format by reading the first 2 bytes
    with open(filepath, 'rb') as f:
        first_bytes = f.read(2)
    is_utf16 = first_bytes == b'\xff\xfe'

    if is_utf16:
        with open(filepath, encoding='utf-16') as f:
            reader = csv.DictReader(f, delimiter='\t')
            return list(reader)
    else:
        with open(filepath, encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return list(reader)

async def draft_reply(lead):
    """Ask Claude to draft a personalized email reply to one lead."""
    parent_name = lead.get('full_name', 'there')
    child_name = lead.get(CHILD_NAME_COL, 'your child')
    child_age = lead.get(CHILD_AGE_COL, 'unknown age')
    campaign = lead.get('campaign_name', '')

    prompt = f"""Draft a short, warm email reply to this parent who submitted a Meta lead form for Seeds Academy (a preschool/daycare in Ashburn, VA).

Parent name: {parent_name}
Child name: {child_name}
Child's age: {child_age}
Campaign they responded to: {campaign}

Personalize the email using the child's name. Acknowledge their interest in the campaign topic (summer camp or school year enrollment). Invite them to schedule a tour. Keep it under 120 words. Sign off as "Seeds Academy Admissions Team"."""

    options = ClaudeAgentOptions(
        system_prompt="You are a helpful admissions assistant for Seeds Academy, a preschool in Ashburn, VA."
    )

    reply_parts = []
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    reply_parts.append(block.text)
    return ''.join(reply_parts)

async def main():
    leads = load_leads(INPUT_FILE)
    leads_to_process = leads if MAX_LEADS is None else leads[:MAX_LEADS]

    print(f"Loaded {len(leads)} leads. Processing {len(leads_to_process)}...\n")

    output_lines = [
        f"# Seeds Academy — Lead Reply Drafts",
        f"\n_Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}_",
        f"\n_Source: {INPUT_FILE} ({len(leads_to_process)} of {len(leads)} leads)_\n",
        "---\n",
    ]

    for i, lead in enumerate(leads_to_process, start=1):
        parent = lead.get('full_name', '(no name)')
        child = lead.get(CHILD_NAME_COL, '?')
        age = lead.get(CHILD_AGE_COL, '?')
        email = lead.get('email', '(no email)')
        phone = lead.get('phone_number', '(no phone)')

        print(f"[{i}/{len(leads_to_process)}] Drafting for {parent}...")

        try:
            reply = await draft_reply(lead)
        except Exception as e:
            reply = f"_Error generating draft: {e}_"
            print(f"   ⚠️  Failed: {e}")

        output_lines.append(f"## Lead #{i}: {parent}")
        output_lines.append(f"- **Child:** {child} (age {age})")
        output_lines.append(f"- **Email:** {email}")
        output_lines.append(f"- **Phone:** {phone}")
        output_lines.append(f"\n**Draft reply:**\n")
        output_lines.append(reply)
        output_lines.append("\n---\n")

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))

    print(f"\n✅ Done. {len(leads_to_process)} drafts saved to {OUTPUT_FILE}")

anyio.run(main)