from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager
from azure_ai_agent import create_agent
class ChatRequest(BaseModel):
    message:str

app_state: dict = {}

@asynccontextmanager
async def lifespan(app: FastAPI):

    agent ,expense_plugin= await create_agent()
    app_state['agent']= agent
    app_state['expense_plugin']= expense_plugin

    yield

    print("[lifespan] Shutting down.")
    await expense_plugin.close() 


app = FastAPI(title="Azure_AI_Agent_API",lifespan=lifespan)

app.add_middleware( 
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        agent = app_state.get("agent")
        response = await agent.get_response(
            messages=request.message
        )

        return {
            "response": str(response)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
