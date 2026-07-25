CAPTION_PROMPT = """
Describe this image accurately in 1-2 sentences. Mention the important objects,
colors, scene, setting, and activity. Write in a way that helps future semantic
search queries find this image.
""".strip()


def build_edit_prompt(user_prompt: str):
    return f"""
You are an expert AI image editor. Apply this user edit:

{user_prompt.strip()}

Keep the result realistic and high quality. Preserve the original subject,
camera angle, lighting, and composition unless the user explicitly asks to
change them. Avoid adding unwanted text, watermarks, logos, or distorted
details.
""".strip()
