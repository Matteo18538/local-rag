"""Web-Oberfläche: streamlit run app.py"""

import streamlit as st

from config import SETTINGS
from rag import RagPipeline

st.set_page_config(page_title="Lokales RAG", page_icon="📚")


@st.cache_resource
def get_pipeline() -> RagPipeline:
    return RagPipeline()


rag = get_pipeline()

if problems := rag.check():
    st.error("**Die Anwendung kann nicht starten:**\n\n" + "\n".join(f"- {p}" for p in problems))
    st.button("Erneut prüfen")
    st.stop()

with st.sidebar:
    st.header("Einstellungen")
    models = rag.available_models() or [SETTINGS.chat_model]
    default = models.index(SETTINGS.chat_model) if SETTINGS.chat_model in models else 0
    model = st.selectbox("Sprachmodell", models, index=default)
    top_k = st.slider("Anzahl Auszüge (top-k)", 1, 10, SETTINGS.top_k)
    st.caption(f"Embeddings: `{SETTINGS.embed_model}` · Chunks im Index: {rag.store.count()}")
    if st.button("Dokumente neu einlesen"):
        with st.spinner("Lese ein und berechne Embeddings …"):
            info = rag.ingest()
        st.success(f"{info['dateien']} Dateien, {info['chunks']} Chunks ({info['sekunden']} s)")
    if st.button("Verlauf leeren"):
        st.session_state.messages = []

st.title("📚 Fragen an eigene Dokumente")
st.caption("Läuft vollständig lokal mit Ollama – keine Daten verlassen den Rechner.")

st.session_state.setdefault("messages", [])
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("Frage zu den Dokumenten …"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        hits = rag.retrieve(question, top_k)
        if not hits:
            text = "Der Index ist leer. Lege Dateien in `data/docs` ab und klicke auf *Dokumente neu einlesen*."
            st.markdown(text)
        else:
            stats: dict = {}
            text = st.write_stream(rag.stream(question, hits, model=model, stats=stats))
            st.caption(f"{model} · {stats.get('tokens_per_s', '?')} Tokens/s")
            with st.expander("Verwendete Quellen"):
                for i, h in enumerate(hits, start=1):
                    st.markdown(f"**[{i}] {h.label}** · Distanz {h.distance:.3f}")
                    st.text(h.text)
    st.session_state.messages.append({"role": "assistant", "content": text})
