# NSFW Novel Generator

A web application for generating NSFW stories using AI language models via OpenRouter API.

## Features

- Web-based UI for generating NSFW stories
- Support for different genres (Romance, Fantasy, Sci-Fi, Contemporary, Historical)
- Adjustable story length and creativity settings
- Flask backend API for story generation
- Integration with OpenRouter API for cloud-based model access
- Roo-enabled development workflow for enhanced productivity

## Prerequisites

- Python 3.7 or higher
- Node.js (for web UI, if needed)
- Roo CLI extension for enhanced development experience

## Getting Started

### Installation

1. Clone the repository
2. Create a virtual environment: `python3 -m venv venv`
3. Activate the virtual environment: `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Copy the example environment file: `cp .env.example .env`
6. Edit `.env` and add your OpenRouter API key:
   ```ini
   OPENROUTER_API_KEY=your-api-key-here
   ```

### Running the Application

#### Option 1: Quick Start (Recommended)
```bash
./run.sh
```
This script will automatically:
- Create a virtual environment if needed
- Install dependencies
- Create .env from template
- Start the application

#### Option 2: Manual Setup
1. Activate the virtual environment: `source venv/bin/activate`
2. Start the Flask application: `python app.py`
3. Open your browser to `http://localhost:5000`

## Development with Roo

This project includes Roo integration for enhanced development workflow:

### Custom Mode

The project includes a custom Roo mode for NSFW novel generation development:
- Located in `.roo/config.yaml`
- Provides specialized assistance for content generation and model integration
- Maintains appropriate content boundaries and ethical guidelines

### Using Roo Commands

When using Roo with this project, you can:
1. Access specialized commands for content generation
2. Get context-aware assistance for model integration
3. Maintain consistent development practices

## Generating Stories

You can generate stories by sending a POST request to the `/api/generate` endpoint with the following JSON body:

```json
{
  "prompt": "Your story prompt here",
  "genre": "romance",
  "length": "medium",
  "temperature": 0.7
}
```

## Notes on Model Selection

This application uses the `cognitivecomputations/dolphin-mistral-24b-venice-edition:free` model via OpenRouter API. Other models available on OpenRouter can be used by changing the `model_name` parameter in the `model_integration.py` file.

## API Configuration

The following environment variables must be set:

- `OPENROUTER_API_KEY`: Your OpenRouter API key (required for production)
- `USE_MOCK`: Set to "True" to use mock responses (optional, for testing)

## Rate Limits and Quotas

The free tier of OpenRouter has the following limits:
- 100 free requests per day
- 10 requests per minute
- 2048 max tokens per request

For higher limits, consider upgrading your OpenRouter plan.

## License

This project is for educational purposes only. Users are responsible for ensuring compliance with all applicable laws and regulations regarding AI-generated content.