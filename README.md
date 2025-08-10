# NSFW Novel Generator

A web-based application for generating adult-content stories with integrated affiliate marketing capabilities.

## Overview

The NSFW Novel Generator is a Flask-based web application that allows users to generate adult-content stories using large language models (via OpenRouter API). It includes a comprehensive affiliate marketing system for monetizing content through targeted product recommendations.

## Features

- **AI-Powered Content Generation**: Generate adult-oriented stories using advanced language models
- **Platform-Specific Formatting**: Output tailored for different platforms (Reddit, Twitter, blogs, etc.)
- **Affiliate Marketing System**: Monetize content with targeted affiliate offers
  - Content-matching algorithm for relevant product recommendations
  - Customizable affiliate widgets
  - Tracking system for impressions, clicks, and conversions
  - Reporting and analytics
  - User segmentation for targeted offers
  - A/B testing framework for optimization
  - Compliance management for proper disclosures

## Technology Stack

- **Frontend**: HTML, CSS, JavaScript
- **Backend**: Python, Flask
- **Database**: Supabase (PostgreSQL)
- **AI Integration**: OpenRouter API
- **Containerization**: Docker, Kubernetes

## Getting Started

### Prerequisites

- Python 3.9+
- Docker (optional, for containerized deployment)
- OpenRouter API key
- Supabase account (or PostgreSQL database)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/nsfw-novel-generator.git
   cd nsfw-novel-generator
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```

4. Run the application:
   ```bash
   ./run.sh
   ```

5. Access the application at http://localhost:5000

### Docker Deployment

1. Build the Docker image:
   ```bash
   docker build -t nsfw-novel-generator .
   ```

2. Run the container:
   ```bash
   docker run -p 5000:5000 --env-file .env nsfw-novel-generator
   ```

## Documentation

Comprehensive documentation is available in the [docs](./docs) directory:

- [Documentation Index](./docs/index.md) - Start here for a complete overview
- [Project Overview](./docs/01-getting-started/01-project-overview.md) - Introduction to the project
- [System Architecture](./docs/02-architecture/01-system-architecture.md) - Technical architecture
- [API Reference](./docs/03-api-reference/02-endpoints-reference.md) - API endpoints
- [Database Schema](./docs/04-database/01-database-schema.md) - Database structure
- [Affiliate Marketing System](./docs/05-implementation/02-affiliate-marketing-system.md) - Affiliate system details
- [Containerization](./docs/06-deployment/01-containerization.md) - Deployment instructions
- [User Manual](./docs/07-user-guides/01-user-manual.md) - End-user documentation
- [Project Roadmap](./docs/09-roadmap/01-project-roadmap.md) - Future development plans

## Development

### Local Development

1. Set up a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

3. Run the development server:
   ```bash
   FLASK_ENV=development flask run
   ```

### Testing

Run the test suite:
```bash
pytest
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -am 'Add some feature'`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgements

- OpenRouter API for providing access to language models
- Supabase for database services
- All contributors and maintainers

## Disclaimer

This application is intended for adult audiences only. Users are responsible for ensuring that generated content complies with applicable laws and platform policies.