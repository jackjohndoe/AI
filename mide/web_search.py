"""Web search functionality for MIDE."""

from typing import List, Dict, Optional
import re


class WebSearch:
    """Web search handler for MIDE."""
    
    def __init__(self):
        """Initialize web search."""
        self._search_client = None
        self._init_search()
    
    def _init_search(self):
        """Initialize search client."""
        self._search_available = False
        self._search_type = None
        try:
            try:
                from ddgs import DDGS
            except ImportError:
                from duckduckgo_search import DDGS
            self._search_client = DDGS()
            self._search_available = True
            self._search_type = "duckduckgo"
        except ImportError:
            try:
                # Fallback to googlesearch-python
                import googlesearch
                self._search_available = True
                self._search_type = "googlesearch"
            except ImportError:
                self._search_available = False
                self._search_type = None
    
    def search(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """Search the web for information.
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            List of search results with 'title', 'url', and 'snippet' keys
        """
        if not self._search_available:
            return []
        
        try:
            if self._search_type == "duckduckgo" and self._search_client:
                # Use DuckDuckGo
                results = []
                for result in self._search_client.text(query, max_results=max_results):
                    results.append({
                        'title': result.get('title', ''),
                        'url': result.get('href', ''),
                        'snippet': result.get('body', '')
                    })
                return results
            elif self._search_type == "googlesearch":
                # Use googlesearch-python
                from googlesearch import search
                results = []
                for url in search(query, num_results=max_results):
                    results.append({
                        'title': '',
                        'url': url,
                        'snippet': ''
                    })
                return results
        except Exception as e:
            print(f"Search error: {e}")
            return []
        
        return []
    
    def format_search_results(self, results: List[Dict[str, str]]) -> str:
        """Format search results for inclusion in conversation.
        
        Args:
            results: List of search result dictionaries
            
        Returns:
            Formatted string with search results
        """
        if not results:
            return ""
        
        formatted = "\n\n--- Web Search Results ---\n"
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No title')
            url = result.get('url', '')
            snippet = result.get('snippet', '')
            
            formatted += f"\n{i}. {title}\n"
            if url:
                formatted += f"   URL: {url}\n"
            if snippet:
                formatted += f"   {snippet}\n"
        
        formatted += "\n--- End of Search Results ---\n"
        return formatted
    
    def is_search_query(self, message: str) -> bool:
        """Determine if a message might benefit from web search.
        
        Args:
            message: User message
            
        Returns:
            True if web search might be helpful
        """
        message_lower = message.lower()
        
        # Keywords that suggest need for current information
        search_keywords = [
            "latest", "recent", "current", "today", "now", "2024", "2025",
            "what is", "who is", "where is", "when did", "how to",
            "news about", "information about", "tell me about",
            "search for", "find", "look up", "check", "verify"
        ]
        
        # Check if message contains search keywords
        for keyword in search_keywords:
            if keyword in message_lower:
                return True
        
        # Check if it's a question (starts with question words)
        question_words = ["what", "who", "where", "when", "why", "how", "which"]
        first_word = message_lower.split()[0] if message_lower.split() else ""
        if first_word in question_words and "?" in message:
            return True
        
        return False

