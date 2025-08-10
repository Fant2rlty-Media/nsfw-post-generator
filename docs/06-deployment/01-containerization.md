# Containerization

**Version:** 1.0.0  
**Last Updated:** August 10, 2025  
**Document Status:** Approved

## Overview

This document outlines the containerization strategy for the NSFW Novel Generator application. Containerization ensures consistent deployment across different environments, simplifies scaling, and improves development workflows.

## Docker Configuration

### Base Dockerfile

The application uses a multi-stage build process to minimize image size and improve security:

```dockerfile
# Build stage
FROM python:3.9-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Runtime stage
FROM python:3.9-slim

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set working directory
WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder stage
COPY --from=builder /app/wheels /wheels
RUN pip install --no-cache /wheels/*

# Copy application code
COPY . .

# Set ownership
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1

# Set entrypoint
ENTRYPOINT ["./docker-entrypoint.sh"]

# Set default command
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--threads", "2", "app:app"]
```

### Docker Entrypoint Script

The entrypoint script handles initialization tasks:

```bash
#!/bin/bash
set -e

# Wait for database to be ready
if [ -n "$DATABASE_URL" ]; then
  echo "Waiting for database..."
  python -m scripts.wait_for_db
fi

# Run database migrations if needed
if [ "$RUN_MIGRATIONS" = "true" ]; then
  echo "Running migrations..."
  python -m scripts.migrate
fi

# Execute the command passed to docker run
exec "$@"
```

### Docker Compose Configuration

For local development and testing, a Docker Compose configuration is provided:

```yaml
version: '3.8'

services:
  # Flask application
  app:
    build:
      context: .
      dockerfile: Dockerfile
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/novelgenerator
      - REDIS_URL=redis://redis:6379/0
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Database (PostgreSQL)
  db:
    image: postgres:14-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_USER=postgres
      - POSTGRES_DB=novelgenerator
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis for caching and session management
  redis:
    image: redis:6-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Nginx for serving static files and as reverse proxy
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx/conf.d:/etc/nginx/conf.d
      - ./static:/usr/share/nginx/html/static
    depends_on:
      - app
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:
```

### Nginx Configuration

Nginx serves as a reverse proxy and handles static file serving:

```nginx
# /nginx/conf.d/app.conf
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://app:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /usr/share/nginx/html/static/;
        expires 30d;
    }
}
```

## Container Orchestration

### Kubernetes Deployment

For production environments, Kubernetes is used for container orchestration:

#### Application Deployment

```yaml
# k8s/app-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nsfw-novel-generator
  labels:
    app: nsfw-novel-generator
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nsfw-novel-generator
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  template:
    metadata:
      labels:
        app: nsfw-novel-generator
    spec:
      containers:
      - name: app
        image: ${DOCKER_REGISTRY}/nsfw-novel-generator:${IMAGE_TAG}
        ports:
        - containerPort: 5000
        env:
        - name: FLASK_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: redis-url
        - name: OPENROUTER_API_KEY
          valueFrom:
            secretKeyRef:
              name: app-secrets
              key: openrouter-api-key
        resources:
          limits:
            cpu: "1"
            memory: "1Gi"
          requests:
            cpu: "500m"
            memory: "512Mi"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
      imagePullSecrets:
      - name: registry-credentials
```

#### Service Definition

```yaml
# k8s/app-service.yaml
apiVersion: v1
kind: Service
metadata:
  name: nsfw-novel-generator
spec:
  selector:
    app: nsfw-novel-generator
  ports:
  - port: 80
    targetPort: 5000
  type: ClusterIP
```

#### Ingress Configuration

```yaml
# k8s/app-ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: nsfw-novel-generator
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - novel-generator.example.com
    secretName: novel-generator-tls
  rules:
  - host: novel-generator.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: nsfw-novel-generator
            port:
              number: 80
```

#### Secrets Management

```yaml
# k8s/app-secrets.yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-secrets
type: Opaque
data:
  database-url: ${BASE64_ENCODED_DATABASE_URL}
  redis-url: ${BASE64_ENCODED_REDIS_URL}
  openrouter-api-key: ${BASE64_ENCODED_OPENROUTER_API_KEY}
```

#### Horizontal Pod Autoscaler

```yaml
# k8s/app-hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: nsfw-novel-generator
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: nsfw-novel-generator
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

## Best Practices

### Security Best Practices

1. **Minimal Base Images**: Use slim or alpine base images to reduce attack surface
2. **Non-root User**: Run containers as non-root users
3. **Multi-stage Builds**: Separate build and runtime stages
4. **Secrets Management**: Use Kubernetes Secrets or external vault solutions
5. **Image Scanning**: Regularly scan images for vulnerabilities
6. **Read-only Filesystem**: Mount filesystems as read-only where possible

### Resource Optimization

1. **Resource Limits**: Set appropriate CPU and memory limits
2. **Image Size**: Minimize image size by removing unnecessary dependencies
3. **Layer Caching**: Optimize Dockerfile to leverage layer caching
4. **Multi-stage Builds**: Remove build tools from final image

### Reliability Best Practices

1. **Health Checks**: Implement comprehensive health checks
2. **Graceful Shutdown**: Handle SIGTERM signals properly
3. **Readiness Probes**: Ensure containers are ready before receiving traffic
4. **Liveness Probes**: Detect and restart unhealthy containers
5. **Rolling Updates**: Use rolling update strategy for zero-downtime deployments

## Local Development

For local development, a simplified Docker Compose setup is provided:

```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: Dockerfile.dev
    ports:
      - "5000:5000"
    environment:
      - FLASK_ENV=development
      - FLASK_DEBUG=1
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/novelgenerator
      - REDIS_URL=redis://redis:6379/0
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
    volumes:
      - .:/app
    depends_on:
      - db
      - redis
    command: flask run --host=0.0.0.0 --port=5000

  db:
    image: postgres:14-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_USER=postgres
      - POSTGRES_DB=novelgenerator
    ports:
      - "5432:5432"

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Development Dockerfile

```dockerfile
# Dockerfile.dev
FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=app.py

EXPOSE 5000

CMD ["flask", "run", "--host=0.0.0.0", "--port=5000"]
```

## CI/CD Integration

The containerization strategy integrates with CI/CD pipelines:

### GitHub Actions Workflow

```yaml
# .github/workflows/build-deploy.yaml
name: Build and Deploy

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install pytest pytest-cov
        if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
    - name: Test with pytest
      run: |
        pytest --cov=./ --cov-report=xml
    - name: Upload coverage to Codecov
      uses: codecov/codecov-action@v3

  build:
    needs: test
    runs-on: ubuntu-latest
    if: github.event_name == 'push'
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Docker Buildx
      uses: docker/setup-buildx-action@v2
    
    - name: Login to Container Registry
      uses: docker/login-action@v2
      with:
        registry: ${{ secrets.DOCKER_REGISTRY }}
        username: ${{ secrets.DOCKER_USERNAME }}
        password: ${{ secrets.DOCKER_PASSWORD }}
    
    - name: Build and push
      uses: docker/build-push-action@v4
      with:
        context: .
        push: true
        tags: ${{ secrets.DOCKER_REGISTRY }}/nsfw-novel-generator:${{ github.sha }}
        cache-from: type=registry,ref=${{ secrets.DOCKER_REGISTRY }}/nsfw-novel-generator:latest
        cache-to: type=inline
    
    - name: Update latest tag
      uses: docker/build-push-action@v4
      with:
        context: .
        push: true
        tags: ${{ secrets.DOCKER_REGISTRY }}/nsfw-novel-generator:latest

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Kubectl
      uses: azure/setup-kubectl@v3
      
    - name: Set Kubernetes context
      uses: azure/k8s-set-context@v3
      with:
        kubeconfig: ${{ secrets.KUBE_CONFIG }}
    
    - name: Deploy to Kubernetes
      run: |
        # Update image tag in deployment
        sed -i 's|${DOCKER_REGISTRY}|${{ secrets.DOCKER_REGISTRY }}|g' k8s/app-deployment.yaml
        sed -i 's|${IMAGE_TAG}|${{ github.sha }}|g' k8s/app-deployment.yaml
        
        # Apply Kubernetes manifests
        kubectl apply -f k8s/
        
        # Wait for deployment to complete
        kubectl rollout status deployment/nsfw-novel-generator
```

## Cloud Provider Deployment

The containerization strategy is designed to be cloud-agnostic, supporting deployment on:

- **AWS**: Amazon EKS or ECS
- **Google Cloud**: Google Kubernetes Engine (GKE)
- **Azure**: Azure Kubernetes Service (AKS)
- **Digital Ocean**: Digital Ocean Kubernetes
- **Self-hosted**: On-premises Kubernetes or Docker Swarm

## Related Documentation

- [Docker Configuration](./02-docker-configuration.md)
- [Kubernetes Deployment](./03-kubernetes-deployment.md)
- [CI/CD Pipeline](./04-cicd-pipeline.md)
- [Scaling Strategies](./05-scaling-strategies.md)
- [System Architecture](../02-architecture/01-system-architecture.md)