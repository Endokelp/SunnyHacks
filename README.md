# Medieval Marginalia Explorer

**A search engine for discovering the grotesque and the beautiful in medieval manuscripts.**

This tool is designed to unearth the hidden "doodles" (marginalia) living in the margins of digitized medieval manuscripts.

## What is this?

The Medieval Marginalia Explorer uses computer vision to automatically detect, classify, and extract:
*   Dragons and Hybrids
*   Knights and Combat
*   Grotesques

It presents these findings in a dashboard that visualizes the geography of these illustrations.

## How to Use It

### The Dashboard
*   **Gallery**: Browse high-resolution crops of detected marginalia.
*   **Interactive Map**: Explore the origins of manuscripts.
*   **Filters**: Filter the gallery by motif using the category buttons.

### The Backend
*   Powered by FastAPI.
*   Serves real manuscript data and image crops.
*   **Docs**: Visit `http://localhost:8000/docs` to see the API documentation.

## Quick Start

**Prerequisite**: Python 3.12+

Run the full stack with a single command:

```bash
python run_dev.py
```

This launches:
*   **Frontend**: http://localhost:5173
*   **Backend**: http://localhost:8000

## Tech Stack

*   **Frontend**: React, Vite, Tailwind CSS, Framer Motion, Leaflet Maps.
*   **Backend**: Python, FastAPI, SQLite.
*   **ML Pipeline**: Ultralytics YOLOv11, OpenCV.

*SunnyHacks Hackathon Submission 2026*
