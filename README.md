# Real Estate Assistant - Multi-Node LangGraph Application

A sophisticated real estate assistant built with FastAPI, LangGraph, and modern AI technologies. The system combines property search (RAG) with location-based services (Google Places API) to provide comprehensive real estate assistance.

## 🏗️ Architecture

The application uses a multi-node LangGraph architecture:

- **Router Node**: Analyzes user queries to determine intent (property search, location search, or mixed)
- **RAG Node**: Searches property database using vector embeddings
- **Places Node**: Finds nearby locations using Google Maps/Places API
- **Synthesizer Node**: Combines results into coherent, user-friendly responses
- **WebSocket API**: Provides real-time streaming responses
- **Streamlit UI**: Interactive demo interface

## 🚀 Features

- **Intelligent Query Routing**: Automatically detects whether users want property info, location info, or both
- **Vector-based Property Search**: Uses OpenAI embeddings with FAISS for semantic property search
- **Location Services**: Google Places API integration for finding nearby amenities
- **Real-time Streaming**: WebSocket-based responses with live updates
- **Mixed Query Support**: Handles complex queries combining property and location requirements

## 📋 Prerequisites

- Python 3.10 or higher
- OpenAI API key (for LLM and embeddings)
- Google Maps/Places API key
- Git

## 🔧 Setup Instructions

### 1. Clone and Setup Environment

