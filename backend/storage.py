import json
import shutil
import uuid
from contextlib import suppress
from pathlib import Path
from datetime import datetime

# -----------------------------
# Project Directories
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_FOLDER = BASE_DIR / "uploads"
DATABASE_FOLDER = BASE_DIR / "database"
METADATA_FILE = DATABASE_FOLDER / "metadata.json"

UPLOAD_FOLDER.mkdir(exist_ok=True)
DATABASE_FOLDER.mkdir(exist_ok=True)

if not METADATA_FILE.exists():
    METADATA_FILE.write_text("[]")


# -----------------------------
# Load Metadata
# -----------------------------


def load_metadata():
    try:
        with open(METADATA_FILE, "r") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Metadata file is invalid JSON: {METADATA_FILE}") from e


# -----------------------------
# Save Metadata
# -----------------------------


def save_metadata(data):
    temp_file = METADATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w") as f:
        json.dump(data, f, indent=4)

    temp_file.replace(METADATA_FILE)


# -----------------------------
# Check Duplicate Image
# -----------------------------


def image_exists(filename):

    metadata = load_metadata()

    for image in metadata:
        if image["filename"] == filename:
            return True

    return False


# -----------------------------
# Save Uploaded Image
# -----------------------------


def save_uploaded_image(uploaded_file):

    destination = UPLOAD_FOLDER / uploaded_file.name

    with open(destination, "wb") as f:
        shutil.copyfileobj(uploaded_file, f)

    return str(destination.resolve())


# -----------------------------
# Add New Image Metadata
# -----------------------------


def add_image_metadata(filename, filepath, caption):

    metadata = load_metadata()

    image_id = uuid.uuid4().hex

    timestamp = datetime.now().isoformat()

    record = {
        "id": image_id,
        "filename": filename,
        "filepath": filepath,
        "upload_date": timestamp,
        "caption": caption,
        "embedding_generated": False,
        "versions": [
            {
                "version": 1,
                "image_path": filepath,
                "edit_prompt": "Original",
                "timestamp": timestamp,
            }
        ],
    }

    metadata.append(record)

    save_metadata(metadata)

    return image_id


# -----------------------------
# Get Image By ID
# -----------------------------


def get_image_by_id(image_id):

    metadata = load_metadata()

    for image in metadata:
        if image["id"] == image_id:
            return image

    return None


# -----------------------------
# Add New Version
# -----------------------------


def add_version(image_id, edited_image_path, prompt, source_image_path=None, model=None):

    metadata = load_metadata()

    for image in metadata:
        if image["id"] == image_id:
            version_number = len(image["versions"]) + 1

            image["versions"].append(
                {
                    "version": version_number,
                    "image_path": edited_image_path,
                    "source_image_path": source_image_path,
                    "edit_prompt": prompt,
                    "timestamp": datetime.now().isoformat(),
                    "model": model,
                }
            )
            image["embedding_generated"] = False
            image.pop("caption_embedding", None)
            image.pop("embedding_model", None)

            save_metadata(metadata)

            return version_number

    return None


# -----------------------------
# Latest Version Path
# -----------------------------


def get_latest_version_path(image):

    versions = image.get("versions", [])

    if versions:
        return versions[-1].get("image_path", image["filepath"])

    return image["filepath"]


# -----------------------------
# Update Caption (Optional)
# -----------------------------


def update_caption(image_id, new_caption):

    metadata = load_metadata()

    for image in metadata:
        if image["id"] == image_id:
            image["caption"] = new_caption
            image["embedding_generated"] = False
            image.pop("caption_embedding", None)
            image.pop("embedding_model", None)

            save_metadata(metadata)

            return True

    return False


# -----------------------------
# Mark Embedding Generated
# -----------------------------


def mark_embedding_generated(image_id):

    metadata = load_metadata()

    for image in metadata:
        if image["id"] == image_id:
            image["embedding_generated"] = True

            save_metadata(metadata)

            return True

    return False


# -----------------------------
# Store Search Embedding
# -----------------------------


def update_image_embedding(image_id, embedding, model):

    metadata = load_metadata()

    for image in metadata:
        if image["id"] == image_id:
            image["caption_embedding"] = embedding
            image["embedding_model"] = model
            image["embedding_generated"] = True

            save_metadata(metadata)

            return True

    return False


# -----------------------------
# Delete Image (Future Use)
# -----------------------------


def delete_image(image_id, remove_files=True):

    metadata = load_metadata()

    updated = []
    deleted = None

    for image in metadata:
        if image["id"] == image_id:
            deleted = image
        else:
            updated.append(image)

    if deleted is None:
        return False

    if remove_files:
        image_paths = {deleted.get("filepath")}
        image_paths.update(version.get("image_path") for version in deleted.get("versions", []))

        for image_path in image_paths:
            if image_path:
                with suppress(FileNotFoundError):
                    Path(image_path).unlink()

    save_metadata(updated)

    return True
