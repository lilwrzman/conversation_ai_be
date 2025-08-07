import sqlite3

from typing import Optional
from datetime import datetime
from sqlite3 import Connection

class DBManager:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.log_manager = ChatLogManager(conn=self.conn)
        self.history_manager = ChatHistoryManager(conn=self.conn)
    
    def close(self):
        self.conn.close()
    
class ChatLogManager:
    def __init__(self, conn: Connection):
        self.table_name = "chat_log"
        self.conn = conn
        self.cursor = self.conn.cursor()
        self._create_table()
    
    def _create_table(self):
        self.cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {self.table_name} (
            session_id TEXT PRIMARY KEY,
            user_id TEXT,
            log TEXT,
            last_updated TEXT
        )
        ''')
        self.conn.commit()

    def save(self, session_id: str, user_id, log: str):
        now = datetime.now().isoformat()
        self.cursor.execute(f"""
        INSERT INTO {self.table_name} (session_id, user_id, log, last_updated)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET 
            log = excluded.log,
            last_updated = excluded.last_updated
        """, (session_id, user_id, log, now))
        self.conn.commit()
    
    def get_one(self, session_id: str) -> Optional[str]:
        self.cursor.execute(f'SELECT log FROM {self.table_name} WHERE session_id = ?', (session_id,))
        row = self.cursor.fetchone()
        return row[0] if row else None
    
    def delete(self, session_id: str):
        self.cursor.execute(f'DELETE FROM {self.table_name} WHERE session_id = ?', (session_id,))
        self.conn.commit()
    
class ChatHistoryManager:
    def __init__(self, conn: Connection):
        self.table_name = "chat_history"
        self.conn = conn
        self.cursor = self.conn.cursor()
        self._create_table()
        
    def _create_table(self):
        self.cursor.execute(f'''
        CREATE TABLE IF NOT EXISTS {self.table_name} (
            session_id TEXT PRIMARY KEY,
            user_id TEXT,
            history TEXT,
            last_updated TEXT
        )
        ''')
        self.conn.commit()
        
    def save(self, session_id: str, user_id: str, history: str):
        now = datetime.now().isoformat()
        self.cursor.execute(f"""
        INSERT INTO {self.table_name} (session_id, user_id, history, last_updated)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(session_id) DO UPDATE SET 
            history = excluded.history,
            last_updated = excluded.last_updated
        """, (session_id, user_id, history, now))
        self.conn.commit()
        
    def get_one(self, session_id: str) -> Optional[str]:
        self.cursor.execute(f'SELECT history FROM {self.table_name} WHERE session_id = ?', (session_id,))
        row = self.cursor.fetchone()
        return row[0] if row else None
    
    def delete(self, session_id: str):
        self.cursor.execute(f'DELETE FROM {self.table_name} WHERE session_id = ?', (session_id,))
        self.conn.commit()