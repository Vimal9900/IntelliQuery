"""
Agent-Based SQL System
Intelligent agent that can decompose complex queries, self-correct, and iterate
"""
import google.generativeai as genai
import sqlite3
from typing import Dict, List, Tuple
import re

class SQLAgent:
    def __init__(self, validator, optimizer):
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.validator = validator
        self.optimizer = optimizer
        self.max_iterations = 3
        self.conversation_history = []
    
    def analyze_question_complexity(self, question: str) -> Dict:
        """Analyze if question needs decomposition"""
        prompt = f"""Analyze this question and determine if it needs to be broken down into sub-queries.

Question: {question}

Respond in JSON format:
{{
    "is_complex": true/false,
    "requires_multiple_queries": true/false,
    "sub_questions": ["sub-question 1", "sub-question 2", ...],
    "reasoning": "explanation"
}}

A question is complex if it requires:
- Multiple aggregations
- Data from multiple unrelated queries
- Step-by-step analysis
- Intermediate calculations"""

        try:
            response = self.model.generate_content(prompt)
            # Extract JSON from response
            text = response.text.strip()
            # Try to parse JSON-like structure
            if "is_complex" in text.lower():
                is_complex = "true" in text.lower().split("is_complex")[1].split(",")[0]
                return {"is_complex": is_complex, "raw": text}
            return {"is_complex": False, "raw": text}
        except Exception as e:
            return {"is_complex": False, "error": str(e)}
    
    def generate_query_with_reflection(self, question: str, schema_context: str,
                                      previous_attempts: List[Dict] = None) -> str:
        """Generate query with reflection on previous attempts"""
        
        # Build context from previous attempts
        reflection_context = ""
        if previous_attempts:
            reflection_context = "\nPrevious Attempts:\n"
            for i, attempt in enumerate(previous_attempts, 1):
                reflection_context += f"\nAttempt {i}:\n"
                reflection_context += f"SQL: {attempt['sql']}\n"
                if attempt.get('error'):
                    reflection_context += f"Error: {attempt['error']}\n"
                if attempt.get('validation_issues'):
                    reflection_context += f"Issues: {', '.join(attempt['validation_issues'])}\n"
        
        prompt = f"""You are an expert SQL agent. Generate a correct SQL query.

{schema_context}

{reflection_context}

User Question: {question}

Instructions:
1. Learn from any previous errors
2. Generate syntactically correct SQL
3. Use appropriate JOINs if needed
4. Return ONLY the SQL query, no explanations or markdown
5. Ensure the query directly answers the question

SQL Query:"""

        try:
            response = self.model.generate_content(prompt)
            sql = response.text.strip()
            # Clean up the response
            sql = self._clean_sql_response(sql)
            return sql
        except Exception as e:
            return f"-- Error generating query: {str(e)}"
    
    def _clean_sql_response(self, sql: str) -> str:
        """Clean SQL response from LLM"""
        # Remove markdown code blocks
        sql = re.sub(r'```sql\s*', '', sql)
        sql = re.sub(r'```\s*', '', sql)
        
        # Remove "sql" or "SQL" prefix
        sql = re.sub(r'^(sql|SQL)\s*', '', sql)
        
        # Remove explanatory text before SELECT
        lines = sql.split('\n')
        sql_lines = []
        started = False
        for line in lines:
            if 'SELECT' in line.upper():
                started = True
            if started:
                sql_lines.append(line)
        
        if sql_lines:
            sql = '\n'.join(sql_lines)
        
        return sql.strip()
    
    def execute_with_retry(self, question: str, schema_context: str, 
                          db_path: str) -> Dict:
        """
        Execute query with automatic retry and self-correction
        """
        attempts = []
        
        for iteration in range(self.max_iterations):
            # Generate query (with reflection if not first attempt)
            sql = self.generate_query_with_reflection(
                question, 
                schema_context, 
                attempts if iteration > 0 else None
            )
            
            # Validate query
            validation = self.validator.validate_query(sql)
            
            attempt = {
                'iteration': iteration + 1,
                'sql': sql,
                'validation': validation
            }
            
            if not validation['is_valid'] or not validation['is_safe']:
                attempt['error'] = 'Validation failed'
                attempt['validation_issues'] = validation['errors'] + validation['warnings']
                attempts.append(attempt)
                continue
            
            # Try to execute
            try:
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                cursor.execute(sql)
                results = cursor.fetchall()
                conn.close()
                
                attempt['success'] = True
                attempt['results'] = results
                attempt['row_count'] = len(results)
                attempts.append(attempt)
                
                return {
                    'success': True,
                    'sql': sql,
                    'results': results,
                    'attempts': len(attempts),
                    'final_attempt': attempt
                }
            
            except sqlite3.Error as e:
                attempt['error'] = str(e)
                attempt['success'] = False
                attempts.append(attempt)
                continue
        
        # All attempts failed
        return {
            'success': False,
            'error': 'Max iterations reached without success',
            'attempts': len(attempts),
            'all_attempts': attempts
        }
    
    def decompose_and_execute(self, question: str, schema_context: str,
                             db_path: str) -> Dict:
        """
        Decompose complex questions and execute sub-queries
        """
        # Check if decomposition needed
        complexity = self.analyze_question_complexity(question)
        
        if not complexity.get('is_complex', False):
            # Simple question, execute directly
            return self.execute_with_retry(question, schema_context, db_path)
        
        # Extract sub-questions (simple parsing)
        sub_questions = self._extract_subquestions(complexity.get('raw', ''))
        
        if not sub_questions:
            # Fallback to direct execution
            return self.execute_with_retry(question, schema_context, db_path)
        
        # Execute sub-queries
        sub_results = []
        for i, sub_q in enumerate(sub_questions, 1):
            result = self.execute_with_retry(sub_q, schema_context, db_path)
            sub_results.append({
                'sub_question': sub_q,
                'result': result
            })
        
        # Synthesize final answer
        synthesis = self._synthesize_results(question, sub_results)
        
        return {
            'success': True,
            'is_complex': True,
            'sub_queries': sub_results,
            'synthesis': synthesis
        }
    
    def _extract_subquestions(self, text: str) -> List[str]:
        """Extract sub-questions from analysis"""
        # Simple extraction - look for quoted strings or numbered items
        questions = []
        
        # Try to find quoted strings
        quoted = re.findall(r'"([^"]*)"', text)
        questions.extend([q for q in quoted if '?' in q or 'how' in q.lower() or 'what' in q.lower()])
        
        # Try numbered items
        numbered = re.findall(r'\d+\.\s*([^\n]+)', text)
        questions.extend([q for q in numbered if len(q) > 10])
        
        return questions[:3]  # Max 3 sub-questions
    
    def _synthesize_results(self, original_question: str, 
                           sub_results: List[Dict]) -> str:
        """Synthesize results from sub-queries"""
        synthesis_prompt = f"""Original Question: {original_question}

Sub-query Results:
"""
        for i, sub in enumerate(sub_results, 1):
            synthesis_prompt += f"\n{i}. {sub['sub_question']}\n"
            if sub['result'].get('success'):
                synthesis_prompt += f"   Results: {sub['result'].get('results', [])[:3]}\n"
            else:
                synthesis_prompt += f"   Error: {sub['result'].get('error')}\n"
        
        synthesis_prompt += "\nProvide a concise natural language answer to the original question based on these results."
        
        try:
            response = self.model.generate_content(synthesis_prompt)
            return response.text
        except Exception as e:
            return f"Unable to synthesize results: {str(e)}"
    
    def explain_reasoning(self, question: str, sql: str, results: List) -> str:
        """Explain the agent's reasoning process"""
        prompt = f"""Explain your reasoning for this SQL query in a clear, step-by-step manner.

Question: {question}
SQL Query: {sql}
Result Count: {len(results)} rows

Explain:
1. How you interpreted the question
2. Why you chose this SQL approach
3. What the query does step-by-step
4. How the results answer the question

Keep it concise and educational."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Unable to generate explanation: {str(e)}"
    
    def interactive_refinement(self, question: str, sql: str, results: List,
                              feedback: str, schema_context: str, db_path: str) -> Dict:
        """
        Refine query based on user feedback
        """
        refinement_prompt = f"""The user is not satisfied with the query results. Refine the query based on feedback.

Original Question: {question}
Current SQL: {sql}
Current Results (first 3): {results[:3]}

User Feedback: {feedback}

{schema_context}

Generate an improved SQL query that addresses the user's feedback.
Return ONLY the SQL query."""

        try:
            response = self.model.generate_content(refinement_prompt)
            refined_sql = self._clean_sql_response(response.text)
            
            # Execute refined query
            return self.execute_with_retry(question, schema_context, db_path)
        except Exception as e:
            return {'success': False, 'error': str(e)}
