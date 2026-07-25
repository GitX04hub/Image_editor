import base64

from openai import OpenAI, OpenAIError

from backend.prompts import CAPTION_PROMPT
from backend.settings import OPENAI_API_KEY, VISION_MODEL, require_openai_key

client = OpenAI(api_key=OPENAI_API_KEY)


def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def generate_caption(image_path):
    """
    Generate AI caption using GPT Vision.
    """

    require_openai_key()

    try:
        base64_image = encode_image(image_path)

        response = client.responses.create(
            model=VISION_MODEL,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": CAPTION_PROMPT},
                        {
                            "type": "input_image",
                            "image_url": f"data:image/jpeg;base64,{base64_image}",
                        },
                    ],
                }
            ],
            max_output_tokens=800,
        )

        caption = response.output_text.strip()

        if not caption:
            raise RuntimeError("OpenAI caption generation returned empty text.")

        return caption
    except OpenAIError as e:
        raise RuntimeError(f"OpenAI caption generation failed: {e}") from e
