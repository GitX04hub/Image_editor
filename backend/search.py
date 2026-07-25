import math

from openai import OpenAI, OpenAIError

from backend.settings import EMBEDDING_MODEL, OPENAI_API_KEY, require_openai_key
from backend.storage import load_metadata, update_image_embedding

client = OpenAI(api_key=OPENAI_API_KEY)


def _get_embedding(text):
    require_openai_key()

    if not text or text.strip() == "":
        text = "Untitled image"

    response = client.embeddings.create(model=EMBEDDING_MODEL, input=text)

    return response.data[0].embedding


def _cosine_similarity(first, second):
    if not first or not second:
        return 0.0

    dot_product = sum(a * b for a, b in zip(first, second))
    first_magnitude = math.sqrt(sum(a * a for a in first))
    second_magnitude = math.sqrt(sum(b * b for b in second))

    if first_magnitude == 0 or second_magnitude == 0:
        return 0.0

    return dot_product / (first_magnitude * second_magnitude)


def _search_document(image):
    version_prompts = [
        version.get("edit_prompt", "")
        for version in image.get("versions", [])
        if version.get("edit_prompt") != "Original"
    ]

    return " ".join(
        [
            image.get("filename", ""),
            image.get("caption", ""),
            " ".join(version_prompts),
        ]
    ).strip()


def keyword_search_images(query, top_k=12):
    query_terms = [term.lower() for term in query.split() if term.strip()]

    if not query_terms:
        return load_metadata()

    scored_images = []

    for image in load_metadata():
        document = _search_document(image).lower()
        score = sum(1 for term in query_terms if term in document)

        if score > 0:
            scored_image = image.copy()
            scored_image["search_score"] = score / len(query_terms)
            scored_image["search_mode"] = "keyword"
            scored_images.append(scored_image)

    scored_images.sort(key=lambda item: item["search_score"], reverse=True)

    return scored_images[:top_k]


def ensure_image_embedding(image):
    embedding = image.get("caption_embedding")
    model = image.get("embedding_model")

    if embedding and model == EMBEDDING_MODEL:
        return embedding

    embedding = _get_embedding(_search_document(image))
    update_image_embedding(image["id"], embedding, EMBEDDING_MODEL)

    return embedding


def search_images(query, top_k=12):
    query = query.strip()

    if query == "":
        return load_metadata()

    images = load_metadata()
    try:
        query_embedding = _get_embedding(query)
    except (OpenAIError, ValueError):
        return keyword_search_images(query, top_k=top_k)

    scored_images = []

    for image in images:
        try:
            image_embedding = ensure_image_embedding(image)
        except (OpenAIError, ValueError):
            return keyword_search_images(query, top_k=top_k)

        score = _cosine_similarity(query_embedding, image_embedding)

        scored_image = image.copy()
        scored_image["search_score"] = score
        scored_image["search_mode"] = "semantic"
        scored_images.append(scored_image)

    scored_images.sort(key=lambda item: item["search_score"], reverse=True)

    return scored_images[:top_k]


def rebuild_search_index():
    indexed_count = 0

    for image in load_metadata():
        ensure_image_embedding(image)
        indexed_count += 1

    return indexed_count
