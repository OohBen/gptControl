from fastapi import FastAPI, HTTPException, Query, Body
from pydantic import BaseModel
from typing import Dict, Optional
import uuid

app = FastAPI()
command_queue: Dict[str, Dict[str, Dict[str, str]]] = {}
results_queue: Dict[str, Dict] = {}

class CommandRequest(BaseModel):
    token: str
    command: str
    file_path: str
    content: Optional[str] = None
    search_term: Optional[str] = None
    replacement: Optional[str] = None
    start_line: Optional[int] = None
    end_line: Optional[int] = None

class ResultModel(BaseModel):
    result: Dict

@app.post("/issue_token")
async def issue_token():
    token = str(uuid.uuid4())
    command_queue[token] = {}
    print(f"Token issued: {token}")
    print(f"Command queue: {command_queue}")
    return {"token": token}

@app.post("/send_command")
async def send_command(request: CommandRequest):
    token = request.token
    if token not in command_queue:
        raise HTTPException(status_code=404, detail="Invalid token")

    request_id = str(uuid.uuid4())
    command_queue[token][request_id] = request.model_dump()
    
    return {"request_id": request_id}

@app.get("/get_result/{request_id}")
async def get_result(request_id: str):
    if request_id in results_queue:
        return results_queue.pop(request_id)
    raise HTTPException(status_code=404, detail="Result not found")

@app.post("/send_results")
async def send_results(request_id: str = Query(...), result: ResultModel = Body(...)):
    results_queue[request_id] = result.result
    return {"message": "Result received"}

@app.get("/get_commands/{token}")
async def get_commands(token: str):
    if token not in command_queue:
        raise HTTPException(status_code=404, detail="Invalid token")
    
    # Check if there are any commands for the given token
    commands = command_queue.get(token)
    
    # Clear commands only if there are any present
    if commands:
        command_queue[token] = {}
    
    return commands if commands else {}
