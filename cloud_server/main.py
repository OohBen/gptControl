from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import Column, String, create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import uuid
from typing import Dict, List

# Database URL from user preference
DATABASE_URL = "postgresql://tokens_ow4a_user:GoFtYY3Ev2ZniSw8oqFTBYkFwXjqo7Ma@dpg-corc5n7sc6pc73dmh03g-a/tokens_ow4a"

# Database setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Token(Base):
    __tablename__ = 'tokens'
    token = Column(String, primary_key=True)

Base.metadata.create_all(bind=engine)

# Command queue to store commands for each token
command_queue: Dict[str, List[Dict[str, str]]] = {}

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/issue_token")
async def issue_token(db: Session = Depends(get_db)):
    token = str(uuid.uuid4())
    print(f"[DEBUG] Generated new token: {token}")
    new_token = Token(token=token)
    db.add(new_token)
    db.commit()
    command_queue[token] = []
    return {"token": token}

@app.post("/send_command")
async def send_command(data: dict):
    token = data.get("token")
    if token not in command_queue:
        raise HTTPException(status_code=404, detail="Token not found")

    command_data = {
        "command": data.get("command"),
        "file_path": data.get("file_path"),
        "content": data.get("content"),
        "search_term": data.get("search_term"),
        "replacement": data.get("replacement")
    }
    command_queue[token].append(command_data)
    print(f"[DEBUG] Command added to queue for {token}: {command_data}")
    return {"message": "Command added to queue"}

@app.get("/get_commands/{token}")
async def get_commands(token: str):
    if token not in command_queue:
        raise HTTPException(status_code=404, detail="Token not found")

    commands = command_queue[token]
    command_queue[token] = []  # Clear the queue after sending
    print(f"[DEBUG] Sending commands for {token}: {commands}")
    return commands
