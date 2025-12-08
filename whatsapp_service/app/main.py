from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import whatsapp, chatbot
import os
import logging
from dotenv import load_dotenv

# Load env vars
load_dotenv()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="WhatsApp Chatbot Service")

# CORS
origins = ["*"] # Adjust for production

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(whatsapp.router, prefix="/api")
app.include_router(chatbot.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "service": "WhatsApp Chatbot Service",
        "status": "running",
        "version": "1.0.0"
    }
