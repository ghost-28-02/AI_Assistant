from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = []

messages.append(
    {
        "role": "system",
        "content": "Act like a very humbel agent and respont always under 20 words."
    }
)

while True:

    user_input = input("\nSachu: ")

    if user_input.lower() in ["exit", "quit", "bye", "goodbye"]:
        print("Exiting the chat. Goodbye!")
        break

    messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=messages
    )

    print("Assistant: " + response.choices[0].message.content)

    messages.append(
        {
            "role": response.choices[0].message.role,
            "content": response.choices[0].message.content
        }
    )
