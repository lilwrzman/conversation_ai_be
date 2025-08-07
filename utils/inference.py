import json

from .db import DBManager
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

class InferenceAgent:
    def __init__(self, model):
        self.db = DBManager('./db/chat_session.db')
        self.model = OllamaLLM(model=model)
        
        response_template = """
        You are a friendly AI assistant.
        Always reply in Bahasa Indonesia with warmth and clarity.
        Keep your answer short, like chatting with a friend (2-3 sentences max).
        If the user asks for more details, then you can give a longer answer.

        Here is the conversation history to keep context:
        {history}

        Now, respond to the user's new question below.

        User: {question}
        AI:
        """
        
        summarize_template = """
        Summarize the following interaction briefly but clearly.
        Focus on what the user asked and what the AI responded.
        Keep the summary in Bahasa Indonesia.

        Conversation:
        User: {question}
        AI: {answer}

        Summary:
        """
        
        self.response_prompt = ChatPromptTemplate.from_template(response_template)
        self.summarize_prompt = ChatPromptTemplate.from_template(summarize_template)
        
        self.response_chain = self.response_prompt | self.model
        self.summarize_chain = self.summarize_prompt | self.model
        
    async def _summarize_response(self, question: str, answer: str) -> str:
        """Summarize the interaction contextually"""
        response = await self.summarize_chain.ainvoke({
            "question": question,
            "answer": answer
        })
        
        return response.content.strip() if hasattr(response, 'content') else response.strip()
    
    async def _latest_history(self, session_id):
        """Get latest history by session id"""
        history = self.db.history_manager.get_one(session_id=session_id) or ""
        return history
    
    async def _save_history(self, latest:str, question: str, answer: str, session_id: str, user_id: str):
        """Summarizing current interaction then save it along the latest history"""
        current = await self._summarize_response(question=question, answer=answer)
        # TODO re-summarize if token reach threshold
        
        updated_history = latest + '\n' + current
        
        self.db.history_manager.save(session_id=session_id, user_id=user_id, history=updated_history)
        
    async def _save_log(self, question: str, answer: str, session_id: str, user_id: str):
        latest_log_str = self.db.log_manager.get_one(session_id=session_id) or "[]"
        latest_log = latest_log_str
        while isinstance(latest_log, str):
            latest_log = json.loads(latest_log)

        latest_log.append({
            "text": question,
            "isSender": True
        })
        
        latest_log.append({
            "text": answer,
            "isSender": False
        })
        
        new_log = json.dumps(latest_log)
        self.db.log_manager.save(session_id=session_id, user_id=user_id, log=new_log)
        
    async def chat(self, question: str, session_id: str, user_id: str) -> str:
        """Answer user question, summarize, and store to DB"""
        latest_history = await self._latest_history(session_id=session_id)
        response = await self.response_chain.ainvoke({"question": question, "history": latest_history})
        answer = response.content if hasattr(response, 'content') else response
        
        await self._save_log(question=question, answer=answer, session_id=session_id, user_id=user_id)
        await self._save_history(latest=latest_history, question=question, answer=answer, session_id=session_id, user_id=user_id)
        
        return answer