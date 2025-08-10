from flask import Flask, request, jsonify, render_template, send_from_directory
import os
import json
from model_integration import ModelIntegration
from dotenv import load_dotenv

load_dotenv(dotenv_path='./.env')

app = Flask(__name__)

# Initialize the model integration with OpenRouter API
# Set use_mock=False to use the actual OpenRouter API
model = ModelIntegration(
    model_name="cognitivecomputations/dolphin-mistral-24b-venice-edition:free",
    use_mock=False,
    api_provider="openrouter"
)

# Serve the static HTML file
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# API endpoint for generating stories
@app.route('/api/generate', methods=['POST'])
def generate_story():
    data = request.json
    prompt = data.get('prompt', '')
    platform = data.get('platform', 'general')
    length = data.get('length', 'medium')
    writing_style = data.get('writingStyle', '')
    temperature = data.get('temperature', 0.7)
    continue_from = data.get('continueFrom', '')
    
    # Check for dynamic settings in the request
    settings = data.get('settings', {})
    if settings:
        model.update_config(
            model_name=settings.get('model'),
            api_provider=settings.get('aiProvider'),
            api_key=settings.get('apiKey'),
            custom_api_url=settings.get('customApiUrl')
        )
    
    # Generate the content using the model integration
    if continue_from:
        # Continue from existing content
        story = model.continue_content(prompt, platform, length, temperature, writing_style, continue_from)
    else:
        # Generate new content
        story = model.generate_content(prompt, platform, length, temperature, writing_style)
    
    return jsonify({
        'story': story,
        'status': 'success'
    })

# API endpoint for updating settings
@app.route('/api/settings', methods=['POST'])
def update_settings():
    try:
        data = request.json
        model.update_config(
            model_name=data.get('model'),
            api_provider=data.get('aiProvider'),
            api_key=data.get('apiKey'),
            custom_api_url=data.get('customApiUrl')
        )
        
        return jsonify({
            'status': 'success',
            'message': 'Settings updated successfully'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

# API endpoint for getting current settings
@app.route('/api/settings', methods=['GET'])
def get_settings():
    return jsonify({
        'model': model.model_name,
        'aiProvider': model.api_provider,
        'apiBase': model.api_base,
        'mockMode': model.mock_mode
    })

# API endpoint for getting available models
@app.route('/api/models', methods=['GET'])
def get_models():
    openrouter_models = [
        {
            'id': 'cognitivecomputations/dolphin-mistral-24b-venice-edition:free',
            'name': 'Dolphin Mistral 24B (Free)',
            'provider': 'openrouter'
        },
        {
            'id': 'meta-llama/llama-3.1-8b-instruct:free',
            'name': 'Llama 3.1 8B (Free)',
            'provider': 'openrouter'
        },
        {
            'id': 'microsoft/wizardlm-2-8x22b',
            'name': 'WizardLM 2 8x22B',
            'provider': 'openrouter'
        },
        {
            'id': 'anthropic/claude-3.5-sonnet',
            'name': 'Claude 3.5 Sonnet',
            'provider': 'openrouter'
        },
        {
            'id': 'openai/gpt-4o',
            'name': 'GPT-4o',
            'provider': 'openrouter'
        }
    ]
    
    return jsonify({
        'models': openrouter_models
    })

# Health check endpoint
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'model_loaded': not model.mock_mode,
        'current_model': model.model_name,
        'api_provider': model.api_provider
    })

if __name__ == '__main__':
    # Get port from environment variable for Codespaces compatibility
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)