# Dev Container Setup Guide

This guide explains how to use the development container for the NSFW Novel Generator.

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [VS Code](https://code.visualstudio.com/)
- [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

## Quick Start

### Option 1: VS Code Dev Containers (Recommended)

1. Open VS Code
2. Install the Dev Containers extension
3. Open the project folder in VS Code
4. When prompted, click "Reopen in Container"
5. Wait for the container to build (first time takes ~2-3 minutes)

### Option 2: Docker Compose (Manual)

```bash
# Build and start the container
cd nsfw-novel-generator
docker-compose -f .devcontainer/docker-compose.yml up --build

# Enter the container
docker exec -it nsfw-novel-generator-app-1 bash
```

### Option 3: Docker CLI

```bash
# Build the image
docker build -t nsfw-novel-generator -f .devcontainer/Dockerfile .

# Run the container
docker run -it -p 5000:5000 -v $(pwd):/workspace nsfw-novel-generator
```

## Configuration

1. **Set up your API key**:
   ```bash
   cp .env.example .env
   # Edit .env to add your OpenRouter API key
   ```

2. **Create and activate virtual environment** (if not using dev container):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Start the application**:
   ```bash
   # If using virtual environment:
   source venv/bin/activate
   python app.py
   
   # If in dev container:
   python app.py
   ```

4. **Access the application**:
   - Web UI: http://localhost:5000
   - Health check: http://localhost:5000/health

## Development Workflow

### Inside the container:
- Python 3.11 is pre-installed
- All dependencies are installed automatically
- Code changes are reflected immediately
- Port 5000 is forwarded to your host

### Useful commands:
```bash
# Install new dependencies
pip install package-name

# Format code
black .
isort .

# Check linting
flake8 .
```

## Troubleshooting

### Container won't start
- Ensure Docker is running
- Check if port 5000 is already in use
- Try: `docker-compose down` then `docker-compose up`

### API connection issues
- Verify your OpenRouter API key in .env
- Check internet connectivity in container
- Test with mock mode: `USE_MOCK=True python app.py`