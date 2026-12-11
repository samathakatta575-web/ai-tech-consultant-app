# Task 3: AI Tech Consultant Chatbot
import json
import pickle
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="AI Tech Consultant", page_icon="🤖")
st.title("🤖 AI Tech Consultant")
st.write("Brilliant Directories Help Center nundi 1019 articles tho train ayyindi. Emi adagali anukuntunnav?")

@st.cache_resource
def load_data():
    with open("data/articles.json") as f:
        articles = json.load(f)
    with open("data/index.pkl", "rb") as f:
        vectorizer, matrix = pickle.load(f)
    return articles, vectorizer, matrix

articles, vectorizer, matrix = load_data()

query = st.text_input("Nee question ikkada type chey:", placeholder="Ex: How to add a member?")

if query:
    q_vec = vectorizer.transform([query])
    scores = cosine_similarity(q_vec, matrix).flatten()
    top_idx = scores.argsort()[-3:][::-1]
    st.subheader("Top 3 Relevant Articles:")
    for i in top_idx:
        a = articles[i]
        st.markdown(f"### {a['title']}")
        st.write(f"**Score:** {scores[i]:.2f} | [Open Original Article]({a['url']})")
        st.write(a['text'][:800] + "...")
        st.divider()