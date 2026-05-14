import os
import uuid

from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from search import search_image

app = FastAPI()

UPLOAD_FOLDER = "uploads"
IMAGE_FOLDER = "image_resources"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Serve frontend
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

# Serve product images
app.mount(
    "/images",
    StaticFiles(directory=IMAGE_FOLDER),
    name="images"
)

@app.get("/", response_class=HTMLResponse)
async def home():

    with open("static/index.html", "r") as f:
        return f.read()

@app.post("/search")
async def search(file: UploadFile = File(...)):

    temp_name = f"{uuid.uuid4()}.jpg"

    temp_path = os.path.join(
        UPLOAD_FOLDER,
        temp_name
    )

    with open(temp_path, "wb") as f:
        f.write(await file.read())

    results = search_image(temp_path)

    matches = []

    for meta in results["metadatas"][0]:

        matches.append({
            "title": meta["title"],
            "url": meta["url"],

            # frontend can directly use this
            "image": f"/images/{meta['image']}"
        })

    return {
        "results": matches
    }