import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router

app = FastAPI(
    title="medieval marginalia explorer",
    description="api for serving manuscript data and yolo detections",
    version="1.0.0"
)

# configure cors to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod, replace with actual frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# mount static files (images)
# ensure the directory exists to avoid startup errors
image_dir = os.path.join("frontend", "public", "images")
os.makedirs(image_dir, exist_ok=True)
app.mount("/images", StaticFiles(directory=image_dir), name="images")

CROP_DIR = os.path.abspath("data/crops")
if os.path.exists(CROP_DIR):
    app.mount("/crops", StaticFiles(directory=CROP_DIR), name="crops")

# serve test images if they exist
IMAGE_DIR_E2E = os.path.abspath("data/images_e2e")
if os.path.exists(IMAGE_DIR_E2E):
    app.mount("/images_e2e", StaticFiles(directory=IMAGE_DIR_E2E), name="images_e2e")

@app.get("/")
async def root():
    return {
        "message": "Welcome to the Medieval Marginalia Explorer API",
        "docs": "/docs",
        "status": "active"
    }

app.include_router(router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
