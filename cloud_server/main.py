import os
from fastapi import FastAPI, WebSocket, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import Column, String, create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import uuid
from dotenv import load_dotenv
import json
# Load environment variables from .env file
# load_dotenv()

# Retrieve individual components of the database URL
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not all([DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD]):
    raise ValueError("Some required environment variables for database connection are missing")

# Construct the PostgreSQL database URL
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Token(Base):
    __tablename__ = 'tokens'
    token = Column(String, primary_key=True)

app = FastAPI()

# Check if the table exists using SQLAlchemy's inspect
inspector = inspect(engine)
if not inspector.has_table(Token.__tablename__):
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/issue_token")
async def issue_token(db: Session = Depends(get_db)):
    token = str(uuid.uuid4())
    new_token = Token(token=token)
    db.add(new_token)
    db.commit()
    return {"token": token}

@app.post("/command")
async def command_handler(data: dict):
    token = data.get("token")
    command_data = data.get("command_data")

    websocket = local_server_connections.get(token)
    if not websocket:
        raise HTTPException(status_code=400, detail="Local server not connected")

    await websocket.send_text(json.dumps(command_data))
    response = await websocket.receive_text()
    return JSONResponse(content={"response": response})

local_server_connections = {}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, db: Session = Depends(get_db)):
    await websocket.accept()
    token = websocket.headers.get("Authorization")

    if not db.query(Token).filter(Token.token == token).first():
        await websocket.close()
        return

    local_server_connections[token] = websocket
    try:
        while True:
            await websocket.receive_text()
    except Exception:
        del local_server_connections[token]
