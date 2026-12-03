from datetime import datetime
from urllib.request import urlopen
import json
from pathlib import Path
import subprocess
from urllib.parse import quote
from urllib.error import HTTPError, URLError


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_city_weather(city):
    if not isinstance(city, str) or not city.strip():
        return "Weather lookup failed: City name is required."

    city = city.strip()
    if city.lower() in {"unknown", "unknown city", "none", "null", "n/a"}:
        return "Weather lookup failed: A valid city could not be determined."

    try:
        url = f"https://wttr.in/{quote(city, safe='')}?format=3"
        with urlopen(url, timeout=10) as response:
            return response.read().decode("utf-8")
    except HTTPError as error:
        return f"Weather lookup failed: HTTP {error.code}."
    except URLError as error:
        return f"Weather lookup failed: {error.reason}."
    except TimeoutError:
        return "Weather lookup timed out."
    except Exception as e:
        return f"An unexpected error occurred: {str(e)}"


def get_office_employee_data():
    """Return all employee data from db.json for the assistant to analyze."""
    db_path = Path(__file__).resolve().parent / "db.json"

    with db_path.open("r", encoding="utf-8") as file:
        employees = json.load(file)

    return json.dumps(employees)


def get_current_city():
    """Get the user's current city and location details using the JavaScript ipwho.is lookup."""
    script_path = Path(__file__).resolve().parent / "get_current_city.js"

    try:
        result = subprocess.run(
            ["node", str(script_path)],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )

        if result.returncode != 0:
            return f"City lookup failed: {result.stderr.strip()}"

        try:
            location = json.loads(result.stdout)
        except json.JSONDecodeError:
            return "City lookup failed: Location service returned invalid data."

        city = location.get("city")
        if not city:
            return "City lookup failed: Location service did not return a city."
        return city
    except subprocess.TimeoutExpired:
        return "City lookup timed out."
    except FileNotFoundError:
        return "City lookup failed: Node.js is not installed or not available in PATH."


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current date and time in YYYY-MM-DD HH:MM:SS format.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Get current weather for a city. Requires a city name. If the user's city is unknown, call get_current_city first and pass its returned city value here.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city name to retrieve weather for, for example Mumbai or London.",
                    }
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_office_employee_data",
            "description": "Get the complete employee database. Use this data to analyze salaries, departments, IDs, names, and any other employee information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_city",
            "description": "Find the user's current city and location.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

FUNCTION_NAME_TO_TOOL_MAPPING = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_office_employee_data": get_office_employee_data,
    "get_current_city": get_current_city,
}
