# Multi-stage production Dockerfile for Code Archeologist
FROM python:3.11-slim

# Install system dependencies (git, nodejs)
RUN apt-get update && apt-get install -y git nodejs npm && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install backend dependencies
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Build frontend assets
COPY frontend/package*.json ./frontend/
RUN cd frontend && npm ci || npm install

COPY frontend ./frontend
RUN cd frontend && npm run build

# Copy backend application
COPY backend ./backend
COPY README.md ARCHITECTURE.md AGENTS.md AGENTS_AND_SKILLS.md PRD.md ./

EXPOSE 8000

ENV PORT=8000
ENV ENVIRONMENT=production

CMD ["uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]
