# Metadata store module
import sqlite3
from typing import Optional
from storage.schemas import Memory


class MetadataStore:
    def __init__(self, db_path: str = "memory.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._create_table()

    def _create_table(self):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                actor TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                confidence REAL NOT NULL,
                tags TEXT
            )
            """
        )
        self.conn.commit()

    def insert_memory(self, memory: Memory):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO memories
            (memory_id, type, actor, content, timestamp, confidence, tags)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                memory.memory_id,
                memory.type.value,
                memory.actor,
                memory.content,
                memory.timestamp.isoformat(),
                memory.confidence,
                ",".join(memory.tags),
            ),
        )
        self.conn.commit()

    def fetch_memory(self, memory_id: str) -> Optional[Memory]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM memories WHERE memory_id = ?", (memory_id,)
        )
        row = cursor.fetchone()

        if not row:
            return None

        return Memory(
            memory_id=row[0],
            type=row[1],
            actor=row[2],
            content=row[3],
            timestamp=row[4],
            confidence=row[5],
            tags=row[6].split(",") if row[6] else [],
        )

    def delete_memory(self, memory_id: str):
        cursor = self.conn.cursor()
        cursor.execute(
            "DELETE FROM memories WHERE memory_id = ?", (memory_id,)
        )
        self.conn.commit()

    def delete_all(self):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM memories")
        self.conn.commit()
