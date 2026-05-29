import anyio
from datetime import datetime
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock
from sheets_reader import get_worksheet, get_unprocessed_leads, mark_lead_drafted

OUTPUT_FILE = "drafts.md"
MAX_LEADS = None  # Set to a number like 5 to test on a few leads first

async def draft_reply(lead):
    """Ask Claude to draft a personalized email reply to one lead."""
    parent_name = lead.get('parent_name', 'there')
    child_name = lead.get('child_name', 'your child')
    child_age = lead.get('child_age', 'unknown age')
    campaign = lead.get('campaign', '')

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
    ws = get_worksheet()
    leads = get_unprocessed_leads(ws)
    leads_to_process = leads if MAX_LEADS is None else leads[:MAX_LEADS]

    print(f"Found {len(leads)} unprocessed leads. Processing {len(leads_to_process)}...\n")

    output_lines = [
        f"# Seeds Academy — Lead Reply Drafts",
        f"\n_Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}_",
        f"\n_Source: Google Sheets ({len(leads_to_process)} leads)_\n",
        "---\n",
    ]

    for i, lead in enumerate(leads_to_process, start=1):
        parent = lead.get('parent_name', '(no name)')
        child = lead.get('child_name', '?')
        age = lead.get('child_age', '?')
        email = lead.get('email', '(no email)')
        phone = lead.get('phone', '(no phone)')
        row_index = lead.get('_row_index')

        print(f"[{i}/{len(leads_to_process)}] Drafting for {parent}...")

        try:
            reply = await draft_reply(lead)
            mark_lead_drafted(ws, row_index)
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