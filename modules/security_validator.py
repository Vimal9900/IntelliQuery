"""
SQL Security and Validation Module
Detects SQL injection, validates queries, and ensures safe execution
"""
import re
from typing import Dict, List, Tuple

class SQLValidator:
    def __init__(self):
        # Dangerous SQL keywords/patterns
        self.dangerous_keywords = [
            'DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE', 'INSERT',
            'UPDATE', 'GRANT', 'REVOKE', 'EXEC', 'EXECUTE',
            'SCRIPT', 'SHUTDOWN', 'xp_', 'sp_'
        ]
        
        # SQL injection patterns
        self.injection_patterns = [
            r"(\bOR\b\s+\d+\s*=\s*\d+)",  # OR 1=1
            r"(\bAND\b\s+\d+\s*=\s*\d+)",  # AND 1=1
            r"(--\s*$)",  # SQL comments at end
            r"(/\*.*?\*/)",  # Block comments
            r"(;\s*DROP)",  # Multiple statements with DROP
            r"(;\s*DELETE)",  # Multiple statements with DELETE
            r"(\bUNION\b.*\bSELECT\b)",  # UNION injection
            r"(\'.*\bOR\b.*\')",  # Quote-based OR injection
            r"(\".*\bOR\b.*\")",  # Double quote-based OR injection
        ]
        
        # Allowed read-only keywords
        self.allowed_keywords = [
            'SELECT', 'FROM', 'WHERE', 'JOIN', 'LEFT', 'RIGHT', 
            'INNER', 'OUTER', 'ON', 'GROUP', 'BY', 'HAVING',
            'ORDER', 'LIMIT', 'OFFSET', 'AS', 'DISTINCT',
            'COUNT', 'SUM', 'AVG', 'MAX', 'MIN', 'LIKE', 'IN',
            'BETWEEN', 'AND', 'OR', 'NOT', 'IS', 'NULL', 'ASC', 'DESC'
        ]
    
    def validate_query(self, sql: str) -> Dict[str, any]:
        """
        Comprehensive query validation
        Returns dict with validation results
        """
        results = {
            'is_valid': True,
            'is_safe': True,
            'errors': [],
            'warnings': [],
            'risk_level': 'LOW'
        }
        
        # Basic syntax check
        if not sql or not sql.strip():
            results['is_valid'] = False
            results['errors'].append("Empty query")
            return results
        
        # Remove extra whitespace
        sql_clean = ' '.join(sql.split())
        sql_upper = sql_clean.upper()
        
        # Check for dangerous keywords
        dangerous_found = []
        for keyword in self.dangerous_keywords:
            if re.search(rf'\b{keyword}\b', sql_upper):
                dangerous_found.append(keyword)
        
        if dangerous_found:
            results['is_safe'] = False
            results['is_valid'] = False
            results['risk_level'] = 'CRITICAL'
            results['errors'].append(f"Dangerous keywords detected: {', '.join(dangerous_found)}")
            results['errors'].append("Only SELECT queries are allowed")
            return results
        
        # Check for SQL injection patterns
        injections_found = []
        for pattern in self.injection_patterns:
            if re.search(pattern, sql, re.IGNORECASE):
                injections_found.append(pattern)
        
        if injections_found:
            results['is_safe'] = False
            results['risk_level'] = 'HIGH'
            results['warnings'].append("Potential SQL injection pattern detected")
        
        # Check if it's a SELECT query
        if not sql_upper.strip().startswith('SELECT'):
            results['is_valid'] = False
            results['errors'].append("Query must start with SELECT")
            return results
        
        # Check for multiple statements (semicolon not at end)
        semicolons = sql.count(';')
        if semicolons > 1 or (semicolons == 1 and not sql.rstrip().endswith(';')):
            results['is_safe'] = False
            results['risk_level'] = 'HIGH'
            results['warnings'].append("Multiple SQL statements detected - only single queries allowed")
        
        # Check for basic syntax issues
        syntax_checks = self._check_syntax(sql_clean)
        if syntax_checks:
            results['warnings'].extend(syntax_checks)
        
        # Performance warnings
        perf_warnings = self._check_performance(sql_upper)
        if perf_warnings:
            results['warnings'].extend(perf_warnings)
        
        # Calculate final risk level
        if results['errors']:
            results['is_valid'] = False
            results['is_safe'] = False
        
        if not results['is_safe']:
            if not results['errors']:
                results['errors'].append("Query failed security validation")
        
        return results
    
    def _check_syntax(self, sql: str) -> List[str]:
        """Check for basic syntax issues"""
        warnings = []
        sql_upper = sql.upper()
        
        # Check parentheses balance
        if sql.count('(') != sql.count(')'):
            warnings.append("Unbalanced parentheses")
        
        # Check quotes balance
        single_quotes = sql.count("'")
        if single_quotes % 2 != 0:
            warnings.append("Unbalanced single quotes")
        
        # Check for SELECT without FROM (except for literals)
        if 'SELECT' in sql_upper and 'FROM' not in sql_upper:
            if not re.search(r'SELECT\s+\d+', sql_upper):  # Allow SELECT 1, etc.
                warnings.append("SELECT without FROM clause")
        
        return warnings
    
    def _check_performance(self, sql_upper: str) -> List[str]:
        """Check for performance issues"""
        warnings = []
        
        # Check for SELECT * on large tables
        if 'SELECT *' in sql_upper:
            warnings.append("Consider specifying columns instead of SELECT *")
        
        # Check for missing LIMIT on SELECT
        if 'SELECT' in sql_upper and 'LIMIT' not in sql_upper:
            warnings.append("Consider adding LIMIT clause to prevent large result sets")
        
        # Check for LIKE patterns starting with %
        if re.search(r"LIKE\s+['\"]%", sql_upper):
            warnings.append("LIKE pattern starting with % can be slow")
        
        return warnings
    
    def sanitize_query(self, sql: str) -> str:
        """
        Sanitize query by removing dangerous patterns
        """
        # Remove SQL comments
        sql = re.sub(r'--.*$', '', sql, flags=re.MULTILINE)
        sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)
        
        # Remove multiple semicolons
        sql = re.sub(r';+', ';', sql)
        
        # Trim whitespace
        sql = sql.strip()
        
        # Remove trailing semicolon if present
        if sql.endswith(';'):
            sql = sql[:-1].strip()
        
        return sql
    
    def validate_table_name(self, table_name: str, allowed_tables: List[str]) -> bool:
        """Check if table name is in allowed list"""
        return table_name.upper() in [t.upper() for t in allowed_tables]
    
    def extract_tables_from_query(self, sql: str) -> List[str]:
        """Extract table names from SQL query"""
        sql_upper = sql.upper()
        tables = []
        
        # Match FROM clause
        from_pattern = r'\bFROM\s+(\w+)'
        from_matches = re.findall(from_pattern, sql_upper, re.IGNORECASE)
        tables.extend(from_matches)
        
        # Match JOIN clauses
        join_pattern = r'\bJOIN\s+(\w+)'
        join_matches = re.findall(join_pattern, sql_upper, re.IGNORECASE)
        tables.extend(join_matches)
        
        return list(set(tables))  # Remove duplicates
    
    def validate_against_schema(self, sql: str, schema: Dict) -> Dict:
        """
        Validate query against database schema
        """
        results = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Extract tables from query
        tables = self.extract_tables_from_query(sql)
        
        # Check if tables exist in schema
        allowed_tables = []
        for db_info in schema.values():
            allowed_tables.extend(db_info.get('tables', []))
        
        for table in tables:
            if not self.validate_table_name(table, allowed_tables):
                results['is_valid'] = False
                results['errors'].append(f"Table '{table}' not found in schema")
        
        return results
    
    def get_safe_execution_wrapper(self, sql: str) -> str:
        """
        Wrap query with safety measures (like LIMIT if missing)
        """
        sql_upper = sql.upper().strip()
        
        # Add LIMIT if not present (safety measure)
        if 'LIMIT' not in sql_upper:
            if sql.rstrip().endswith(';'):
                sql = sql.rstrip()[:-1]
            sql = f"{sql} LIMIT 1000"
        
        return sql
    
    def generate_security_report(self, sql: str) -> str:
        """Generate formatted security report"""
        validation = self.validate_query(sql)
        
        report = "Security Validation Report\n"
        report += "=" * 50 + "\n\n"
        report += f"Query: {sql[:100]}{'...' if len(sql) > 100 else ''}\n\n"
        report += f"Risk Level: {validation['risk_level']}\n"
        report += f"Is Valid: {'✅ Yes' if validation['is_valid'] else '❌ No'}\n"
        report += f"Is Safe: {'✅ Yes' if validation['is_safe'] else '❌ No'}\n\n"
        
        if validation['errors']:
            report += "❌ Errors:\n"
            for error in validation['errors']:
                report += f"  - {error}\n"
            report += "\n"
        
        if validation['warnings']:
            report += "⚠️  Warnings:\n"
            for warning in validation['warnings']:
                report += f"  - {warning}\n"
            report += "\n"
        
        if validation['is_valid'] and validation['is_safe']:
            report += "✅ Query passed all security checks!\n"
        
        return report
