import streamlit as st
import requests

API_URL = "http://localhost:8000/chat"
STREAM_URL = "http://localhost:8000/chat/stream"

st.set_page_config(page_title="Gtop AI  ~  Azimov", page_icon="🤖", layout="centered")

st.title("🤖 What can I do for you")
st.markdown("Общайся и узнавай больше с Gtop AI 💬")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Поясню все что пожелаешь ...",):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_reply = ""

        with requests.post(STREAM_URL, json={"message": prompt}, stream=True) as r:
            for line in r.iter_lines():
                if line:
                    decoded_line = line.decode("utf-8")
                    if decoded_line.startswith("data: "):
                        content = decoded_line[6:]
                        if content == "[DONE]":
                            break
                        full_reply += content
                        message_placeholder.markdown(full_reply + "▌")

        message_placeholder.markdown(full_reply)

        if "```" in full_reply:
            segments = full_reply.split("```")
            for i, seg in enumerate(segments):
                if i % 2 == 0:
                    if seg.strip():
                        st.markdown(seg)
                else:
                    lines = seg.split("\n")
                    if lines[0].lower() in ["python", "go", "js", "javascript", "rust", "c#", "java", "kotlin"]:
                        lang = lines[0].lower()
                        code_content = "\n".join(lines[1:])
                    else:
                        lang = "python"
                        code_content = seg
                    st.code(code_content, language=lang)
        else:
            st.markdown(full_reply)

    st.session_state.messages.append({"role": "assistant", "content": full_reply})
