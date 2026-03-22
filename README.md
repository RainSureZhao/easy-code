# 🤖 EasyCode Agent

*A powerful, autonomous ReAct coding agent powered by LangChain and a modern Terminal UI.*

![Python Version](https://img.shields.io/badge/Python-3.9+-blue.svg)
![LangChain](https://img.shields.io/badge/Framework-LangChain-green.svg)
![Textual](https://img.shields.io/badge/UI-Textual-orange.svg)
![Model Context Protocol](https://img.shields.io/badge/Protocol-MCP-purple.svg)

---

## 📖 Overview

**EasyCode Agent** is a full-fledged CLI-based coding assistant designed to help developers write, edit, and analyze code seamlessly from the terminal. Built on top of LangChain's ReAct architecture, it features a modern, interactive Terminal UI (powered by Textual) that includes a chat interface, code editor, terminal emulator, and a task planner (To-do list).

It integrates advanced features like **Model Context Protocol (MCP)** for dynamic tool loading and a robust **Summarization Middleware** to handle context limits during long coding sessions.

---

## ✨ Key Features

- **🧠 Autonomous ReAct Agent**: Understands complex multi-step instructions and executes them using specialized tools.
- **🖥️ Modern Terminal UI**: A rich, tabbed interface featuring:
  - 💬 **Chat Interface**: Communicate directly with the LLM.
  - 📝 **Code Editor**: View and edit files with syntax highlighting and line numbers.
  - ⌨️ **Terminal Emulator**: Execute system commands directly within the app.
  - 📋 **Todo Planner**: Forces the model to plan and track complex tasks to prevent skipping steps.
- **🛠️ Comprehensive Toolset**: Includes filesystem tools (`ls`, `grep`, `tree`) and a Claude-standard line-based text editor (`view`, `create`, `insert`, `str_replace`).
- **🔌 MCP Integration**: Dynamically load external tools via `stdio`, `sse`, or `streamable_http` using the Model Context Protocol.

---

## 🚀 Installation

You can install EasyCode Agent directly from PyPI:

```bash
pip install easy-code-agent
```

Or install from source using either `pip` or `uv` (recommended for faster dependency resolution).

### Prerequisites
- Python 3.9 or higher
- An API key for your chosen LLM (e.g., OpenAI, Doubao)

### Option 1: Install from PyPI (Recommended)

```bash
# Install directly from PyPI
pip install easy-code-agent
```

### Option 2: Install from source using `uv`

`uv` is an extremely fast Python package installer and resolver.

```bash
# 1. Install uv (if you haven't already)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone the repository
git clone https://github.com/yourusername/easy-code.git
cd easy-code

# 3. Create a virtual environment and sync dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .

# (Optional) Install development dependencies
uv pip install -r requirements-dev.txt
```

### Option 3: Install from source using `pip`

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/easy-code.git
cd easy-code

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install the package in editable mode
pip install -e .
```

### 🔧 Verification

To verify that the installation was successful, test the global command:

```bash
easycode --version
# Output should be: EasyCode Agent v0.1.0
```
If this works, you are good to go!

---

## ⚙️ Configuration

EasyCode Agent supports a global configuration file, similar to `claude-code`.

### Step 1: Create Global Configuration File
Create a `config.yaml` file in your user's home directory under `~/.easycode/config.yaml` (or locally as `./config.yaml` in your project folder) based on this template:

```yaml
llm:
  model: "doubao-seed-2-0-lite-260215"  # Or your preferred OpenAI-compatible model
  api_key: "YOUR_API_KEY_HERE"
  api_base_url: "https://ark.cn-beijing.volces.com/api/v3/responses"
  temperature: 0.1

mcp_servers:
  context7:
    transport: "streamable_http"
    url: "https://mcp.context7.com/mcp"
```

---

## 💻 Usage Instructions

### Starting the Terminal UI

Because `easycode` is installed globally, you can navigate to any directory on your computer and simply type:

```bash
easycode
```

This will launch the rich Terminal UI right in your current working directory, allowing the Agent to analyze and edit the files exactly where you are.

### UI Navigation

| Shortcut | Action | Description |
|----------|--------|-------------|
| `Ctrl+C` | Chat Tab | Switch to the AI chat interface to give coding instructions. |
| `Ctrl+E` | Editor Tab | Open the built-in code editor to view or edit files manually. |
| `Ctrl+T` | Terminal Tab | Access the built-in terminal emulator to run system commands. |
| `Ctrl+L` | Todo Tab | View the task planner where the Agent tracks its progress. |
| `Ctrl+Q` | Quit | Exit the application safely. |

### Common Use Cases

**1. Code Refactoring:**
In the Chat tab, simply ask:
> "Please refactor `src/easy_code/ui/app.py` to extract the UI components into separate files."

The agent will automatically use the `todo_write` tool to plan the steps, read the file using the text editor tools, and apply the changes using `str_replace`.

**2. Finding Bugs:**
> "I'm getting a ModuleNotFoundError when running the app. Can you use grep to find where we import `ChatScreen` and fix the path?"

---

## 🏗️ Project Structure

```text
easy-code/
├── config.yaml               # Application configuration (API keys, MCP servers)
├── run_ui.py                 # Main entry point for the Terminal UI
└── src/
    └── easy_code/
        ├── agents/           # LangChain ReAct agent and summarization logic
        ├── config/           # Singleton ConfigManager implementation
        ├── models/           # OpenAI-compatible ChatModel wrapper
        ├── tools/            
        │   ├── editor/       # Claude-standard text editor tools
        │   ├── filesystem/   # ls, grep, tree implementations
        │   ├── mcp/          # Model Context Protocol loader
        │   └── planner/      # todo_write tool for complex tasks
        └── ui/               # Textual UI components (app, chat, editor, terminal, todo)
```

---

## 🛠️ API Documentation Highlights

### `ConfigManager`
A singleton pattern implementation that loads `config.yaml` once and provides dot-notation access.
```python
from easy_code.config import ConfigManager

config = ConfigManager()
api_key = config.get("llm.api_key")
```

### `TextEditorTool`
Provides `view`, `create`, `insert`, and `str_replace` operations with 1-based (view) and 0-based (insert) line handling conventions tailored for LLMs.

---

## 🆘 Troubleshooting

**Issue: `ModuleNotFoundError: No module named 'easy_code'`**
- **Cause**: The Python path is not correctly resolving the `src` directory.
- **Fix**: Ensure you run the app from the project root using `python run_ui.py` or `python src/easy_code/ui/app.py` (which injects the path automatically).

**Issue: `bash: pytest: command not found`**
- **Cause**: Development dependencies are missing.
- **Fix**: Run `uv pip install pytest` or `pip install pytest`.

**Issue: UI Freezes during command execution**
- **Cause**: Running heavy blocking commands (like `npm install`) in the Terminal tab.
- **Fix**: The terminal emulator is currently synchronous. For heavy commands, use your native terminal outside the app.

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository.
2. Create a new branch: `git checkout -b feature/your-feature-name`.
3. Make your changes and write tests.
4. Ensure all tests pass: `pytest`.
5. Submit a pull request with a detailed description of your changes.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📬 Contact & Support

For issues, feature requests, or questions, please [open an issue](https://github.com/yourusername/easy-code/issues) on GitHub.
