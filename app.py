import streamlit as st

st.set_page_config(
    page_title="AI Image Editing Platform",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------
# Session State
# -----------------------------------

if "selected_image" not in st.session_state:
    st.session_state.selected_image = None

# -----------------------------------
# Header
# -----------------------------------

st.title("🖼 AI Image Editing Platform")

st.markdown("""
Welcome to the **AI Image Editing Platform**.

This application allows you to:

- 📤 Upload images
- 🤖 Generate AI captions
- ✨ Edit images using natural language
- 📜 Track version history
- 🔍 Search images using AI (Week 3)
""")

st.divider()

# -----------------------------------
# Features
# -----------------------------------

col1, col2 = st.columns(2)

with col1:
    st.subheader("📚 Image Library")

    st.write("""
Browse all uploaded images, generate captions,
view metadata, and manage your collection.
""")

    if st.button("Open Image Library", use_container_width=True, type="primary"):
        st.switch_page("pages/library.py")

with col2:
    st.subheader("✨ AI Features")

    st.markdown("""
Current Features

- ✅ AI Caption Generation
- ✅ Natural Language Editing
- ✅ Version History

Coming Soon

- 🔍 Semantic Image Search
- 🎨 Similar Image Discovery
""")

st.divider()

# -----------------------------------
# Workflow
# -----------------------------------

st.header("📌 Workflow")

st.markdown("""
1. Upload an image.

2. AI automatically generates a caption.

3. Browse images in the library.

4. Open an image.

5. Describe the edit in natural language.

6. AI generates a new edited version.

7. All previous versions remain available.
""")

st.divider()

# -----------------------------------
# Technology Stack
# -----------------------------------

st.header("🛠 Technology Stack")

tech1, tech2, tech3 = st.columns(3)

with tech1:
    st.info("""
**Frontend**

- Streamlit
- Pillow
""")

with tech2:
    st.info("""
**Backend**

- Python
- OpenAI API
""")

with tech3:
    st.info("""
**Storage**

- JSON
- Local Images

Week 3

- ChromaDB
""")

st.divider()

# -----------------------------------
# Footer
# -----------------------------------

st.caption("AI-Powered Image Editing Platform | Built with Streamlit + OpenAI")
