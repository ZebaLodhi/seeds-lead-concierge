import anyio
from claude_agent_sdk import query, ClaudeAgentOptions, AssistantMessage, TextBlock

async def main():
    options = ClaudeAgentOptions(
        system_prompt="You are a helpful assistant for DigiLift, a digital marketing agency serving daycare and preschool centers."
    )

    async for message in query(
        prompt="Write a short, friendly reply to a parent who emailed asking if Seeds Academy has openings for a 4-year-old in summer camp.",
        options=options
    ):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text)

anyio.run(main)