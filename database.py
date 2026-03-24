"""
SQLite历史记录管理模块
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional


class HistoryManager:
    def __init__(self, db_path: str = "scoring_history.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS scoring_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                script_preview TEXT NOT NULL,
                script_full TEXT NOT NULL,
                total_score REAL NOT NULL,
                dimension_scores TEXT NOT NULL,
                evaluation TEXT NOT NULL,
                ai_analysis TEXT,
                red_flags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_record(self, script: str, scoring_result: Dict, ai_analysis: Optional[Dict] = None) -> int:
        """保存评分记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        script_preview = script[:100] + "..." if len(script) > 100 else script
        
        cursor.execute("""
            INSERT INTO scoring_history 
            (script_preview, script_full, total_score, dimension_scores, evaluation, ai_analysis, red_flags)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            script_preview,
            script,
            scoring_result["total_score"],
            json.dumps(scoring_result["dimension_scores"], ensure_ascii=False),
            scoring_result["evaluation"],
            json.dumps(ai_analysis, ensure_ascii=False) if ai_analysis else None,
            json.dumps(scoring_result.get("red_flags", []), ensure_ascii=False)
        ))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def get_history(self, limit: int = 20) -> List[Dict]:
        """获取历史记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, script_preview, total_score, dimension_scores, evaluation, 
                   created_at, red_flags
            FROM scoring_history
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "script_preview": row[1],
                "total_score": row[2],
                "dimension_scores": json.loads(row[3]),
                "evaluation": row[4],
                "created_at": row[5],
                "red_flags": json.loads(row[6]) if row[6] else []
            })
        
        return results
    
    def get_record(self, record_id: int) -> Optional[Dict]:
        """获取单条记录详情"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, script_preview, script_full, total_score, dimension_scores, 
                   evaluation, ai_analysis, red_flags, created_at
            FROM scoring_history
            WHERE id = ?
        """, (record_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "id": row[0],
            "script_preview": row[1],
            "script_full": row[2],
            "total_score": row[3],
            "dimension_scores": json.loads(row[4]),
            "evaluation": row[5],
            "ai_analysis": json.loads(row[6]) if row[6] else None,
            "red_flags": json.loads(row[7]) if row[7] else [],
            "created_at": row[8]
        }
    
    def delete_record(self, record_id: int) -> bool:
        """删除记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM scoring_history WHERE id = ?", (record_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return bool(deleted)
    
    def clear_history(self) -> int:
        """清空所有历史"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM scoring_history")
        count = cursor.fetchone()[0]
        
        cursor.execute("DELETE FROM scoring_history")
        conn.commit()
        conn.close()
        
        return count
