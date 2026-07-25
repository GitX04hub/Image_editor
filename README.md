# AI Image Editing Platform

An AI-first Streamlit MVP for uploading images, generating captions, editing images with natural language, tracking image versions, and searching an image library semantically.

## Features

- Upload PNG, JPG, and JPEG images.
- Generate searchable captions with an OpenAI vision model.
- Browse uploaded images in a responsive library grid.
- Open an image detail page with metadata and version history.
- Edit the current image version with natural language prompts.
- Use preset edit actions for background removal, object cleanup, color enhancement, product-shot styling, sky replacement, and black-and-white conversion.
- Store every edit as a new version with timestamp, source image path, prompt, and model metadata.
- Search images using OpenAI text embeddings with keyword fallback.
- Store app data locally using JSON and file-system image folders.

## Tech Stack

- Python
- Streamlit
- OpenAI SDK
- Local JSON metadata store
- Local file storage for uploaded and edited images

## Project Structure

```text
AI_image_editor/
  app.py
  pages/
    library.py
    image_detail.py
  backend/
    caption.py
    editing.py
    prompts.py
    search.py
    settings.py
    storage.py
  database/
    metadata.json
  uploads/
  edited/
  versions/
  docs/
```

## Setup

1. Create and activate a virtual environment.

```bash
python -m venv genAI_env
source genAI_env/bin/activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create a `.env` file.

```bash
cp .env.example .env
```

4. Add your OpenAI API key.

```text
OPENAI_API_KEY=your_openai_api_key_here
```

5. Run the app.

```bash
python -m streamlit run app.py
```

## Model Configuration

Defaults are defined in `backend/settings.py` and can be overridden in `.env`.

```text
OPENAI_VISION_MODEL=gpt-5
OPENAI_IMAGE_MODEL=gpt-image-1
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

## How It Works

1. A user uploads an image in the library page.
2. The backend stores the image locally in `uploads/`.
3. OpenAI vision captioning creates a concise image description.
4. Metadata is saved in `database/metadata.json`.
5. The user opens an image detail page and enters an edit instruction.
6. OpenAI image editing generates a new PNG in `edited/`.
7. The new version is appended to the image record.
8. Semantic search embeds captions and edit prompts, then ranks images by cosine similarity.

## Assignment Coverage

Week 1:

- Upload interface
- Image grid
- AI captions
- JSON metadata backend
- Technical architecture documentation

Week 2:

- Natural language image editing
- Preset edit buttons
- Version history with thumbnails
- Prompt handling module
- Model and prompt explanation

Week 3:

- Natural language search
- Caption/edit-prompt embeddings
- Retrieval logic
- Backend error handling improvements
- Architecture diagram
- README and usage guide

GitHub publishing and hosted deployment are intentionally left for a later step.
