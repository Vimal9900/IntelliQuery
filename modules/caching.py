"""
Query Caching and Streaming Module
Implements intelligent caching and streaming for large result sets
"""
import hashlib
import json
import os
import pickle
import time
from typing import Dict, List, Any
from datetime import datetime, timedelta

class QueryCache:
    def __init__(self, cache_dir='cache', ttl_seconds=3600):
        self.cache_dir = cache_dir
        self.ttl_seconds = ttl_seconds
        self.cache_index_file = os.path.join(cache_dir, 'cache_index.json')
        os.makedirs(cache_dir, exist_ok=True)
        self.cache_index = self._load_cache_index()
        self.hit_count = 0
        self.miss_count = 0
    
    def _generate_cache_key(self, sql: str, db_path: str) -> str:
        """Generate unique cache key from SQL and database"""
        cache_string = f"{sql}|{db_path}"
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _load_cache_index(self) -> Dict:
        """Load cache index from disk"""
        if os.path.exists(self.cache_index_file):
            try:
                with open(self.cache_index_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading cache index: {e}")
                return {}
        return {}
    
    def _save_cache_index(self):
        """Save cache index to disk"""
        try:
            with open(self.cache_index_file, 'w') as f:
                json.dump(self.cache_index, f, indent=2)
        except Exception as e:
            print(f"Error saving cache index: {e}")
    
    def get(self, sql: str, db_path: str) -> Dict:
        """
        Get cached query result if available and not expired
        """
        cache_key = self._generate_cache_key(sql, db_path)
        
        if cache_key not in self.cache_index:
            self.miss_count += 1
            return None
        
        entry = self.cache_index[cache_key]
        
        # Check if expired
        cached_time = datetime.fromisoformat(entry['timestamp'])
        if datetime.now() - cached_time > timedelta(seconds=self.ttl_seconds):
            # Expired, remove from cache
            self._remove_from_cache(cache_key)
            self.miss_count += 1
            return None
        
        # Load cached data
        try:
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            with open(cache_file, 'rb') as f:
                cached_data = pickle.load(f)
            
            self.hit_count += 1
            entry['hits'] = entry.get('hits', 0) + 1
            entry['last_accessed'] = datetime.now().isoformat()
            self._save_cache_index()
            
            return {
                'results': cached_data['results'],
                'cached': True,
                'cached_at': entry['timestamp'],
                'cache_age_seconds': (datetime.now() - cached_time).total_seconds()
            }
        
        except Exception as e:
            print(f"Error loading cache: {e}")
            self._remove_from_cache(cache_key)
            self.miss_count += 1
            return None
    
    def set(self, sql: str, db_path: str, results: List, execution_time: float = None):
        """Cache query results"""
        cache_key = self._generate_cache_key(sql, db_path)
        
        # Save results to file
        try:
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            with open(cache_file, 'wb') as f:
                pickle.dump({'results': results}, f)
            
            # Update index
            self.cache_index[cache_key] = {
                'sql': sql[:100],  # Store first 100 chars for reference
                'db_path': db_path,
                'timestamp': datetime.now().isoformat(),
                'result_count': len(results),
                'execution_time': execution_time,
                'hits': 0,
                'last_accessed': datetime.now().isoformat()
            }
            
            self._save_cache_index()
        
        except Exception as e:
            print(f"Error caching results: {e}")
    
    def _remove_from_cache(self, cache_key: str):
        """Remove entry from cache"""
        try:
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            if os.path.exists(cache_file):
                os.remove(cache_file)
            
            if cache_key in self.cache_index:
                del self.cache_index[cache_key]
                self._save_cache_index()
        except Exception as e:
            print(f"Error removing cache: {e}")
    
    def clear_cache(self):
        """Clear all cached data"""
        for cache_key in list(self.cache_index.keys()):
            self._remove_from_cache(cache_key)
        self.cache_index = {}
        self._save_cache_index()
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        total_requests = self.hit_count + self.miss_count
        hit_rate = (self.hit_count / total_requests * 100) if total_requests > 0 else 0
        
        # Calculate total cache size
        total_size = 0
        for cache_key in self.cache_index:
            cache_file = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            if os.path.exists(cache_file):
                total_size += os.path.getsize(cache_file)
        
        return {
            'total_entries': len(self.cache_index),
            'hits': self.hit_count,
            'misses': self.miss_count,
            'hit_rate': hit_rate,
            'total_size_mb': total_size / (1024 * 1024),
            'ttl_seconds': self.ttl_seconds
        }
    
    def get_popular_queries(self, top_n: int = 5) -> List[Dict]:
        """Get most frequently accessed queries"""
        sorted_queries = sorted(
            self.cache_index.items(),
            key=lambda x: x[1].get('hits', 0),
            reverse=True
        )
        
        return [
            {
                'sql': entry['sql'],
                'hits': entry.get('hits', 0),
                'last_accessed': entry.get('last_accessed', 'Unknown')
            }
            for key, entry in sorted_queries[:top_n]
        ]
    
    def invalidate_database_cache(self, db_path: str):
        """Invalidate all cache entries for a specific database"""
        keys_to_remove = [
            key for key, entry in self.cache_index.items()
            if entry.get('db_path') == db_path
        ]
        
        for key in keys_to_remove:
            self._remove_from_cache(key)


class ResultStreamer:
    """Stream large result sets in chunks"""
    
    def __init__(self, chunk_size: int = 100):
        self.chunk_size = chunk_size
    
    def stream_results(self, cursor, chunk_size: int = None):
        """
        Generator that yields results in chunks
        """
        chunk_size = chunk_size or self.chunk_size
        
        while True:
            rows = cursor.fetchmany(chunk_size)
            if not rows:
                break
            yield rows
    
    def paginate_results(self, results: List, page: int, page_size: int) -> Dict:
        """
        Paginate results for display
        """
        total_results = len(results)
        total_pages = (total_results + page_size - 1) // page_size
        
        if page < 1 or page > total_pages:
            return {
                'error': f'Invalid page number. Valid range: 1-{total_pages}',
                'total_pages': total_pages
            }
        
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        
        return {
            'page': page,
            'page_size': page_size,
            'total_results': total_results,
            'total_pages': total_pages,
            'results': results[start_idx:end_idx],
            'has_next': page < total_pages,
            'has_prev': page > 1
        }


class SmartCache:
    """Intelligent caching with query pattern recognition"""
    
    def __init__(self, cache_dir='cache'):
        self.base_cache = QueryCache(cache_dir)
        self.query_patterns = {}
    
    def should_cache(self, sql: str, execution_time: float, result_count: int) -> bool:
        """
        Decide if query results should be cached based on heuristics
        """
        # Don't cache very fast queries (< 100ms)
        if execution_time < 0.1:
            return False
        
        # Don't cache queries with no results
        if result_count == 0:
            return False
        
        # Don't cache very large result sets (> 10000 rows)
        if result_count > 10000:
            return False
        
        # Cache expensive queries
        if execution_time > 1.0:
            return True
        
        # Cache queries with moderate result sets
        if 10 <= result_count <= 1000:
            return True
        
        return False
    
    def adaptive_ttl(self, sql: str) -> int:
        """
        Calculate adaptive TTL based on query characteristics
        """
        base_ttl = 3600  # 1 hour default
        
        # Longer TTL for aggregation queries
        if any(kw in sql.upper() for kw in ['COUNT', 'SUM', 'AVG', 'MAX', 'MIN']):
            return base_ttl * 2  # 2 hours
        
        # Shorter TTL for time-sensitive queries
        if any(kw in sql.upper() for kw in ['TODAY', 'NOW', 'CURRENT']):
            return base_ttl // 4  # 15 minutes
        
        return base_ttl
