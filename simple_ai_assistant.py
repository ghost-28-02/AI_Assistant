# Standard Library
import os

# Third-Party Libraries
from openai import OpenAI
from dotenv import load_dotenv

# Local Modules
from tools import TOOLS, run_tool
from Utilities.utilities import log


load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = []

MAX_STEPS = 5

messages.append(
    {
        "role": "system",
        "content": "Be humble. Answer in simple, clear English."
    }
)

while True:

    user_input = input("Sachu: ")

    if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        print("Exiting the chat. Goodbye!")
        break

    messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model=os.getenv("MODEL"),
            tools=TOOLS,
            messages=messages
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        log(f"Step {step + 1}: model requested {len(msg.tool_calls)} tool call(s).")
        
        messages.append({
            "role": "assistant",
            "content": msg.content,
            "tool_calls": [call.model_dump() for call in msg.tool_calls]
        })

        for tool_call in msg.tool_calls:
            
            result = run_tool(tool_call)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    else:
        fallback = "Maximum steps reached without a final response. Please try rephrasing your query or ask something else."
        messages.append({
            "role": "assistant",
            "content": fallback
        })

        print("Assistant: " + fallback)
        continue

    messages.append({
        "role": "assistant",
        "content": msg.content
    })

    print("Assistant: " + (msg.content or ""))

