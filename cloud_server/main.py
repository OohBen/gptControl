from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional

app = FastAPI()
command_queue: Dict[str, List[Dict[str, str]]] = {}
results_queue: Dict[str, Dict] = {}

class CommandRequest(BaseModel):
    token: str
    command: str
    file_path: str
    content: Optional[str] = None
    search_term: Optional[str] = None
    replacement: Optional[str] = None

@app.post("/send_command")
async def send_command(request: CommandRequest):
    if request.token not in command_queue:
        command_queue[request.token] = []
    command_queue[request.token].append(request.dict())
    
    while request.token not in results_queue:
        pass

    return results_queue.pop(request.token)

@app.get("/get_commands/{token}")
async def get_commands(token: str):
    if token not in command_queue:
        print(f"[DEBUG] Token not found in command_queue: {token}")
        raise HTTPException(status_code=404, detail="Token not found")
    
    commands = command_queue[token]
    if commands:
        command_queue[token] = []  # Clear only if commands exist

    return commands

@app.post("/send_results")
async def send_results(token: str, result: Dict):
    results_queue[token] = result
    return {"message": "Result received"}

@app.post("/issue_token")
async def issue_token():
    import uuid
    token = str(uuid.uuid4())
    command_queue[token] = []
    print(f"[DEBUG] Token created and added to command_queue: {token}")
    return {"token": token}

@app.get("/debug")
async def debug():
    return {
        "command_queue": command_queue,
        "results_queue": results_queue
    }
