import streamlit as st
import fitz
import os
from dotenv import load_dotenv

load_dotenv()

def read_pdf(uploaded_file):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def chunk_text(text, chunk_size=500):
    words = text.split()
    chunks = []
    current_chunk = []
    current_size = 0
    for word in words:
        current_chunk.append(word)
        current_size += 1
        if current_size >= chunk_size:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            current_size = 0
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks

def find_relevant_chunks(chunks, question, num_chunks=3):
    question_words = set(question.lower().split())
    scored = []
    for chunk in chunks:
        chunk_words = set(chunk.lower().split())
        score = len(question_words.intersection(chunk_words))
        scored.append((score, chunk))
    scored.sort(reverse=True)
    return [chunk for _, chunk in scored[:num_chunks]]

def ask_claude(context, question, chat_history):
    return f"Mock answer for: {question}. Context found: {context[:200]}"

st.title("AI PDF Chatbot")
st.write("Upload a PDF and ask it anything!")

uploaded_file = st.file_uploader("Upload your PDF", type="pdf")

if uploaded_file:
    if "chunks" not in st.session_state:
        with st.spinner("Reading PDF..."):
            text = read_pdf(uploaded_file)
            st.session_state.chunks = chunk_text(text)
            st.session_state.chat_history = []
            st.success(f"PDF loaded! ({len(st.session_state.chunks)} chunks)")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    question = st.chat_input("Ask anything about your PDF...")

    if question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                relevant = find_relevant_chunks(
                    st.session_state.chunks, question
                )
                context = "\n\n".join(relevant)
                answer = ask_claude(
                    context, question,
                    st.session_state.chat_history
                )
                st.write(answer)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })