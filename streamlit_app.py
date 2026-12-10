"""Streamlit chat UI for the Discord docs agent (bonus 2). Run:  streamlit run streamlit_app.py"""
import re
import uuid

import streamlit as st
from PIL import Image as PILImage

# Imported once per server process, so the graph and its memory survive Streamlit's re-runs
from agent_core import CFG, REPO_DIR, ask, clip_embed, search_images

st.set_page_config(page_title="Discord docs agent")
st.title("Discord Activities & Tutorials guide agent")
st.caption(f"{CFG['MODEL']} · RAG over the Discord docs · CLIP screenshots · live Discord status")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = uuid.uuid4().hex   # one LangGraph thread per browser session
    st.session_state.history = []                   # (role, text, tool calls, screenshot paths)

with st.sidebar:
    st.markdown("**Try:**\n- What are Linked Roles in Discord?\n"
                "- Give me the .env variables needed for that tutorial, with a comment header containing today's date.\n"
                "- How do I set up a URL mapping for my Activity?\n- Is Discord down right now?")
    if st.button("New chat"):
        st.session_state.clear()
        st.rerun()
    st.divider()
    st.markdown("**Search by screenshot**")
    upload = st.file_uploader("Upload a screenshot", type=["png", "jpg", "jpeg", "webp", "gif"])
    if upload:
        picture = PILImage.open(upload).convert("RGB")
        st.image(picture, caption="Your screenshot")
        for hit in search_images(clip_embed([picture])[0], k=3, max_distance=1.0):
            st.image(str(REPO_DIR / hit["path"]), caption=f"{hit['alt']} (distance {hit['distance']:.2f})")
            st.caption(f"Explained in: [{hit['section']}]({hit['url']})")


def show(role, text, calls, images):
    with st.chat_message(role):
        if calls:
            st.caption("Tools: " + ", ".join(f"`{c['tool']}({c['args']})`" for c in calls))
        st.markdown(text)
        for path in images:
            st.image(str(REPO_DIR / path), caption=path, width=480)


for turn in st.session_state.history:
    show(*turn)

if question := st.chat_input("Ask about Discord Activities or the tutorials..."):
    show("user", question, [], [])
    with st.spinner("Thinking..."):
        calls, answer = ask(question, st.session_state.thread_id)
    images = list(dict.fromkeys(p for c in calls for p in re.findall(r"IMAGE: (\S+)", c["output"])))
    calls = [{"tool": c["tool"], "args": c["args"]} for c in calls]
    show("assistant", answer, calls, images)
    st.session_state.history += [("user", question, [], []), ("assistant", answer, calls, images)]
