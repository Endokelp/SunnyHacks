import argparse
import os
import logging
from src.data.storage import DatabaseManager
from src.ml.pipeline import MLPipeline

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PipelineScript")

def main():
    parser = argparse.ArgumentParser(description="Run End-to-End ML Pipeline")
    parser.add_argument("--db", type=str, default="data/marginalia.db", help="Path to SQLite database")
    parser.add_argument("--model", type=str, default=None, help="Path to trained model checkpoint (optional)")
    parser.add_argument("--folio", type=int, default=None, help="Specific folio ID to process (optional)")
    parser.add_argument("--images", type=str, default="data/images", help="Root directory for folio images")
    args = parser.parse_args()

    if not os.path.exists(args.db):
        logger.error(f"Database not found: {args.db}")
        return

    db = DatabaseManager(args.db)
    pipeline = MLPipeline(db, model_path=args.model, image_root=args.images)

    try:
        if args.folio:
            # process single folio
            cursor = db.conn.cursor()
            cursor.execute("SELECT parent_id, image_url FROM folios WHERE id = ?", (args.folio,))
            row = cursor.fetchone()
            if not row:
                logger.error(f"Folio ID {args.folio} not found in database")
                return
            
            ark_id, url = row
            filename = url.split('/')[-1] if not url.endswith('/') else "default.jpg"
            if not filename.endswith('.jpg'):
                filename += ".jpg"
            image_path = os.path.join("data/images", ark_id, filename)
            
            if os.path.exists(image_path):
                pipeline.process_folio(args.folio, image_path)
            else:
                logger.error(f"Image not found for folio {args.folio}: {image_path}")
        else:
            # process all
            logger.info("Starting batch processing of all folios...")
            total_marginalia = pipeline.process_all_folios()
            logger.info(f"Batch processing complete. Total marginalia detected and stored: {total_marginalia}")
            
    finally:
        db.close()

if __name__ == "__main__":
    main()
