from fastapi import FastAPI, HTTPException, Query, Body
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Optional
import os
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

class ResultModel(BaseModel):
    result: Dict

@app.post("/send_command")
async def send_command(request: CommandRequest):
    if request.token not in command_queue:
        command_queue[request.token] = {}

    request_id = str(uuid.uuid4())
    command_queue[request.token][request_id] = request.dict()
    
    return {"request_id": request_id}

@app.get("/get_result/{request_id}")
async def get_result(request_id: str):
    if request_id not in results_queue:
        raise HTTPException(status_code=404, detail="Result not found")
    
    return results_queue.pop(request_id)

@app.get("/get_commands/{token}")
async def get_commands(token: str):
    if token not in command_queue:
        raise HTTPException(status_code=404, detail="Token not found")
    
    commands = command_queue[token]
    command_queue[token] = {}
    return commands

@app.post("/send_results")
async def send_results(request_id: str = Query(...), result: ResultModel = Body(...)):
    results_queue[request_id] = result.result
    return {"message": "Result received"}

@app.post("/issue_token")
async def issue_token():
    token = str(uuid.uuid4())
    command_queue[token] = {}
    return {"token": token}

@app.get("/files/{request_id}/{filename}")
async def serve_file(request_id: str, filename: str):
    file_path = f"files/{request_id}/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)
