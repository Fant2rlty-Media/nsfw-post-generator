# System Architecture

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

The NSFW Novel Generator follows a modern, containerized architecture designed for scalability, maintainability, and cloud-agnostic deployment. This document outlines the high-level architecture, component interactions, and design decisions.

## Architecture Diagram

```
┌───────────────────────┐
│  Client (Browser)     │
│  ├─ index.html        │
│  ├─ static assets     │
│  └─ JS (widget, tracker) │
└────────────┬──────────┘
             │
             ▼
┌───────────────────────┐
│  Nginx (reverse proxy)│
│  ├─ static files      │
│  └─ proxy to Flask    │
└────────────┬──────────┘
             │
             ▼
┌───────────────────────┐
│  Flask API (app.py)   │
│  ├─ /generate         │
│  ├─ /widget           │
│  ├─ /track            │
│  └─ /report           │
└────────────┬──────────┘
             │
             ▼
┌───────────────────────┐
│  Supabase (PostgreSQL)│
│  ├─ users             │
│  ├─ content           │
│  ├─ partners          │
│  ├─ offers            │
│  ├─ impressions       │
│  ├─ clicks            │
│  ├─ conversions       │
│  ├─ analytics         │
│  └─ compliance_logs   │
└───────────────────────┘
```

## Component Descriptions

### Client Layer

The client layer consists of:
- **Static HTML/CSS/JS**: Served by Nginx
- **Widget System**: JavaScript components for displaying affiliate offers
- **Tracking Scripts**: Client-side tracking for impressions and clicks

### Proxy Layer

- **Nginx**: Acts as a reverse proxy, handling SSL termination, static file serving, and request routing to the Flask application

### Application Layer

- **Flask API**: Python-based microservice exposing REST endpoints
  - **Content Generation**: Interfaces with OpenRouter API
  - **Widget Rendering**: Generates HTML for affiliate widgets
  - **Tracking**: Records impressions, clicks, and conversions
  - **Reporting**: Provides analytics and insights

### Data Layer

- **Supabase**: PostgreSQL database with extensions
  - **Core Data**: Users, content, partners, offers
  - **Tracking Data**: Impressions, clicks, conversions
  - **Analytics Data**: Aggregated metrics and reports
  - **Compliance Data**: Disclosure logs and compliance checks

### External Integrations

- **OpenRouter API**: For AI content generation
- **Affiliate Networks**: For offer data and conversion tracking

## Design Decisions

### Stateless Application Design

The application is designed to be stateless, with all session data stored in the database or Redis. This allows for horizontal scaling and resilience.

### Microservices Approach

While currently a monolithic Flask application, the system is designed with clear boundaries between components to facilitate future migration to microservices if needed.

### Database Selection

Supabase (PostgreSQL) was chosen for:
- Robust relational data model
- Real-time capabilities
- Built-in authentication
- Scalability options

### Containerization

Docker and Kubernetes were selected for:
- Consistent development and production environments
- Scalability and orchestration
- Cloud-agnostic deployment
- Simplified CI/CD pipeline

## Security Considerations

- **Authentication**: JWT-based authentication
- **Authorization**: Role-based access control
- **Data Protection**: Encryption at rest and in transit
- **API Security**: Rate limiting, input validation
- **Secrets Management**: Kubernetes Secrets or external vault

## Scalability Approach

- **Horizontal Scaling**: Multiple application instances behind load balancer
- **Database Scaling**: Read replicas, connection pooling
- **Caching Strategy**: Redis for session data and frequent queries
- **CDN Integration**: For static assets and cached responses

## Monitoring and Observability

- **Logging**: Structured logging with correlation IDs
- **Metrics**: Prometheus for system and business metrics
- **Tracing**: OpenTelemetry for distributed tracing
- **Alerting**: Based on SLOs and business KPIs

## Related Documentation

- [Data Flow Diagrams](./02-data-flow.md)
- [Component Interactions](./03-component-interactions.md)
- [Technology Stack](./04-technology-stack.md)
- [Containerization](../06-deployment/01-containerization.md)
- [Database Schema](../04-database/01-database-schema.md)