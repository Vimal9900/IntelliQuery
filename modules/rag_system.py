import os
import json
import pickle
from typing import List, Dict, Tuple
import google.generativeai as genai
from datetime import datetime

class RAGSystem:
    def __init__(self, db_info_path='databases'):
        self.db_info_path = db_info_path
        self.query_history = []
        self.query_embeddings = []
        self.history_file = 'cache/query_history.pkl'
        self.load_query_history()
        
    def get_embedding(self, text: str) -> List[float]:
        try:
            result = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type="retrieval_document"
            )
            return result['embedding']
        except Exception as e:
            print(f"Embedding error: {e}")
            return [0.0] * 768
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        if not vec1 or not vec2:
            return 0.0
        
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        return dot_product / (magnitude1 * magnitude2)
    
    def select_relevant_database(self, question: str, db_metadata: Dict) -> List[str]:
        question_embedding = self.get_embedding(question)
        
        db_scores = []
        for db_name, info in db_metadata.items():
            db_context = f"{info['description']} Tables: {', '.join(info['tables'])} "
            for table, columns in info['columns'].items():
                db_context += f"{table} columns: {', '.join(columns)} "
            
            db_embedding = self.get_embedding(db_context)
            similarity = self.cosine_similarity(question_embedding, db_embedding)
            db_scores.append((db_name, similarity, info))
        
        db_scores.sort(key=lambda x: x[1], reverse=True)
        
        relevant_dbs = [db_scores[0][0]]
        if len(db_scores) > 1 and db_scores[1][1] > 0.3:
            relevant_dbs.append(db_scores[1][0])
        
        return relevant_dbs
    
    def find_similar_queries(self, question: str, top_k: int = 3) -> List[Tuple[str, str, float]]:
        """
        Find similar past queries using vector similarity
        Returns list of (question, sql, similarity_score)
        """
        if not self.query_history:
            return []
        
        question_embedding = self.get_embedding(question)
        
        similarities = []
        for i, hist_embedding in enumerate(self.query_embeddings):
            similarity = self.cosine_similarity(question_embedding, hist_embedding)
            if similarity > 0.5:  # Only return if somewhat similar
                hist_entry = self.query_history[i]
                similarities.append((
                    hist_entry['question'],
                    hist_entry['sql'],
                    similarity
                ))
        
        # Sort by similarity and return top_k
        similarities.sort(key=lambda x: x[2], reverse=True)
        return similarities[:top_k]
    
    def add_to_history(self, question: str, sql: str, database: str, success: bool):
        """Add query to history with embedding"""
        embedding = self.get_embedding(question)
        
        entry = {
            'question': question,
            'sql': sql,
            'database': database,
            'success': success,
            'timestamp': datetime.now().isoformat()
        }
        
        self.query_history.append(entry)
        self.query_embeddings.append(embedding)
        
        # Save to file
        self.save_query_history()
    
    def save_query_history(self):
        """Save query history to file"""
        try:
            os.makedirs('cache', exist_ok=True)
            with open(self.history_file, 'wb') as f:
                pickle.dump({
                    'history': self.query_history,
                    'embeddings': self.query_embeddings
                }, f)
        except Exception as e:
            print(f"Error saving history: {e}")
    
    def load_query_history(self):
        """Load query history from file"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'rb') as f:
                    data = pickle.load(f)
                    self.query_history = data.get('history', [])
                    self.query_embeddings = data.get('embeddings', [])
                print(f"Loaded {len(self.query_history)} queries from history")
        except Exception as e:
            print(f"Error loading history: {e}")
            self.query_history = []
            self.query_embeddings = []
    
    def build_enhanced_prompt(self, question: str, db_metadata: Dict, 
                            relevant_dbs: List[str]) -> str:
        """
        Build enhanced prompt with RAG context
        """
        # Get similar queries
        similar_queries = self.find_similar_queries(question)
        
        # Build schema context
        schema_context = "Available Databases and Schemas:\n\n"
        for db_name in relevant_dbs:
            if db_name in db_metadata:
                info = db_metadata[db_name]
                schema_context += f"Database: {db_name}\n"
                schema_context += f"Description: {info['description']}\n"
                for table, columns in info['columns'].items():
                    schema_context += f"  Table: {table}\n"
                    schema_context += f"  Columns: {', '.join(columns)}\n"
                schema_context += "\n"
        
        # Build examples from similar queries
        examples = ""
        if similar_queries:
            examples = "Similar Past Queries (for reference):\n\n"
            for i, (past_q, past_sql, score) in enumerate(similar_queries, 1):
                examples += f"{i}. Question: {past_q}\n"
                examples += f"   SQL: {past_sql}\n"
                examples += f"   Similarity: {score:.2f}\n\n"
        
        prompt = f"""You are an expert SQL query generator.

{schema_context}

{examples}

Instructions:
1. Generate a SQL query to answer the user's question
2. Use ONLY the tables and columns mentioned above
3. Return ONLY the SQL query without any markdown, backticks, or explanations
4. Ensure the query is syntactically correct
5. Use appropriate JOINs if querying multiple tables

User Question: {question}

SQL Query:"""
        
        return prompt
    
    def get_query_statistics(self) -> Dict:
        """Get statistics about query history"""
        if not self.query_history:
            return {
                'total_queries': 0,
                'successful_queries': 0,
                'success_rate': 0.0,
                'databases_used': {}
            }
        
        total = len(self.query_history)
        successful = sum(1 for q in self.query_history if q['success'])
        
        db_usage = {}
        for q in self.query_history:
            db = q['database']
            db_usage[db] = db_usage.get(db, 0) + 1
        
        return {
            'total_queries': total,
            'successful_queries': successful,
            'success_rate': successful / total * 100,
            'databases_used': db_usage
        }
