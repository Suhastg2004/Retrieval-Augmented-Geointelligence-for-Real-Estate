import json
from typing import Dict, Any
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.graph.graph import run_graph_stream
from app.services.vectordb import vector_db
from app.core.config import settings
from app.core.logging import setup_logging, logger

# Setup logging
setup_logging()

app = FastAPI(title="Real Estate Assistant API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WebSocketMessage(BaseModel):
    session_id: str
    message: str
    stream: bool = True

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Initializing Real Estate Assistant...")
    
    # Initialize vector database
    csv_path = "./app/data/vectordb_seed.csv"
    try:
        await vector_db.ensure_index(csv_path)
        logger.info("Vector database ready")
    except Exception as e:
        logger.error(f"Failed to initialize vector database: {e}")
        raise

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Real Estate Assistant API is running"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await websocket.accept()
    logger.info("WebSocket connection established")
    
    try:
        while True:
            # Receive message
            raw_message = await websocket.receive_text()
            
            try:
                # Parse message
                data = json.loads(raw_message)
                message = WebSocketMessage(**data)
                
                logger.info(f"Received query: {message.message}")
                
                # Process query through graph
                async for event in run_graph_stream(message.message, message.session_id):
                    await websocket.send_json(event)
                    
            except json.JSONDecodeError:
                await websocket.send_json({
                    "event": "error",
                    "data": "Invalid JSON message format"
                })
            except Exception as e:
                logger.error(f"Message processing error: {e}")
                await websocket.send_json({
                    "event": "error", 
                    "data": f"Processing error: {str(e)}"
                })
                
    except WebSocketDisconnect:
        logger.info("WebSocket connection closed")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.close()
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
