# Standard Library
import os
from types import SimpleNamespace

# Third-Party Libraries
from openai import OpenAI
from dotenv import load_dotenv

# Local Modules
from tools import TOOLS, run_tool
from Utilities.utilities import log


load_dotenv()

# Initialize OpenAI client
client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

messages = []
MAX_STEPS = 5

# System message
messages.append(
    {
        "role": "system",
        "content": (
            "You are a helpful, humble assistant. "
            "Answer general questions (programming, science, advice) from your own knowledge. "
            "Use a tool ONLY when the user asks for the current time, the weather, or their city. "
        )
    }
)

# Stream chat function
def stream_chat(history):
    """
    Stream chat responses from the model, handling tool calls and content streaming.
    and return the full response and tool calls.
    """
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )

    calls = {}
    full_response = ""
    label_printed = False

    try:
        for chunk in stream:
            if not chunk.choices:
                continue
    
            delta = chunk.choices[0].delta
    
            # Handle content streaming
            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content
    
            # Handle tool calls
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments=""))
                )
    
                if tc.id:
                    obj.id = tc.id
    
                if tc.function and tc.function.name:
                    obj.function.name = tc.function.name
    
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments

    except KeyboardInterrupt:
        print("\nStreaming interrupted by user.")
        calls.clear()  # Clear calls if interrupted

    if label_printed:
        print()  # Print a newline after the assistant's response

    
    call_list = []
    for key in sorted(calls.keys()):
        call_list.append(calls[key])

    return full_response, call_list


# Build tool calls payload function
def build_tool_calls_payload(tool_calls):
    """
    Build a payload for tool calls to be included in the messages.
    """
    payload = []
    for tool_call in tool_calls:
        payload.append({
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        })
    return payload


# Main loop for user interaction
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
        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {step + 1}: model requested {len(tool_calls)} tool call(s).")
        
        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:
            
            result = run_tool(tool_call)

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    # If we reach here, it means the model requested tool calls but we reached the maximum steps without a final response.
    else:
        fallback = "Maximum steps reached without a final response. Please try rephrasing your query or ask something else."
        messages.append({
            "role": "assistant",
            "content": fallback
        })

        print("Assistant: " + fallback)
        continue

