import streamlit as st
import asyncio
import websockets
import json
from typing import Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="Real Estate Assistant",
    page_icon="🏠",
    layout="wide"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = "demo_session"

st.title("🏠 Real Estate Assistant")
st.markdown("Ask me about properties, locations, and nearby amenities in Bangalore!")

# Example queries in sidebar
with st.sidebar:
    st.header("Example Queries")
    st.markdown("""
    **Property Search:**
    - "Show me 3BHK apartments in Indiranagar with good amenities"
    - "Compare properties in Koramangala vs JP Nagar"
    - "Find luxury apartments under ₹1 crore"
    
    **Location Search:**
    - "Find hospitals within 2 km of Indiranagar"
    - "Show me parks near Koramangala 4th Block"
    - "Best schools around Whitefield"
    
    **Mixed Queries:**
    - "Recommend family-friendly areas with good schools and parks nearby"
    - "2BHK apartments near metro stations with hospitals within 1 km"
    """)

# Chat interface
chat_container = st.container()

# Display chat history
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

# Input area
if prompt := st.chat_input("Ask about properties or locations..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.write(prompt)
    
    # Create placeholder for assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Connect to WebSocket and stream response
        async def get_response():
            uri = "ws://localhost:8000/ws"
            
            try:
                async with websockets.connect(uri) as websocket:
                    # Send query
                    message = {
                        "session_id": st.session_state.session_id,
                        "message": prompt,
                        "stream": True
                    }
                    await websocket.send(json.dumps(message))
                    
                    # Receive streaming response
                    steps = []
                    response_text = ""
                    
                    async for raw_message in websocket:
                        try:
                            event = json.loads(raw_message)
                            event_type = event.get("event")
                            data = event.get("data")
                            
                            if event_type == "step":
                                steps.append(data)
                            elif event_type == "response":
                                response_text = data
                            elif event_type == "error":
                                response_text = f"Error: {data}"
                            elif event_type == "done":
                                break
                                
                        except json.JSONDecodeError:
                            continue
                    
                    return response_text, steps
                    
            except Exception as e:
                logger.error(f"WebSocket connection error: {e}")
                return f"Connection error: {str(e)}", []
        
        # Run async function
        try:
            response, steps = asyncio.run(get_response())
            
            # Display processing steps (optional)
            if steps:
                with st.expander("Processing Steps"):
                    for step in steps:
                        st.text(f"• {step}")
            
            # Display final response
            message_placeholder.write(response)
            full_response = response
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            message_placeholder.write(error_msg)
            full_response = error_msg
    
    # Add assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": full_response})

# Footer
st.markdown("---")
st.markdown("*Built with FastAPI, LangGraph, and Streamlit*")
