import streamlit as st
from pathlib import Path

from backend.storage import (
    load_metadata,
    image_exists,
    save_uploaded_image,
    add_image_metadata,
)

from backend.caption import generate_caption
from backend.search import rebuild_search_index, search_images

st.set_page_config(page_title="Image Library", page_icon="🖼️", layout="wide")

st.title("🖼 AI Image Library")

st.write("Upload, organize, and manage your AI-editable image collection.")

search_query = st.text_input(
    "Search your images",
    placeholder="Example: beach sunset, recyclable waste, people in a park",
)

with st.expander("Search Index"):
    st.caption("Embeddings are generated automatically on first search.")

    if st.button("Rebuild Search Index"):
        with st.spinner("Refreshing image embeddings..."):
            try:
                indexed_count = rebuild_search_index()
                st.success(f"Indexed {indexed_count} images.")
            except Exception as e:
                st.error(f"Could not rebuild search index: {e}")

# ==========================================
# Upload Section
# ==========================================

uploaded_file = st.file_uploader("Upload an Image", type=["png", "jpg", "jpeg"])

if uploaded_file:
    if image_exists(uploaded_file.name):
        st.warning("⚠️ This image already exists.")

    else:
        with st.spinner("Saving image..."):
            filepath = save_uploaded_image(uploaded_file)

        with st.spinner("Generating AI caption..."):
            caption = generate_caption(filepath)

        add_image_metadata(uploaded_file.name, filepath, caption)

        st.success("✅ Image uploaded successfully!")

        st.rerun()

st.divider()

# ==========================================
# Image Library
# ==========================================

if search_query.strip():
    with st.spinner("Searching with AI embeddings..."):
        try:
            metadata = search_images(search_query)
        except Exception as e:
            st.error(f"Search failed: {e}")
            metadata = []
else:
    metadata = load_metadata()

if len(metadata) == 0:
    if search_query.strip():
        st.info("No images matched your search.")
    else:
        st.info("No images uploaded yet.")

else:
    if search_query.strip():
        st.subheader(f"🔍 Search Results ({len(metadata)} Images)")
    else:
        st.subheader(f"📚 Image Library ({len(metadata)} Images)")

    cols = st.columns(3)

    for index, image in enumerate(metadata):
        with cols[index % 3]:
            image_path = Path(image["filepath"])

            if image_path.exists():
                st.image(str(image_path), use_container_width=True)

            else:
                st.error("Image Missing")

            st.markdown(f"### {image['filename']}")

            caption = image["caption"]

            if len(caption) > 100:
                caption = caption[:100] + "..."

            st.caption(caption)

            st.write(f"📅 {image['upload_date'][:10]}")

            st.write(f"📝 Versions: {len(image['versions'])}")

            if "search_score" in image:
                search_mode = image.get("search_mode", "semantic").title()
                st.write(f"{search_mode} match: {image['search_score']:.2f}")

            if st.button("View Details", key=image["id"]):
                st.session_state.selected_image = image["id"]

                st.switch_page("pages/image_detail.py")
