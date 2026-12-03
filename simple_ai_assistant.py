from openai import OpenAI
import json
from tools import TOOLS, FUNCTION_NAME_TO_TOOL_MAPPING
import os
from dotenv import load_dotenv
import datetime

load_dotenv()

client = OpenAI(base_url="http://127.0.0.1:11434/v1", api_key="dummy_key")

name = input("Enter Your Name : ")

try:
    MAX_STEPS = max(1, int(os.environ.get("MAX_STEPS", "5")))
except (TypeError, ValueError):
    MAX_STEPS = 5

messages = [
    {
        "role": "system",
        "content": (
            "You are Qwen, an AI assistant. "
            "When asked for your name, say Qwen. "
            "Do not call yourself by the user's name. "
            "For local weather queries with no explicit city, call get_current_city first and then pass only its returned city name to get_city_weather; never use placeholder cities such as Unknown City. "
            "Act like a very humble assistant"
        ),
    }
]

exit_commands = ["exit", "quit", "bye"]

while True:

    query = input(f"{name} : ")

    startTime = datetime.now()

    if query.strip().lower() in exit_commands:
        print("bye... 😊👋🏻")
        break

    messages.append({"role": "user", "content": query})

    # Chained Tool Calling
    for step in range(MAX_STEPS):
        response = client.chat.completions.create(
            model="qwen3:1.7b", messages=messages, tools=TOOLS
        )

        msg = response.choices[0].message

        if not msg.tool_calls:
            break

        messages.append(msg)

        for tool_call in msg.tool_calls:
            function_name = tool_call.function.name
            func_args = {}

            try:
                func_args = json.loads(tool_call.function.arguments or "{}")
                fn = FUNCTION_NAME_TO_TOOL_MAPPING.get(function_name)

                if fn is None:
                    result = f"Unknown tool: {function_name}"
                else:
                    result = fn(**func_args)
            except json.JSONDecodeError:
                result = f"Invalid arguments for tool: {function_name}"
            except (TypeError, ValueError) as error:
                result = f"Tool argument error for {function_name}: {error}"
            except Exception as error:
                result = f"Tool execution failed for {function_name}: {error}"

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )
    else:
        msg.content = "I couldn't complete the request within the tool-call limit. Please try again."

    messages.append({"role": "assistant", "content": msg.content})

    print(f"Assistant ({step} steps | {datetime.now() - startTime} ms): ", msg.content)
    print("")
    print("---------------------------------------------------")
