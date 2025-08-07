import os
import torch

from gtts import gTTS
from uuid import uuid4
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline

TEMP_DIR = "./public/temp"

class AudioHandler:
    def __init__(self):
        self.model_id = r"D:\Kerja\PHR Batch 06\openai--whisper-large-v3-turbo"
        self.device = "cuda:0"
        self.torch_dtype = torch.float16
        
        # Transcriber Setup
        self.model = AutoModelForSpeechSeq2Seq.from_pretrained(
            self.model_id,
            torch_dtype= self.torch_dtype,
            low_cpu_mem_usage= True, 
            use_safetensors= True
        ).to(self.device)
        
        self.processor = AutoProcessor.from_pretrained(self.model_id)
        
        self.transcriber = pipeline(
            "automatic-speech-recognition",
            model= self.model,
            tokenizer= self.processor.tokenizer,
            feature_extractor= self.processor.feature_extractor,
            torch_dtype= self.torch_dtype,
            device= self.device,
        )
    
    def transcribe(self, audio_path: str):
        result = self.transcriber(audio_path)
        return result['text']
    
    def to_speech(self, text: str):
        filename = f"{uuid4()}.mp3"
        output_path = os.path.join(TEMP_DIR, filename)
        
        tts = gTTS(text=text, lang="id")
        tts.save(output_path)
        
        return output_path
        