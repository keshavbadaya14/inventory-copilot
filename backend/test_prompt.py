from app.ai.prompts import copilot_prompt

messages = copilot_prompt.invoke(
    {
        "input": "How many products do I have?"
    }
)

print(messages)