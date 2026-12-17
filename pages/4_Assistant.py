import streamlit as st
from assistant.chatbot import ask_stream
from ui import setup
setup()

st.title("AI Nutrition Assistant")
st.session_state.setdefault("chat", [])

QUICK = ["Which foods are rich in protein?", "What should I eat after a workout?",
         "Suggest a homemade recipe for my nutrient gaps"]
clicked = None
for column, question in zip(st.columns(3), QUICK):
    if column.button(question):
        clicked = question

for message in st.session_state.chat:
    with st.chat_message("assistant" if message["role"] == "model" else "user"):
        st.write(message["text"])

prompt = st.chat_input("Ask about food, fitness or recipes") or clicked
if prompt:
    st.session_state.chat.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    try:
        with st.chat_message("assistant"):
            reply = st.write_stream(ask_stream(st.session_state.chat))
        if reply.strip():
            st.session_state.chat.append({"role": "model", "text": reply})
        else:
            st.session_state.chat.pop()
            st.warning("The AI returned an empty answer. Try rephrasing your question.")
    except Exception as error:
        st.session_state.chat.pop()
        st.error(f"The assistant could not answer: {error}")

st.caption("AI advice is general guidance, not medical advice. Numbers are estimates.")