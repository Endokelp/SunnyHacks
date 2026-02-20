import sqlite3
import os
import logging
from typing import Optional, List
from src.data.manifest_parser import ManuscriptMetadata, FolioMetadata

logger = logging.getLogger("DatabaseManager")


class DatabaseManager:
    """
    SQLite persistence layer for manuscript and folio data.
    """

    def __init__(self, db_path: str = "data/marginalia.db"):
        self.db_path = db_path

        # Ensure parent directory exists (unless :memory:)
        if db_path != ":memory:":
            os.makedirs(os.path.dirname(db_path), exist_ok=True)

        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS manuscripts (
                ark_id TEXT PRIMARY KEY,
                shelfmark TEXT NOT NULL,
                title TEXT NOT NULL,
                date_min INTEGER,
                date_max INTEGER,
                date_certainty TEXT DEFAULT 'unknown',
                origin_place TEXT,
                lat REAL,
                lon REAL,
                language TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS folios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id TEXT NOT NULL,
                folio_number TEXT NOT NULL,
                image_url TEXT NOT NULL,
                width INTEGER,
                height INTEGER,
                FOREIGN KEY (parent_id) REFERENCES manuscripts(ark_id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS marginalia (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                folio_id INTEGER NOT NULL,
                bbox_x INTEGER NOT NULL,
                bbox_y INTEGER NOT NULL,
                bbox_w INTEGER NOT NULL,
                bbox_h INTEGER NOT NULL,
                confidence REAL DEFAULT 0.0,
                crop_path TEXT,
                FOREIGN KEY (folio_id) REFERENCES folios(id)
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS labels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                marginalia_id INTEGER NOT NULL,
                motif_type TEXT NOT NULL,
                confidence REAL DEFAULT 0.0,
                model_version TEXT DEFAULT 'v0.1',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (marginalia_id) REFERENCES marginalia(id)
            )
        """)
        self.conn.commit()

    def upsert_manuscript(self, ark_id: str, metadata: ManuscriptMetadata,
                          lat: Optional[float] = None, lon: Optional[float] = None):
        """
        Insert or replace a manuscript record.
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO manuscripts
                (ark_id, shelfmark, title, date_min, date_max, date_certainty, origin_place, lat, lon, language)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ark_id,
            metadata.shelfmark,
            metadata.title,
            metadata.date_min,
            metadata.date_max,
            metadata.date_certainty,
            metadata.origin_place,
            lat,
            lon,
            metadata.language
        ))
        self.conn.commit()
        logger.info(f"Upserted manuscript: {metadata.shelfmark}")

    def insert_folios(self, ark_id: str, folios: List[FolioMetadata]):
        """
        Bulk insert folios for a manuscript. Clears existing folios first (idempotent).
        """
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM folios WHERE parent_id = ?", (ark_id,))
        for folio in folios:
            cursor.execute("""
                INSERT INTO folios (parent_id, folio_number, image_url, width, height)
                VALUES (?, ?, ?, ?, ?)
            """, (ark_id, folio.folio_number, folio.image_url, folio.width, folio.height))
        self.conn.commit()
        logger.info(f"Inserted {len(folios)} folios for {ark_id}")

    def insert_marginalia(self, folio_id: int, bbox_x: int, bbox_y: int, bbox_w: int, bbox_h: int, 
                          confidence: float = 0.0, crop_path: Optional[str] = None) -> int:
        """
        Insert a detected marginalia record. Returns the new ID.
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO marginalia (folio_id, bbox_x, bbox_y, bbox_w, bbox_h, confidence, crop_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (folio_id, bbox_x, bbox_y, bbox_w, bbox_h, confidence, crop_path))
        self.conn.commit()
        return cursor.lastrowid

    def insert_label(self, marginalia_id: int, motif_type: str, confidence: float = 0.0, 
                     model_version: str = "v0.1"):
        """
        Insert a classification label for a marginalia record.
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO labels (marginalia_id, motif_type, confidence, model_version)
            VALUES (?, ?, ?, ?)
        """, (marginalia_id, motif_type, confidence, model_version))
        self.conn.commit()

    def get_marginalia_for_folio(self, folio_id: int) -> List[dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM marginalia WHERE folio_id = ?", (folio_id,))
        return [dict(row) for row in cursor.fetchall()]

    def get_all_marginalia(self) -> List[dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM marginalia")
        return [dict(row) for row in cursor.fetchall()]

    def get_manuscript(self, ark_id: str) -> Optional[dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM manuscripts WHERE ark_id = ?", (ark_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_manuscripts(self) -> List[dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM manuscripts")
        return [dict(row) for row in cursor.fetchall()]

    def get_folios(self, ark_id: str) -> List[dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM folios WHERE parent_id = ?", (ark_id,))
        return [dict(row) for row in cursor.fetchall()]

    def count_manuscripts(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM manuscripts")
        return cursor.fetchone()[0]

    def count_folios(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM folios")
        return cursor.fetchone()[0]

    def count_marginalia(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM marginalia")
        return cursor.fetchone()[0]

    def get_marginalia_with_filters(self, motif_type: Optional[str] = None, 
                                    date_min: Optional[int] = None, 
                                    date_max: Optional[int] = None) -> List[dict]:
        """
        Query marginalia with optional filters for motif type and date range.
        Joins with manuscripts and labels to provide context.
        """
        query = """
            SELECT 
                m.id, m.folio_id, m.bbox_x, m.bbox_y, m.bbox_w, m.bbox_h, m.confidence as det_conf, m.crop_path,
                f.parent_id as ms_id, f.folio_number,
                ms.title, ms.date_min, ms.date_max, ms.origin_place, ms.lat, ms.lon,
                l.motif_type, l.confidence as class_conf
            FROM marginalia m
            JOIN folios f ON m.folio_id = f.id
            JOIN manuscripts ms ON f.parent_id = ms.ark_id
            LEFT JOIN labels l ON l.marginalia_id = m.id
            WHERE 1=1
        """
        params = []
        if motif_type:
            query += " AND l.motif_type = ?"
            params.append(motif_type)
        if date_min is not None:
            query += " AND ms.date_min >= ?"
            params.append(date_min)
        if date_max is not None:
            query += " AND ms.date_max <= ?"
            params.append(date_max)
        
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_analytics_timeline(self) -> List[dict]:
        """
        Returns count of marginalia per century or decade based on available dates.
        """
        query = """
            SELECT 
                (ms.date_min / 100) * 100 as century,
                l.motif_type,
                COUNT(*) as count
            FROM marginalia m
            JOIN folios f ON m.folio_id = f.id
            JOIN manuscripts ms ON f.parent_id = ms.ark_id
            JOIN labels l ON l.marginalia_id = m.id
            WHERE ms.date_min IS NOT NULL
            GROUP BY century, l.motif_type
            ORDER BY century ASC
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]

    def get_analytics_geographic(self) -> List[dict]:
        """
        Returns marginalia counts grouped by origin location for map visualization.
        """
        query = """
            SELECT 
                ms.origin_place, ms.lat, ms.lon,
                l.motif_type,
                COUNT(*) as count
            FROM marginalia m
            JOIN folios f ON m.folio_id = f.id
            JOIN manuscripts ms ON f.parent_id = ms.ark_id
            JOIN labels l ON l.marginalia_id = m.id
            WHERE ms.lat IS NOT NULL AND ms.lon IS NOT NULL
            GROUP BY ms.origin_place, ms.lat, ms.lon, l.motif_type
        """
        cursor = self.conn.cursor()
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        self.conn.close()
