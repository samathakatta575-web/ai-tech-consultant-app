# Task 2: Build Search Index
import json
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer

print("Loading articles...")
with open("data/articles.json") as f:
    articles = json.load(f)

print(f"Total: {len(articles)} articles")

texts = []
for a in articles:
    texts.append(a['title'] + "\n" + a['text'])

print("Building TF-IDF index...")
vectorizer = TfidfVectorizer(max_features=20000, stop_words='english')
tfidf_matrix = vectorizer.fit_transform(texts)

with open("data/index.pkl", "wb") as f:
    pickle.dump((vectorizer, tfidf_matrix), f)

print("DONE! Index saved to data/index.pkl")
print(f"Sample title: {articles[0]['title']}")