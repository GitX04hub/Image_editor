import base64
import uuid
from pathlib import Path
from datetime import datetime

from openai import OpenAI, OpenAIError

from backend.prompts import build_edit_prompt
from backend.settings import IMAGE_EDIT_MODEL, OPENAI_API_KEY, require_openai_key

client = OpenAI(api_key=OPENAI_API_KEY)

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
EDITED_DIR = BASE_DIR / "edited"

EDITED_DIR.mkdir(exist_ok=True)


def _transparent_background_requested(prompt: str):
    prompt = prompt.lower()

    return "remove background" in prompt or "transparent background" in prompt


def edit_image(image_path: str, prompt: str):
    """
    Edit an image using OpenAI's GPT Image model.

    Args:
        image_path (str): Path to original image.
        prompt (str): Natural language editing instruction.

    Returns:
        str: Saved edited image path.
    """

    require_openai_key()

    if not prompt or prompt.strip() == "":
        raise ValueError("Edit prompt cannot be empty.")

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"{image_path} does not exist.")

    filename = image_path.stem
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = uuid.uuid4().hex[:8]

    output_path = EDITED_DIR / f"{filename}_{timestamp}_{suffix}.png"
    final_prompt = build_edit_prompt(prompt)
    background = "transparent" if _transparent_background_requested(prompt) else "auto"

    try:
        with open(image_path, "rb") as img:
            result = client.images.edit(
                model=IMAGE_EDIT_MODEL,
                image=img,
                prompt=final_prompt,
                size="auto",
                quality="medium",
                output_format="png",
                input_fidelity="high",
                background=background,
            )
    except OpenAIError as e:
        raise RuntimeError(f"OpenAI image edit failed: {e}") from e

    image_base64 = result.data[0].b64_json

    if not image_base64:
        raise RuntimeError("OpenAI image edit did not return image data.")

    image_bytes = base64.b64decode(image_base64)

    with open(output_path, "wb") as f:
        f.write(image_bytes)

    return str(output_path)
