from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from langchain_core.messages import HumanMessage
from agent import ai_recruiter_graph

app = FastAPI(title="AI Recruiter Backend")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session_state = {"messages": []}
    
    try:
        while True:
            user_text = await websocket.receive_text()
            session_state["messages"].append(HumanMessage(content=user_text))
            
            # version="v2" is critical for the newest LangGraph streaming features
            async for event in ai_recruiter_graph.astream_events(session_state, version="v2"):
                kind = event["event"]
                
                # This catches individual tokens as the LLM generates them
                if kind == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        await websocket.send_text(content)
                
                # We update the state ONLY when the node is finished
                elif kind == "on_chain_end" and event["name"] == "interviewer":
                    session_state = event["data"]["output"]

            # After the typewriter effect finishes, we show the behind-the-scenes grade
            if "evaluation" in session_state:
                grade = session_state["evaluation"]
                system_log = f"<br><br><i>[SYSTEM LOG]<br>Score: {grade['score']}/10<br>Reason: {grade['feedback']}</i>"
                await websocket.send_text(system_log)
                
            await websocket.send_text("[DONE]")
            
    except WebSocketDisconnect:
        print("A user disconnected.")