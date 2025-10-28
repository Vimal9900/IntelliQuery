"""
Query Optimization and Explanation Module
Provides EXPLAIN analysis, natural language explanations, and optimization suggestions
"""
import sqlite3
import google.generativeai as genai
from typing import Dict, List, Tuple

class QueryOptimizer:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    def analyze_query(self, sql: str, db_path: str) -> Dict:
        """
        Analyze query performance using EXPLAIN QUERY PLAN
        """
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Get query plan
            cursor.execute(f"EXPLAIN QUERY PLAN {sql}")
            query_plan = cursor.fetchall()
            
            # Format query plan
            plan_text = "Query Execution Plan:\n"
            for row in query_plan:
                plan_text += f"  {' | '.join(map(str, row))}\n"
            
            conn.close()
            
            # Analyze complexity
            complexity = self._assess_complexity(sql, query_plan)
            
            return {
                'query_plan': query_plan,
                'plan_text': plan_text,
                'complexity': complexity,
                'has_index_scan': any('INDEX' in str(row).upper() for row in query_plan),
                'has_table_scan': any('SCAN TABLE' in str(row).upper() for row in query_plan)
            }
        except Exception as e:
            return {
                'error': str(e),
                'query_plan': [],
                'plan_text': f"Error analyzing query: {str(e)}",
                'complexity': 'Unknown'
            }
    
    def _assess_complexity(self, sql: str, query_plan: List) -> str:
        """Assess query complexity"""
        sql_upper = sql.upper()
        
        # Check for complex operations
        has_join = 'JOIN' in sql_upper
        has_subquery = 'SELECT' in sql_upper[sql_upper.find('SELECT') + 6:]
        has_aggregation = any(agg in sql_upper for agg in ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN'])
        has_groupby = 'GROUP BY' in sql_upper
        has_orderby = 'ORDER BY' in sql_upper
        
        complexity_score = 0
        if has_join:
            complexity_score += 2
        if has_subquery:
            complexity_score += 3
        if has_aggregation:
            complexity_score += 1
        if has_groupby:
            complexity_score += 1
        if has_orderby:
            complexity_score += 1
        
        if complexity_score == 0:
            return "Simple (Basic SELECT)"
        elif complexity_score <= 2:
            return "Low (Simple filtering/sorting)"
        elif complexity_score <= 4:
            return "Medium (Aggregations or single join)"
        else:
            return "High (Complex joins/subqueries)"
    
    def explain_query_natural_language(self, sql: str, db_name: str) -> str:
        """
        Generate natural language explanation of SQL query using Gemini
        """
        prompt = f"""Explain this SQL query in simple, natural language that a non-technical person can understand.

Database: {db_name}
SQL Query:
{sql}

Provide a clear, concise explanation of:
1. What data the query retrieves
2. Any filtering or conditions applied
3. How the data is organized or sorted
4. What business question it answers

Keep it brief and avoid technical jargon."""

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Unable to generate explanation: {str(e)}"
    
    def suggest_optimizations(self, sql: str, analysis: Dict, db_path: str) -> List[str]:
        """
        Suggest query optimizations based on analysis
        """
        suggestions = []
        
        # Check for table scans
        if analysis.get('has_table_scan', False) and not analysis.get('has_index_scan', False):
            suggestions.append("⚠️ Full table scan detected. Consider adding indexes on frequently queried columns.")
        
        # Check for SELECT *
        if 'SELECT *' in sql.upper():
            suggestions.append("💡 Avoid SELECT *. Specify only the columns you need to reduce data transfer.")
        
        # Check for missing WHERE clause
        if 'WHERE' not in sql.upper() and 'SELECT' in sql.upper():
            if not any(kw in sql.upper() for kw in ['COUNT(*)', 'SUM', 'AVG', 'LIMIT']):
                suggestions.append("💡 Consider adding WHERE clause to filter data and improve performance.")
        
        # Check for LIKE patterns
        if 'LIKE' in sql.upper():
            suggestions.append("💡 LIKE queries can be slow. If searching exact matches, use = instead.")
        
        # Get AI-powered suggestions
        ai_suggestions = self._get_ai_optimizations(sql, analysis)
        if ai_suggestions:
            suggestions.extend(ai_suggestions)
        
        if not suggestions:
            suggestions.append("✅ Query looks well-optimized!")
        
        return suggestions
    
    def _get_ai_optimizations(self, sql: str, analysis: Dict) -> List[str]:
        """Get optimization suggestions from Gemini"""
        prompt = f"""Analyze this SQL query and provide 1-2 specific optimization suggestions.

SQL Query:
{sql}

Query Complexity: {analysis.get('complexity', 'Unknown')}
Has Index Scan: {analysis.get('has_index_scan', False)}
Has Table Scan: {analysis.get('has_table_scan', False)}

Provide practical, actionable suggestions. Keep each suggestion to one line.
Format each suggestion starting with an emoji (💡, ⚠️, or ✅).
If query is already optimal, say "✅ Query is well-optimized"."""

        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            # Split by lines and filter non-empty
            suggestions = [s.strip() for s in text.split('\n') if s.strip()]
            return suggestions[:2]  # Max 2 AI suggestions
        except Exception as e:
            return []
    
    def get_optimization_report(self, sql: str, db_path: str, db_name: str) -> Dict:
        """
        Generate complete optimization report
        """
        # Analyze query
        analysis = self.analyze_query(sql, db_path)
        
        # Get natural language explanation
        explanation = self.explain_query_natural_language(sql, db_name)
        
        # Get optimization suggestions
        suggestions = self.suggest_optimizations(sql, analysis, db_path)
        
        return {
            'sql': sql,
            'database': db_name,
            'explanation': explanation,
            'complexity': analysis.get('complexity', 'Unknown'),
            'query_plan': analysis.get('plan_text', ''),
            'suggestions': suggestions,
            'performance_score': self._calculate_performance_score(analysis, sql)
        }
    
    def _calculate_performance_score(self, analysis: Dict, sql: str) -> str:
        """Calculate performance score (A-F)"""
        score = 100
        
        # Penalties
        if analysis.get('has_table_scan', False):
            score -= 20
        if 'SELECT *' in sql.upper():
            score -= 10
        if analysis.get('complexity') == 'High':
            score -= 15
        if analysis.get('complexity') == 'Medium':
            score -= 5
        
        # Bonuses
        if analysis.get('has_index_scan', False):
            score += 10
        if 'LIMIT' in sql.upper():
            score += 5
        
        score = max(0, min(100, score))
        
        if score >= 90:
            return "A (Excellent)"
        elif score >= 80:
            return "B (Good)"
        elif score >= 70:
            return "C (Average)"
        elif score >= 60:
            return "D (Below Average)"
        else:
            return "F (Needs Improvement)"
    
    def compare_queries(self, queries: List[Tuple[str, str]], db_path: str) -> str:
        """
        Compare multiple query approaches
        Returns formatted comparison report
        """
        if len(queries) < 2:
            return "Need at least 2 queries to compare"
        
        report = "Query Comparison Report\n" + "="*50 + "\n\n"
        
        for i, (desc, sql) in enumerate(queries, 1):
            analysis = self.analyze_query(sql, db_path)
            report += f"Query {i}: {desc}\n"
            report += f"Complexity: {analysis.get('complexity', 'Unknown')}\n"
            report += f"Performance Score: {self._calculate_performance_score(analysis, sql)}\n"
            report += "-"*50 + "\n\n"
        
        return report
