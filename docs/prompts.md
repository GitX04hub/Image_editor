# Prompt Handling

Prompt templates live in `backend/prompts.py` so captioning and editing behavior can be tuned without changing Streamlit page code.

## Caption Prompt

The caption prompt asks the vision model for a concise, searchable description. It explicitly requests objects, colors, setting, scene, and activity so the output works well for semantic search.

## Edit Prompt

The edit prompt wraps the user's natural-language instruction with quality guidance:

- Apply the user's requested edit.
- Preserve subject, camera angle, lighting, and composition unless the user asks otherwise.
- Avoid unwanted text, watermarks, logos, and distorted details.

This keeps quick edits predictable while still allowing custom commands like:

```text
Remove the person on the left and fill the background naturally.
```

```text
Turn this into a clean ecommerce product photo on a white background.
```

```text
Replace the sky with northern lights while keeping the mountains realistic.
```

## Preset Prompts

The detail page includes common presets:

- Remove background
- Clean unwanted objects
- Replace sky
- Change colors
- Product-shot styling
- Black-and-white conversion

The presets write into the same custom prompt box, so users can edit them before generation.
