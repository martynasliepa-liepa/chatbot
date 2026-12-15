import os
import logging
from typing import List, Dict
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from backend.rag_engine import ask_chatbot

load_dotenv()

# Užrasine
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
app = FastAPI(title="TechNamai Pokalbių Roboto API", version="1.0")
# Sesijų saugojimas
sessions_memory: Dict[str, List[dict]] = {}

class ChatRequest(BaseModel):
    session_id: str
    message: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[str]
    response_time_sec: float

@app.get("/health")
def health_check():
    return {"status": "ok", "model": os.getenv("LLM_MODEL_NAME", "technamai-bot")}

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    user_msg = req.message.strip()
    if not user_msg:
        raise HTTPException(status_code=400, detail="Žinutė negali būti tuščia.")
    model_name = os.getenv("LLM_MODEL_NAME", "technamai-bot")
    logger.info(f"Sesija [{req.session_id}] | Klausimas: {user_msg}")

    # sesijos istorija

    if req.session_id not in sessions_memory:
        sessions_memory[req.session_id] = []
    history = sessions_memory[req.session_id]
    try:

        # jungiam RAG ir LLM model

        result = ask_chatbot(question=user_msg, model_name=model_name, history=history)
        
        # Išsaugome klausimą ir atsakymą į sesijos istoriją
        
        history.append({"role": "user", "content": user_msg})
        history.append({"role": "assistant", "content": result["answer"]})
        logger.info(
            f"Sesija [{req.session_id}] | Atsakyta per {result['response_time_sec']}s | Šaltiniai: {result['sources']}"
        )
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            response_time_sec=result["response_time_sec"]
        )
    except Exception as e:
        # Klaidos
        logger.error(f"Klaida apdorojant užklausą sesijoje [{req.session_id}]: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Atsiprašome, įvyko vidinė sistemos klaida. Bandykite dar kartą vėliau."
        )