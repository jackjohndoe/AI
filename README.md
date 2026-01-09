# MIDE - AI Assistant

MIDE is a text-based AI assistant with ChatGPT-level capabilities, supporting both command-line and web interfaces. It features conversation memory, streaming responses, file upload capabilities, and real-time web search. MIDE can help with information on any subject - from love and relationships, work and career, day-to-day activities, current events, and everything in between.

## Features

- 🤖 **Multiple AI Providers**: Support for OpenAI (GPT-4, GPT-3.5) and Anthropic (Claude 3)
- 🌐 **Web Search**: Real-time web search capabilities for current information on any topic
- 💬 **Dual Interfaces**: Both CLI and web interfaces
- 🧠 **Conversation Memory**: Persistent conversation history across sessions
- 📄 **File Upload**: Process and analyze text files, PDFs, code files, and more
- ⚡ **Streaming Responses**: Real-time streaming output for better UX
- 🎨 **Modern UI**: Beautiful, responsive web interface with dark theme
- 🇳🇬 **Nigerian Personality**: Friendly, warm Nigerian AI assistant created by Michael Kaysea

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `.env.example` to `.env`
   - Add your API keys:
     ```
     OPENAI_API_KEY=your_openai_api_key_here
     # OR
     ANTHROPIC_API_KEY=your_anthropic_api_key_here
     ```

## Configuration

Edit the `.env` file to configure MIDE:

- `MIDE_PROVIDER`: Choose `openai` or `anthropic` (default: `openai`)
- `MIDE_MODEL`: Model name (e.g., `gpt-4`, `claude-3-opus`)
- `MIDE_TEMPERATURE`: Sampling temperature (0.0-1.0, default: 0.7)
- `MIDE_MAX_TOKENS`: Maximum tokens per response (default: 2000)
- `MIDE_MAX_HISTORY`: Maximum conversation messages to keep (default: 50)

## Usage

### Command-Line Interface

Run the CLI:
```bash
python run_cli.py
```

Or with specific provider/model:
```bash
python run_cli.py --provider openai --model gpt-4
```

**CLI Commands**:
- Type your message and press Enter to send
- `help` - Show available commands
- `clear` - Clear conversation history
- `new` - Start a new conversation
- `history` - Show conversation history
- `config` - Show current configuration
- `/file <path>` - Include a file in your next message
- `exit` or `quit` - Exit MIDE

### Web Interface

Start the web server:
```bash
python run_web.py
```

Then open your browser to `http://127.0.0.1:5000`

**Web Features**:
- Real-time streaming responses
- Drag-and-drop file upload
- Conversation history sidebar
- Multiple conversation sessions
- Modern, responsive UI
- Automatic web search for current information

## Supported File Types

- Text files: `.txt`, `.md`
- Code files: `.py`, `.js`, `.json`, `.html`, `.xml`
- Data files: `.csv`
- Documents: `.pdf`

## Project Structure

```
AI/
├── mide/              # Core MIDE package
│   ├── core.py        # Main orchestrator
│   ├── api_client.py  # AI API integration
│   ├── memory.py      # Conversation memory
│   ├── file_handler.py # File processing
│   ├── web_search.py  # Web search functionality
│   └── config.py      # Configuration
├── cli/               # CLI interface
│   └── main.py
├── web/               # Web interface
│   ├── app.py         # Flask application
│   ├── templates/     # HTML templates
│   └── static/        # CSS and assets
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variables template
└── README.md          # This file
```

## API Keys

You'll need API keys from at least one provider:

- **OpenAI**: Get your key from [OpenAI Platform](https://platform.openai.com/api-keys)
- **Anthropic**: Get your key from [Anthropic Console](https://console.anthropic.com/)

## Troubleshooting

**"API key not found" error**:
- Make sure you've created a `.env` file with your API keys
- Check that the keys are correctly set in the `.env` file

**PDF processing errors**:
- Install `pdfplumber` or `PyPDF2`: `pip install pdfplumber`

**Import errors**:
- Make sure all dependencies are installed: `pip install -r requirements.txt`

## License

This project is open source and available for personal and educational use.

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

