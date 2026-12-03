# Simple AI Assistant

A command-line AI assistant powered by a local Ollama model through an OpenAI-compatible API. The assistant supports chained function/tool calls for the current time, weather lookup, current-city detection, and employee-data questions.

## Features

- Interactive terminal chat
- Local Qwen model through Ollama (`qwen3:1.7b`) [suitable for low end systems]
- Automatic tool calling with multiple steps
- Current date and time lookup
- Current-city detection using `ipwho.is`
- Weather lookup using `wttr.in`
- Employee database queries from `db.json`
- Configurable tool-call limit
- Graceful handling of tool and API errors

## Available Tools

| Tool                       | Purpose                                                         |
| -------------------------- | --------------------------------------------------------------- |
| `get_current_time`         | Returns the local date and time in `YYYY-MM-DD HH:MM:SS` format |
| `get_current_city`         | Detects the user's city and location information                |
| `get_city_weather`         | Returns current weather for a specified city                    |
| `get_office_employee_data` | Returns employee records from `db.json`                         |

For location-based weather questions, the assistant first determines the user's city and then requests that city's weather.

## Prerequisites

- Python 3.9 or newer
- [Ollama](https://ollama.com/) running locally
- Node.js for the current-city lookup script
- Internet access for weather and geolocation services

## Installation

1. Clone or download this project and open it in a terminal.

2. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install the required Python packages:

   ```powershell
   pip install openai python-dotenv
   ```

4. Download the assistant model in Ollama:

   ```powershell
   ollama pull qwen3:1.7b
   ```

5. Start the Ollama server if it is not already running:

   ```powershell
   ollama serve
   ```

## Usage

Run the assistant from the project directory:

```powershell
python simple_ai_assistant.py
```

Enter a name when prompted, then ask a question at the `name :` prompt.

Examples:

- `What is the current time?`
- `What is the weather in Mumbai?`
- `What is the weather here?`
- `How many employees work in IT?`
- `Who has the highest salary?`
- `Which employee is in the HR department?`

Enter `exit`, `quit`, or `bye` to stop the program.

## Configuration

The assistant reads environment variables from an optional `.env` file.

| Variable    | Default | Description                                               |
| ----------- | ------: | --------------------------------------------------------- |
| `MAX_STEPS` |     `5` | Maximum number of chained tool-call rounds per user query |

Example `.env` file:

```dotenv
MAX_STEPS=5
```

The Ollama API is currently configured as:

- Base URL: `http://127.0.0.1:11434/v1`
- Model: `qwen3:1.7b`

## Project Structure

```text
Simple AI Assistant/
├── simple_ai_assistant.py  # Interactive assistant and tool-call loop
├── tools.py                # Tool definitions and implementations
├── get_current_city.js     # Node.js geolocation lookup
├── db.json                 # Employee records used by the assistant
└── README.md
```

## How It Works

1. The user submits a prompt.
2. The prompt is sent to the local Ollama model with the available tool schemas.
3. If the model selects a tool, the matching Python function is executed.
4. Tool output is returned to the model in a follow-up turn.
5. This chain can continue for up to `MAX_STEPS` rounds.
6. The model's final response is printed in the terminal.
