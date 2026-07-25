import streamlit as st
from pathlib import Path

from backend.storage import (
    add_version,
    delete_image,
    get_image_by_id,
    get_latest_version_path,
    load_metadata,
)

from backend.editing import IMAGE_EDIT_MODEL, edit_image

st.set_page_config(page_title="Image Details", page_icon="🖼️", layout="wide")

# ---------------------------------
# Check Selected Image
# ---------------------------------

def show_image_picker(message):
    st.warning(message)

    metadata = load_metadata()

    if not metadata:
        st.info("Upload an image from the library before opening the detail page.")

        if st.button("Back to Library"):
            st.switch_page("pages/library.py")

        st.stop()

    options = {image["filename"]: image["id"] for image in metadata}
    selected_filename = st.selectbox("Choose an image", list(options.keys()))

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Open Selected Image", type="primary", use_container_width=True):
            st.session_state.selected_image = options[selected_filename]
            st.rerun()

    with col2:
        if st.button("Back to Library", use_container_width=True):
            st.session_state.selected_image = None
            st.switch_page("pages/library.py")

    st.stop()


selected_image_id = st.session_state.get("selected_image")

if not selected_image_id:
    show_image_picker("No image is selected yet.")

image_data = get_image_by_id(selected_image_id)

if image_data is None:
    st.session_state.selected_image = None
    show_image_picker("That image record no longer exists. Choose another image.")

if not Path(image_data["filepath"]).exists():
    st.error("The original image file is missing from disk.")

    if st.button("Back to Library", use_container_width=True):
        st.switch_page("pages/library.py")

    st.stop()

# ---------------------------------
# Page Title
# ---------------------------------

st.title("🖼 Image Details")

left, right = st.columns([2, 1])

versions = image_data.get("versions", [])
current_version = versions[-1] if versions else None
current_image_path = get_latest_version_path(image_data)
current_image_exists = Path(current_image_path).exists()

# ---------------------------------
# Image
# ---------------------------------

with left:
    if current_image_exists:
        st.image(current_image_path, use_container_width=True)

        if current_version:
            st.caption(f"Current canvas: Version {current_version['version']}")
    else:
        st.error("Current image file is missing.")

# ---------------------------------
# Metadata
# ---------------------------------

with right:
    st.subheader("Image Information")

    st.write(f"**Filename:** {image_data['filename']}")

    st.write(f"**Upload Date:** {image_data['upload_date']}")

    st.write(f"**Versions:** {len(image_data['versions'])}")

    if current_version:
        st.write(f"**Current Version:** {current_version['version']}")

    st.write("### Caption")

    st.info(image_data["caption"])

    st.divider()

    confirm_delete = st.checkbox("Confirm delete")

    if st.button("Delete Image", disabled=not confirm_delete, use_container_width=True):
        if delete_image(image_data["id"]):
            st.session_state.selected_image = None
            st.success("Image deleted.")
            st.switch_page("pages/library.py")
        else:
            st.error("Image could not be deleted.")

st.divider()

# ---------------------------------
# Preset Buttons
# ---------------------------------

st.subheader("Quick AI Edits")

presets = {
    "Remove Background": "Remove the background and make it transparent while preserving the main subject.",
    "Clean Objects": "Remove all background clutter and unwanted objects while keeping the main subject natural.",
    "Replace Sky": "Replace the sky with a beautiful sunset.",
    "Change Colors": "Make the colors more vibrant, balanced, and polished while preserving realism.",
    "Product Shot": "Place the main subject on a clean studio background with soft professional lighting.",
    "Black & White": "Convert this image into a high contrast black and white photograph.",
}

columns = st.columns(3)

for index, (label, preset_prompt) in enumerate(presets.items()):
    with columns[index % 3]:
        if st.button(label, use_container_width=True):
            st.session_state.edit_prompt = preset_prompt

# ---------------------------------
# Prompt
# ---------------------------------

prompt = st.text_area(
    "Describe your edit",
    key="edit_prompt",
    height=120,
    placeholder="Example: Replace the sky with northern lights.",
)

# ---------------------------------
# Generate
# ---------------------------------

if st.button("✨ Generate Edit", type="primary"):
    if not current_image_exists:
        st.error("Cannot edit because the current image file is missing.")

    elif prompt.strip() == "":
        st.warning("Please enter an edit prompt.")

    else:
        with st.spinner("Generating edited image..."):
            try:
                edited_path = edit_image(current_image_path, prompt)

                add_version(
                    image_data["id"],
                    edited_path,
                    prompt,
                    source_image_path=current_image_path,
                    model=IMAGE_EDIT_MODEL,
                )

                st.success("Image edited successfully!")

                st.rerun()

            except Exception as e:
                st.error(str(e))

st.divider()

# ---------------------------------
# Version History
# ---------------------------------

st.subheader("📜 Version History")

for version in reversed(versions):
    st.markdown(f"### Version {version['version']}")

    col1, col2 = st.columns([1, 2])

    with col1:
        if Path(version["image_path"]).exists():
            st.image(version["image_path"], width=180)

    with col2:
        st.write(f"**Prompt:** {version['edit_prompt']}")

        st.write(f"**Created:** {version['timestamp']}")

        if version.get("model"):
            st.write(f"**Model:** {version['model']}")

        version_path = Path(version["image_path"])

        if version_path.exists():
            with open(version_path, "rb") as image_file:
                st.download_button(
                    "Download Version",
                    image_file,
                    file_name=version_path.name,
                    mime="image/png",
                    key=f"download_{image_data['id']}_{version['version']}",
                )

    st.divider()

# ---------------------------------
# Back
# ---------------------------------

if st.button("⬅ Back to Library"):
    st.switch_page("pages/library.py")
