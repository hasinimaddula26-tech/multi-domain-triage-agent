import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class Retriever:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        # Cache for loaded documents per product area
        self.corpus_cache = {}
        self.vectorizer_cache = {}
        self.tfidf_matrix_cache = {}

    def _load_corpus(self, product_area):
        if product_area in self.corpus_cache:
            return self.corpus_cache[product_area]
        
        area_dir = os.path.join(self.data_dir, product_area)
        corpus = []
        if os.path.exists(area_dir):
            for file_name in os.listdir(area_dir):
                if file_name.endswith('.txt'):
                    with open(os.path.join(area_dir, file_name), 'r', encoding='utf-8') as f:
                        # Split by newline for simple chunking
                        text = f.read()
                        chunks = [chunk.strip() for chunk in text.split('\n') if len(chunk.strip()) > 10]
                        corpus.extend(chunks)
        
        self.corpus_cache[product_area] = corpus
        if corpus:
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform(corpus)
            self.vectorizer_cache[product_area] = vectorizer
            self.tfidf_matrix_cache[product_area] = tfidf_matrix
            
        return corpus

    def retrieve(self, query, product_area, top_k=1):
        """
        Retrieves the top_k most similar document chunks for the given query.
        Returns a tuple of (list of chunks, highest confidence score).
        """
        if not product_area:
            return [], 0.0

        corpus = self._load_corpus(product_area)
        if not corpus:
            return [], 0.0

        vectorizer = self.vectorizer_cache.get(product_area)
        tfidf_matrix = self.tfidf_matrix_cache.get(product_area)
        
        if not vectorizer or tfidf_matrix is None:
            return [], 0.0

        query_vec = vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, tfidf_matrix).flatten()
        
        if len(similarities) == 0:
            return [], 0.0
            
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        top_chunks = [corpus[i] for i in top_indices if similarities[i] > 0]
        top_score = similarities[top_indices[0]] if len(top_chunks) > 0 else 0.0
        
        return top_chunks, top_score
