"""
Multi-Modal Query Interface
Supports CSV/Excel uploads, chart generation, and file-based queries
"""
import pandas as pd
import sqlite3
import os
from typing import Dict, List
import plotly.express as px
import plotly.graph_objects as go

class MultiModalInterface:
    def __init__(self, upload_dir='uploads'):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
        self.temp_tables = {}
    
    def process_uploaded_file(self, file_path: str, file_name: str) -> Dict:
        """
        Process uploaded CSV/Excel file
        Returns info about the loaded data
        """
        try:
            # Determine file type
            if file_name.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file_path)
            else:
                return {'success': False, 'error': 'Unsupported file type'}
            
            # Generate table name from filename
            table_name = os.path.splitext(file_name)[0].replace(' ', '_').replace('-', '_')
            table_name = ''.join(c for c in table_name if c.isalnum() or c == '_')
            table_name = table_name.upper()
            
            # Store in temp database
            temp_db_path = os.path.join(self.upload_dir, f'{table_name}.db')
            conn = sqlite3.connect(temp_db_path)
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            conn.close()
            
            # Store metadata
            self.temp_tables[table_name] = {
                'db_path': temp_db_path,
                'df': df,
                'columns': df.columns.tolist(),
                'row_count': len(df),
                'dtypes': df.dtypes.to_dict()
            }
            
            return {
                'success': True,
                'table_name': table_name,
                'columns': df.columns.tolist(),
                'row_count': len(df),
                'preview': df.head(5).to_dict('records'),
                'db_path': temp_db_path
            }
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def generate_visualization(self, results: List[tuple], 
                              columns: List[str], 
                              chart_type: str = 'auto') -> Dict:
        """
        Generate visualizations from query results
        """
        if not results or len(results) == 0:
            return {'success': False, 'error': 'No data to visualize'}
        
        try:
            # Convert results to DataFrame
            df = pd.DataFrame(results, columns=columns if columns else None)
            
            # Auto-detect best chart type if not specified
            if chart_type == 'auto':
                chart_type = self._detect_chart_type(df)
            
            # Generate chart
            fig = self._create_chart(df, chart_type)
            
            return {
                'success': True,
                'chart_type': chart_type,
                'figure': fig
            }
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _detect_chart_type(self, df: pd.DataFrame) -> str:
        """Auto-detect appropriate chart type"""
        num_cols = len(df.columns)
        num_rows = len(df)
        
        # Get numeric and categorical columns
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        # Decision logic
        if num_cols == 1:
            if df.iloc[:, 0].dtype in ['int64', 'float64']:
                return 'histogram'
            else:
                return 'bar'
        
        elif num_cols == 2:
            if len(numeric_cols) == 1 and len(categorical_cols) == 1:
                return 'bar'  # Category vs Number
            elif len(numeric_cols) == 2:
                return 'scatter'  # Number vs Number
            else:
                return 'bar'
        
        elif num_cols >= 3:
            if len(numeric_cols) >= 2:
                return 'scatter'  # Multi-dimensional
            else:
                return 'bar'
        
        return 'table'  # Fallback
    
    def _create_chart(self, df: pd.DataFrame, chart_type: str):
        """Create specific chart type"""
        
        if chart_type == 'bar':
            # Bar chart - first column as x, second as y
            if len(df.columns) >= 2:
                fig = px.bar(df, x=df.columns[0], y=df.columns[1],
                           title=f'{df.columns[1]} by {df.columns[0]}')
            else:
                fig = px.bar(df, x=df.columns[0],
                           title=f'Distribution of {df.columns[0]}')
        
        elif chart_type == 'line':
            fig = px.line(df, x=df.columns[0], y=df.columns[1:],
                         title='Line Chart')
        
        elif chart_type == 'scatter':
            if len(df.columns) >= 2:
                color_col = df.columns[2] if len(df.columns) >= 3 else None
                fig = px.scatter(df, x=df.columns[0], y=df.columns[1],
                               color=color_col,
                               title='Scatter Plot')
            else:
                fig = px.scatter(df, y=df.columns[0], title='Scatter Plot')
        
        elif chart_type == 'pie':
            if len(df.columns) >= 2:
                fig = px.pie(df, names=df.columns[0], values=df.columns[1],
                           title='Pie Chart')
            else:
                value_counts = df.iloc[:, 0].value_counts()
                fig = px.pie(values=value_counts.values, names=value_counts.index,
                           title='Distribution')
        
        elif chart_type == 'histogram':
            fig = px.histogram(df, x=df.columns[0],
                             title=f'Distribution of {df.columns[0]}')
        
        elif chart_type == 'box':
            numeric_cols = df.select_dtypes(include=['number']).columns
            fig = px.box(df, y=numeric_cols.tolist(),
                        title='Box Plot')
        
        else:  # table
            fig = go.Figure(data=[go.Table(
                header=dict(values=list(df.columns),
                          fill_color='paleturquoise',
                          align='left'),
                cells=dict(values=[df[col] for col in df.columns],
                          fill_color='lavender',
                          align='left'))
            ])
            fig.update_layout(title='Query Results')
        
        # Update layout
        fig.update_layout(
            template='plotly_white',
            height=500,
            showlegend=True
        )
        
        return fig
    
    def suggest_visualizations(self, results: List[tuple], 
                              columns: List[str]) -> List[str]:
        """Suggest appropriate visualization types"""
        if not results:
            return []
        
        df = pd.DataFrame(results, columns=columns if columns else None)
        suggestions = []
        
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        # Suggest based on data
        if len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
            suggestions.extend(['bar', 'box'])
        
        if len(numeric_cols) >= 2:
            suggestions.extend(['scatter', 'line'])
        
        if len(categorical_cols) >= 1 and len(numeric_cols) >= 1:
            suggestions.append('pie')
        
        if len(numeric_cols) >= 1:
            suggestions.append('histogram')
        
        # Always offer table
        suggestions.append('table')
        
        return list(set(suggestions))  # Remove duplicates
    
    def export_results(self, results: List[tuple], columns: List[str],
                      format: str = 'csv') -> str:
        """
        Export query results to file
        Returns file path
        """
        df = pd.DataFrame(results, columns=columns if columns else None)
        
        timestamp = pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')
        filename = f'export_{timestamp}.{format}'
        filepath = os.path.join(self.upload_dir, filename)
        
        if format == 'csv':
            df.to_csv(filepath, index=False)
        elif format == 'excel':
            df.to_excel(filepath, index=False)
        elif format == 'json':
            df.to_json(filepath, orient='records', indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        return filepath
    
    def get_data_summary(self, results: List[tuple], 
                        columns: List[str]) -> Dict:
        """Generate statistical summary of results"""
        if not results:
            return {'error': 'No data'}
        
        df = pd.DataFrame(results, columns=columns if columns else None)
        
        summary = {
            'row_count': len(df),
            'column_count': len(df.columns),
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.astype(str).to_dict(),
            'missing_values': df.isnull().sum().to_dict(),
        }
        
        # Add statistics for numeric columns
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary['numeric_stats'] = df[numeric_cols].describe().to_dict()
        
        # Add value counts for categorical columns (if not too many unique values)
        categorical_cols = df.select_dtypes(include=['object']).columns
        summary['categorical_info'] = {}
        for col in categorical_cols:
            unique_count = df[col].nunique()
            if unique_count <= 20:  # Only for columns with few unique values
                summary['categorical_info'][col] = {
                    'unique_count': unique_count,
                    'top_values': df[col].value_counts().head(5).to_dict()
                }
        
        return summary
    
    def create_comparison_chart(self, queries_results: List[Dict]) -> Dict:
        """
        Create comparison chart for multiple query results
        """
        if len(queries_results) < 2:
            return {'success': False, 'error': 'Need at least 2 queries to compare'}
        
        try:
            # Create comparison visualization
            fig = go.Figure()
            
            for i, query_result in enumerate(queries_results):
                name = query_result.get('name', f'Query {i+1}')
                results = query_result.get('results', [])
                
                if results:
                    # Assume first column is label, second is value
                    df = pd.DataFrame(results)
                    if len(df.columns) >= 2:
                        fig.add_trace(go.Bar(
                            name=name,
                            x=df.iloc[:, 0],
                            y=df.iloc[:, 1]
                        ))
            
            fig.update_layout(
                title='Query Results Comparison',
                barmode='group',
                template='plotly_white'
            )
            
            return {'success': True, 'figure': fig}
        
        except Exception as e:
            return {'success': False, 'error': str(e)}
