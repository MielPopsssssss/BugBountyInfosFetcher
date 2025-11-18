# Bug Bounty Info Fetcher

An AI-powered tool that automatically extracts comprehensive bug bounty program information from platform URLs and generates structured Jinja2 template files.

## Features

- **AI-Powered Extraction**: Uses advanced language models (Claude/GPT-4/Gemini) to intelligently extract program details
- **Multi-Platform Support**: Currently supports HackerOne (more platforms coming soon)
- **Comprehensive Data**: Extracts scope, out-of-scope items, allowed attacks, rewards, and more
- **Flexible Output**: Generate Jinja2 templates, JSON, or YAML formats
- **Customizable Templates**: Use your own Jinja2 templates for custom output formats
- **Rich CLI**: Beautiful command-line interface with progress indicators

## What Information is Extracted?

The tool extracts the following information from bug bounty programs:

- ✅ Program name, company, and platform details
- ✅ In-scope assets (domains, subdomains, IPs, applications, APIs)
- ✅ Out-of-scope assets and exclusions
- ✅ Allowed vulnerability types and attack methods
- ✅ Disallowed vulnerability types
- ✅ Reward structure by severity level
- ✅ Program rules and guidelines
- ✅ Disclosure policy and safe harbor information
- ✅ Contact information
- ✅ Response time metrics

## Installation

### Prerequisites

- Python 3.10 or higher
- API key for either Anthropic Claude, OpenAI GPT, or Google Gemini

### Setup

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/BugBountyInfosFetcher.git
cd BugBountyInfosFetcher
```

2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure API keys**:
```bash
cp .env.example .env
# Edit .env and add your API key
```

Edit `.env` file:
```env
AI_PROVIDER=anthropic  # or "openai" or "gemini"
ANTHROPIC_API_KEY=your_api_key_here
# OR
OPENAI_API_KEY=your_api_key_here
# OR
GOOGLE_API_KEY=your_google_api_key_here

AI_MODEL=claude-3-5-sonnet-20241022  # or gpt-4-turbo-preview or gemini-1.5-pro
```

## Usage

### Basic Usage

Extract a HackerOne program by name:
```bash
python main.py extract security
```

Extract using a full URL:
```bash
python main.py extract https://hackerone.com/security
```

### Advanced Usage

**Specify output file**:
```bash
python main.py extract security --output my_program.jinja
```

**Use custom template**:
```bash
python main.py extract security --template my_template.jinja
```

**Export as JSON**:
```bash
python main.py extract security --format json
```

**Export as YAML**:
```bash
python main.py extract security --format yaml
```

**Enable verbose logging**:
```bash
python main.py -v extract security
```

### Commands

#### `extract`
Extract bug bounty program information.

```bash
python main.py extract [OPTIONS] PROGRAM
```

Options:
- `--platform`: Platform to extract from (default: hackerone)
- `--output, -o`: Output file path
- `--template, -t`: Custom Jinja2 template
- `--format`: Output format (jinja, json, yaml)

#### `render`
Render a previously extracted program with a template.

```bash
python main.py render [OPTIONS] PROGRAM_FILE
```

Options:
- `--template, -t`: Custom template to use
- `--output, -o`: Output file path

#### `config`
Display current configuration.

```bash
python main.py config
```

## Examples

### Example 1: Extract HackerOne Security Program

```bash
python main.py extract security
```

Output saved to: `output/security.jinja`

### Example 2: Extract and Export as JSON

```bash
python main.py extract security --format json --output security.json
```

### Example 3: Use Custom Template

```bash
python main.py extract security --template custom_template.jinja
```

## HackerOne Specific Usage

For HackerOne programs, the tool automatically fetches both:
- Main program page: `https://hackerone.com/program_name`
- Policy scopes page: `https://hackerone.com/program_name/policy_scopes`

You can provide either:
- Program name: `security`
- Partial URL: `hackerone.com/security`
- Full URL: `https://hackerone.com/security`

## Output Format

The default Jinja2 template generates a comprehensive markdown-style document:

```jinja
# Program Name - Bug Bounty Program

## Overview
**Platform:** HackerOne
**Company:** Example Corp
**Program URL:** https://hackerone.com/example

## Scope

### In-Scope Assets
| Type | Asset | Description | Bounty Eligible |
|------|-------|-------------|-----------------|
| Domain | *.example.com | All subdomains | ✓ |

### Out-of-Scope Assets
...

## Vulnerability Guidelines
...

## Rewards Structure
...
```

## Custom Templates

You can create custom Jinja2 templates. The template receives a `program` object with all extracted data:

```jinja
# {{ program.program_name }}

{% for asset in program.in_scope_assets %}
- {{ asset.type }}: {{ asset.value }}
{% endfor %}
```

Available program attributes:
- `program_name`, `company_name`, `platform`, `program_url`
- `in_scope_assets`, `out_of_scope_assets`
- `allowed_vulnerabilities`, `disallowed_vulnerabilities`
- `rewards`, `rules`, `guidelines`
- `safe_harbor`, `disclosure_policy`
- `contact_info`

## Configuration

Configuration is managed through environment variables (`.env` file):

| Variable | Description | Default |
|----------|-------------|---------|
| `AI_PROVIDER` | AI provider (anthropic/openai/gemini) | anthropic |
| `ANTHROPIC_API_KEY` | Anthropic API key | - |
| `OPENAI_API_KEY` | OpenAI API key | - |
| `GOOGLE_API_KEY` | Google Gemini API key | - |
| `AI_MODEL` | Model to use | claude-3-5-sonnet-20241022 |
| `REQUEST_TIMEOUT` | HTTP request timeout (seconds) | 30 |
| `MAX_RETRIES` | Maximum retry attempts | 3 |
| `OUTPUT_DIR` | Output directory | output |
| `LOG_LEVEL` | Logging level | INFO |

## Project Structure

```
BugBountyInfosFetcher/
├── main.py                 # CLI entry point
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── platforms/            # Platform-specific handlers
│   ├── base.py          # Base platform class
│   └── hackerone.py     # HackerOne implementation
├── extractors/          # Data extraction modules
│   └── web_fetcher.py   # Web scraping utilities
├── ai/                  # AI/LLM integration
│   ├── llm_client.py    # LLM API client
│   └── prompts.py       # Extraction prompts
├── models/              # Data models
│   └── program.py       # BugBountyProgram model
├── templates/           # Template rendering
│   ├── template_renderer.py
│   └── bug_bounty_template.jinja
└── output/              # Generated output files
```

## Supported Platforms

- ✅ **HackerOne**: Fully supported
- 🔜 **Bugcrowd**: Coming soon
- 🔜 **Intigriti**: Coming soon
- 🔜 **YesWeHack**: Coming soon

## Troubleshooting

### API Key Errors
```
Error: ANTHROPIC_API_KEY is required when using Anthropic provider
```
**Solution**: Make sure you've created a `.env` file with your API key.

### Rate Limiting
If you encounter rate limiting errors, the tool will automatically retry with exponential backoff.

### HTML Parsing Issues
For JavaScript-heavy pages, consider installing Playwright:
```bash
pip install playwright
playwright install
```

## Contributing

Contributions are welcome! Areas for contribution:
- Additional platform support (Bugcrowd, Intigriti, etc.)
- Enhanced extraction prompts
- Custom template examples
- Improved error handling
- Unit tests

## License

MIT License - see LICENSE file for details.

## Disclaimer

This tool is designed for legitimate security research and bug bounty hunting. Always:
- Respect program terms and conditions
- Only test in-scope assets
- Follow responsible disclosure practices
- Obtain proper authorization before testing

## Acknowledgments

- Built with Anthropic Claude, OpenAI GPT, and Google Gemini
- Powered by Jinja2 templating
- CLI built with Click and Rich

## Support

For issues, questions, or feature requests, please open an issue on GitHub.

---

Made with ❤️ for the bug bounty community
