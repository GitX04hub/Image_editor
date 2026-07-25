# Architecture

## System Overview

The MVP is a Streamlit application with a small Python backend. It uses OpenAI APIs for three AI tasks: captioning uploaded images, editing images from natural language, and embedding captions for semantic search. The app stores images and metadata locally so it can run without a separate database service.

## Architecture Diagram

```mermaid
flowchart TD
    User[User] --> UI[Streamlit UI]
    UI --> Library[Library Page]
    UI --> Detail[Image Detail Page]

    Library --> Storage[Storage Backend]
    Library --> Caption[Caption Service]
    Library --> Search[Search Service]
    Detail --> Editing[Image Editing Service]
    Detail --> Storage

    Caption --> VisionModel[OpenAI Vision Model]
    Editing --> ImageModel[OpenAI Image Model]
    Search --> EmbeddingModel[OpenAI Embeddings]

    Storage --> Uploads[uploads/]
    Storage --> Edited[edited/]
    Storage --> Metadata[database/metadata.json]
    Search --> Metadata
```

## Components

`app.py`

Entry screen and navigation to the image library.

`pages/library.py`

Handles upload, caption generation, library display, semantic search, and search-index rebuilds.

`pages/image_detail.py`

Shows the selected image, metadata, preset edits, custom edit prompt, version history, downloads, and deletion.

`backend/storage.py`

Owns local directories, metadata loading/saving, image records, version records, latest-version lookup, embedding persistence, and deletion.

`backend/caption.py`

Encodes images and sends them to the configured OpenAI vision model for caption generation.

`backend/editing.py`

Sends the current image version and edit instruction to the configured OpenAI image model and saves the generated result.

`backend/search.py`

Generates embeddings, stores them in metadata, computes cosine similarity, and falls back to keyword search if embeddings are unavailable.

`backend/prompts.py`

Central place for caption and image-edit prompt templates.

`backend/settings.py`

Loads `.env` and centralizes model names.

## Data Model

Each image record in `database/metadata.json` contains:

- `id`: unique image identifier
- `filename`: original filename
- `filepath`: local original image path
- `upload_date`: ISO timestamp
- `caption`: AI-generated description
- `embedding_generated`: search-index status
- `caption_embedding`: optional semantic-search vector
- `embedding_model`: embedding model used
- `versions`: original and edited image versions

Each version contains:

- `version`: version number
- `image_path`: local path to that version
- `source_image_path`: previous version used as input, when available
- `edit_prompt`: original edit command
- `timestamp`: ISO timestamp
- `model`: image model used, when available

## Search Flow

1. The user enters a query in the library page.
2. The query is embedded with the configured embedding model.
3. Each image caption plus edit prompts is embedded if no current embedding exists.
4. Cosine similarity ranks images against the query.
5. Results are shown in descending similarity order.
6. If the embedding API is unavailable, keyword search is used as a fallback.

## Editing Flow

1. The detail page chooses the latest version as the active canvas.
2. The user selects a preset or writes a custom instruction.
3. The edit prompt template adds quality and preservation guidance.
4. The configured image model returns a generated PNG.
5. The new image is saved in `edited/`.
6. A version record is appended to metadata.
7. Search embeddings are invalidated so future searches include the new prompt.

## Storage Choice

The MVP uses JSON and local folders because this keeps the project simple, demo-ready, and easy to inspect. For a production app, `database/metadata.json` could be replaced by SQLite/Postgres and `uploads/` plus `edited/` could move to object storage.
