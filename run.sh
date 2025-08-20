#!/bin/bash

echo "Starting Real Estate Assistant..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "Error: .env file not found. Please copy .env.example to .env and fill in your API keys."
    exit 1
fi

# Start FastAPI server
echo "Starting FastAPI server..."
uvicorn app.api.websocket:app --host 0.0.0.0 --port 8000 --reload
