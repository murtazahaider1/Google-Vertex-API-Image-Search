import chromadb
from vertexai.vision_models import Image


import vertexai
from vertexai.vision_models import MultiModalEmbeddingModel

PROJECT_ID = "project-06d5f795-2e4b-4372-93d"
LOCATION = "us-central1"

vertexai.init(
    project=PROJECT_ID,
    location=LOCATION
)

model = MultiModalEmbeddingModel.from_pretrained(
    "multimodalembedding@001"
)

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_collection(
    name="zarr_products"
)

def search_image(image_path, top_k=5):

    image = Image.load_from_file(image_path)

    embeddings = model.get_embeddings(
        image=image
    )

    vector = embeddings.image_embedding

    results = collection.query(
        query_embeddings=[vector],
        n_results=top_k
    )

    return results