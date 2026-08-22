import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class RetrievalAgent:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        self.vectorizer = TfidfVectorizer(stop_words='english')
        self.documents = []
        self.tfidf_matrix = None
        self._load_corpus()

    def _load_corpus(self):
        policy_file = os.path.join(self.data_dir, "policies.txt")
        if not os.path.exists(policy_file):
            print(f"Warning: Knowledge base not found at {policy_file}")
            return
            
        with open(policy_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # Split by double newline to get policy chunks
            self.documents = [chunk.strip() for chunk in content.split('\n\n') if len(chunk.strip()) > 20]
            
        if self.documents:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.documents)

    def retrieve(self, query: str, top_k: int = 1):
        if not self.documents or self.tfidf_matrix is None:
            return [], 0.0
            
        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        
        # Get top k indices
        top_indices = similarities.argsort()[-top_k:][::-1]
        
        results = []
        best_score = 0.0
        
        for idx in top_indices:
            score = float(similarities[idx])
            if score > best_score:
                best_score = score
            if score > 0.05:  # Minimum threshold to even return
                results.append(self.documents[idx])
                
        return results, best_score
