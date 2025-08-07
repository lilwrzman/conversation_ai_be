import os
import ffmpeg

from uuid import uuid4
from utils import InferenceAgent, AudioHandler
from fastapi import APIRouter, Request, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse

agent = InferenceAgent(model="gemma3:4b")
router = APIRouter()
audio = AudioHandler()

TEMP_DIR = './public/temp'
os.makedirs(TEMP_DIR, exist_ok=True)

@router.post('/speech')
async def speech(request: Request):
    data = await request.json()
    text = data.get('text', "")
    
    if text.strip() == "":
        return JSONResponse(
            status_code=422,
            content={ "status": "error", "message": "Validation error", "errors": {"text": ["Text is required"]}})  
    
    audio_path = audio.to_speech(text=text)
    return FileResponse(path=audio_path, media_type='audio/mpeg', filename='response.mp3') 
    
@router.post('/transcribe')
async def transcribe(file: UploadFile = File(...)):
    file_ext = os.path.splitext(file.filename)[1]
    webm_path = os.path.join(TEMP_DIR, f"{uuid4()}{file_ext}")
    wav_path = os.path.join(TEMP_DIR, f"{uuid4()}.wav")

    try:
        with open(webm_path, "wb") as buffer:
            contents = await file.read()
            buffer.write(contents)
        
        ffmpeg.input(webm_path).output(wav_path).run(overwrite_output=True)
        text = audio.transcribe(audio_path=wav_path)
        
        return JSONResponse(
            status_code=200,
            content={ "status": "success", "data": { "text": text.strip() }}
        )
    finally:
        if os.path.exists(webm_path):
            os.remove(webm_path)
        if os.path.exists(wav_path):
            os.remove(wav_path)

@router.post("/chat")
async def chat(request: Request):
    data = await request.json()
    question = data.get("question", "")
    session_id = data.get("session_id", "")
    user_id = data.get("user_id", "")
    
    if session_id == "" or user_id == "":
        return JSONResponse(
            status_code=401,
            content={ "status": "error", "message": "Unauthorized." })  
    
    if question.strip() == "":
        return JSONResponse(
            status_code=422,
            content={ "status": "error", "message": "Validation error", "errors": {"question": ["Question is required"]}})  
        
    response_text = await agent.chat(question=question, session_id=session_id, user_id=user_id)
    return JSONResponse(
            status_code=200,
            content={ "status": "success", "data": { "answer": response_text }})  