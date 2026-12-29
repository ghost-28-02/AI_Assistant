# Standard Library
import os
import json
from datetime import datetime

# Third-Party Libraries
import requests
from dotenv import load_dotenv
from tavily import TavilyClient

# Local Modules
from Utilities.utilities import log

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# Get the current time in the format YYYY-MM-DD HH:MM:SS
def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Get the current weather for a specific city
def get_city_weather(city: str):
    url = f"http://wttr.in/{city}?format=4"
    response = requests.get(url)
    if response.status_code == 200:
        return response.text.strip()
    else:
        return f"Could not retrieve weather information for {city}. Please try again later."

# Get the user's current city based on their IP address
def get_user_city() -> str:
    response = requests.get("https://ipwho.is/", timeout=10)
    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise ValueError("Could not detect location")

    return data["city"]

# Perform a basic arithmetic operation on two numbers
def calculate(a: float, b: float, operation: str) -> float:
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if operation == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    raise ValueError("Invalid operation")

# Convert a value from one unit to another
def convert_unit(value: float, from_unit: str, to_unit: str) -> float:
    factors = {
        ("km", "miles"): 0.621371,
        ("miles", "km"): 1.609344,
        ("kg", "pounds"): 2.20462,
        ("pounds", "kg"): 0.453592,
        ("m", "cm"): 100,
        ("cm", "m"): 0.01,
    }

    factor = factors.get((from_unit, to_unit))

    if factor is None:
        raise ValueError("Unsupported conversion")

    return value * factor

# Search Wikipedia for a given query and return the top 3 results
def search_wikipedia(query: str) -> list:
    response = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 3,
            "format": "json"
        },
        headers={"User-Agent": "MyAIAssistant/1.0"},
        timeout=10
    )

    response.raise_for_status()

    return response.json().get("query", {}).get("search", [])

# Perform a web search using the Tavily API and return the top 3 results
def web_search(query: str) -> list:
    response = tavily.search(
        query=query,
        max_results=3
    )

    return response["results"]

# Extract the main content from a given URL using the Tavily API
def extract_url(url: str) -> str:
    response = tavily.extract(urls=[url])

    if not response["results"]:
        raise ValueError("Could not extract content from URL")

    return response["results"][0]["raw_content"][:12000]



# Define the list of available tools
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time in the format YYYY-MM-DD HH:MM:SS.",
            "parameters": { "type": "object", "properties": {}, "required": [] }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a specified city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city for which to retrieve the weather."
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Performs a basic arithmetic operation on two numbers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "The first number."
                    },
                    "b": {
                        "type": "number",
                        "description": "The second number."
                    },
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "The arithmetic operation to perform."
                    }
                },
                "required": ["a", "b", "operation"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_unit",
            "description": "Converts a value from one unit to another.",
            "parameters": {
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "The numeric value to convert."
                    },
                    "from_unit": {
                        "type": "string",
                        "description": "The unit of the input value."
                    },
                    "to_unit": {
                        "type": "string",
                        "description": "The unit to convert the value to."
                    }
                },
                "required": ["value", "from_unit", "to_unit"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_wikipedia",
            "description": "Searches Wikipedia for a given query and returns the top 3 results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query to look up on Wikipedia."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Performs a web search using the Tavily API and returns the top 3 results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query to look up on the web."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_url",
            "description": "Extracts the main content from a given URL using the Tavily API.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL from which to extract content."
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": "Gets the user's current city based on their IP address.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

# Map function names to their corresponding implementations
FUNCTION_NAME_TO_FUNCTION = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "calculate": calculate,
    "convert_unit": convert_unit,
    "search_wikipedia": search_wikipedia,
    "web_search": web_search,
    "extract_url": extract_url,
    "get_user_city": get_user_city
}

# Execute a tool call based on the provided tool_call object
def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = json.loads(tool_call.function.arguments or "{}")
    try:
        log(f"🔧 Executing tool {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION.get(func_name)
        result = fn(**func_args)

    except Exception as e:
        result = f"Error executing tool '{func_name}': {str(e)}"

    log(f"   ↳ {result}")

    return str(result)