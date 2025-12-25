import datetime
from fastapi import FastAPI, APIRouter
from langchain_core.messages import HumanMessage
from agent.agent import AgentManager
from API.input_model import InputModel
from API.output_model import OutputModel
from API.core.get_content import get_content

router = APIRouter()
agent_manager = AgentManager()
app = FastAPI(title="FAQ Agent API")

@app.on_event("startup")
async def startup_event():
    print("🚀 App starting up (on_event style)...")
    await agent_manager.setup()

@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 App shutting down (on_event style)...")
    await agent_manager.cleanup()

@app.post("/chat", response_model=OutputModel)
async def chat_endpoint(message: InputModel):
    config = {"configurable": {"thread_id": message.session_id}}
    inputs = {"messages": [HumanMessage(content=message.question)]}
    
    try:
        # We pass the executor directly to get_content
        content = await get_content(agent_manager.agent_executor, inputs, config)

        return OutputModel(
            question=message.question,
            answer=content,
            session_id=message.session_id,
            utc_time_stamp=datetime.datetime.utcnow()
        )
    except Exception as e:
        return OutputModel(
            question=message.question,
            answer=f"Error: {str(e)}",
            session_id=message.session_id,
            utc_time_stamp=datetime.datetime.utcnow()
        )

# Include the router if you plan to use it via quest parameters, 
# although here we are using the app instance directly for the POST.
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
