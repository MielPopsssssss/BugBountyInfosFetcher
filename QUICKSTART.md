# Quick Start Guide

Get up and running with Bug Bounty Info Fetcher in 5 minutes!

## Step 1: Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows

# Install packages
pip install -r requirements.txt
```

## Step 2: Configure API Key

```bash
# Copy example environment file
cp .env.example .env

# Edit .env and add your API key
nano .env  # or use your favorite editor
```

Add one of these API keys to `.env`:

```env
# For Anthropic Claude (Recommended)
AI_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxx

# OR for OpenAI
AI_PROVIDER=openai
OPENAI_API_KEY=sk-xxxxxxxxxxxxx

# OR for Google Gemini
AI_PROVIDER=gemini
GOOGLE_API_KEY=xxxxxxxxxxxxx
AI_MODEL=gemini-1.5-pro
```

## Step 3: Run Your First Extraction

```bash
# Extract HackerOne Security program
python main.py extract security

# Output will be saved to: output/security.jinja
```

## Step 4: View Your Results

```bash
cat output/security.jinja
```

## Common Commands

### Extract Different Programs

```bash
# By program name
python main.py extract github

# By full URL
python main.py extract https://hackerone.com/github

# Save to specific file
python main.py extract security --output my_report.jinja
```

### Different Output Formats

```bash
# JSON format
python main.py extract security --format json

# YAML format
python main.py extract security --format yaml
```

### View Configuration

```bash
python main.py config
```

### Help

```bash
python main.py --help
python main.py extract --help
```

## Example Workflow

```bash
# 1. Extract program
python main.py extract security --format json --output security.json

# 2. Later, render with custom template
python main.py render security.json --template custom.jinja --output report.md

# 3. View the report
cat report.md
```

## Tips

1. **Start with well-known programs**: Try `security`, `github`, `twitter` on HackerOne
2. **Use verbose mode** for debugging: `python main.py -v extract program_name`
3. **Check logs** if extraction fails - they're very detailed
4. **Customize templates** in `templates/bug_bounty_template.jinja`

## Troubleshooting

**Problem**: `ModuleNotFoundError`
- **Solution**: Make sure virtual environment is activated and run `pip install -r requirements.txt`

**Problem**: API key error
- **Solution**: Check that `.env` file exists and contains valid API key

**Problem**: Extraction takes long time
- **Solution**: Normal! AI analysis can take 30-60 seconds for large programs

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore [templates/bug_bounty_template.jinja](templates/bug_bounty_template.jinja) to see template structure
- Try different HackerOne programs
- Create your own custom templates

Happy hunting! 🎯
