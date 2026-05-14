import os
import json
import chromadb
from vertexai.vision_models import Image

import vertexai
from vertexai.vision_models import MultiModalEmbeddingModel


vertexai.init(

    project="project-06d5f795-2e4b-4372-93d",

    location="us-central1"

)

# -----------------------------
# CONFIG
# -----------------------------

PROJECT_ID = "project-06d5f795-2e4b-4372-93d"
LOCATION = "us-central1"

IMAGE_FOLDER = "image_resources"
JSON_FILE = "zarr_products.json"



model = MultiModalEmbeddingModel.from_pretrained(
    "multimodalembedding@001"
)

# -----------------------------
# INIT CHROMA
# -----------------------------

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="zarr_products"
)

# -----------------------------
# LOAD PRODUCTS
# -----------------------------

with open(JSON_FILE, "r", encoding="utf-8") as f:
    products = json.load(f)

# -----------------------------
# BUILD INDEX
# -----------------------------

for idx, product in enumerate(products):

    title = product["title"]
    url = product["url"]

    for img_obj in product["image_urls"]:

        filename = img_obj["filename"]

        image_path = os.path.join(
            IMAGE_FOLDER,
            filename
        )

        if not os.path.exists(image_path):
            print("Missing:", filename)
            continue

        try:

            image = Image.load_from_file(image_path)

            embeddings = model.get_embeddings(
                image=image
            )

            vector = embeddings.image_embedding

            unique_id = f"{idx}_{filename}"

            collection.add(
                ids=[unique_id],
                embeddings=[vector],
                metadatas=[{
                    "title": title,
                    "url": url,
                    "image": filename
                }]
            )

            print("Indexed:", filename)

        except Exception as e:
            print("Error:", filename, e)

print("DONE")