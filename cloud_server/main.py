from fastapi import FastAPI, HTTPException, Depends
import paho.mqtt.client as mqtt
from sqlalchemy import Column, String, create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import uuid
from dotenv import load_dotenv
import os
import json
import time

# Load environment variables
load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Database setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Token(Base):
    __tablename__ = 'tokens'
    token = Column(String, primary_key=True)

Base.metadata.create_all(bind=engine)

# MQTT broker configuration
broker_url = "bc9c4ae7fafc4a9db43bb6f8d783a602.s1.eu.hivemq.cloud"
broker_port = 8883

# Initialize MQTT client
mqtt_client = mqtt.Client()
mqtt_client.tls_set()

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
    new_token = Token(token=token)
    db.add(new_token)
    db.commit()
    return {"token": token}

@app.post("/send_command")
async def send_command(data: dict):
    token = data.get("token")
    response_topic = str(uuid.uuid4())  # Generate a unique response topic

    command_data = {
        "command": data.get("command"),
        "file_path": data.get("file_path"),
        "content": data.get("content"),
        "search_term": data.get("search_term"),
        "replacement": data.get("replacement"),
        "response_topic": response_topic
    }

    response_data = {"message": "Timeout waiting for response"}
    response_received = False

    def on_message(client, userdata, message):
        nonlocal response_data, response_received
        response_data = {"response": message.payload.decode()}
        response_received = True
        client.disconnect()

    mqtt_client.connect(broker_url, broker_port)
    mqtt_client.username_pw_set(token)
    mqtt_client.subscribe(response_topic)
    mqtt_client.on_message = on_message

    mqtt_client.publish(token, json.dumps(command_data))

    mqtt_client.loop_start()

    # Wait for the response with a timeout
    timeout = 10  # seconds
    start_time = time.time()
    while not response_received and time.time() - start_time < timeout:
        time.sleep(0.1)

    mqtt_client.loop_stop()
    mqtt_client.unsubscribe(response_topic)
    return response_data
