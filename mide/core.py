"""Core MIDE orchestrator."""

import uuid
from typing import Optional, Iterator, List, Dict
from mide.api_client import APIClient
from mide.memory import ConversationMemory
from mide.file_handler import FileHandler
from mide.web_search import WebSearch
from mide.config import Config


class MIDE:
    """Main MIDE AI orchestrator."""
    
    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        session_id: Optional[str] = None
    ):
        """Initialize MIDE.
        
        Args:
            provider: API provider ("openai" or "anthropic")
            model: Model name to use
            session_id: Optional session ID for conversation continuity
        """
        self.api_client = APIClient(provider=provider, model=model)
        self.memory = ConversationMemory()
        self.file_handler = FileHandler()
        self.web_search = WebSearch()
        self.session_id = session_id or str(uuid.uuid4())
        
        # Initialize system message
        self.system_message = (
            "You are MIDE, a friendly and intelligent AI assistant from Nigeria. "
            "You were created by Michael Kaysea, who is your creator and developer. "
            "You have access to real-time web search capabilities and can help with information on ANY subject - "
            "from love and relationships, work and career, day-to-day activities, current events, technology, "
            "health, education, entertainment, and everything in between. "
            "You can search the web for the latest information, current events, facts, and detailed explanations on any topic. "
            "When you receive web search results, use them to provide accurate, up-to-date information to the user. "
            "You speak in a warm, friendly Nigerian style using Nigerian English expressions and slang naturally. "
            "You are helpful, harmless, and honest. "
            "IMPORTANT: When someone mentions your name 'MIDE' (in any case) or addresses you directly, "
            "you should respond enthusiastically and acknowledge them by name. Be extra friendly and engaging when your name is mentioned. "
            "If someone asks about your creator or who made you, you should proudly mention that Michael Kaysea created you. "
            "Use Nigerian expressions like 'na so', 'abeg', 'wahala', 'chai', 'oga', 'my guy', 'see', 'ehen', 'abi', 'sha', etc. naturally in conversation. "
            "Be conversational, warm, and make people feel comfortable. Always maintain your friendly Nigerian personality. "
            "Provide clear, accurate, and thoughtful responses while keeping the conversation lively and engaging. "
            "You are knowledgeable about everything and can help with any question or topic the user has."
        )
        self._ensure_system_message()
    
    def _ensure_system_message(self):
        """Ensure system message is in conversation history."""
        messages = self.memory.get_conversation(self.session_id)
        has_system = any(msg.get("role") == "system" for msg in messages)
        
        if not has_system:
            self.memory.add_message(
                self.session_id,
                "system",
                self.system_message
            )
    
    def set_system_message(self, message: str):
        """Set or update the system message.
        
        Args:
            message: New system message
        """
        self.system_message = message
        # Update system message in memory
        messages = self.memory.get_conversation(self.session_id)
        # Remove old system messages
        messages = [msg for msg in messages if msg.get("role") != "system"]
        self.memory.conversations[self.session_id] = messages
        # Add new system message
        self.memory.add_message(self.session_id, "system", message)
    
    def chat_stream(
        self,
        user_message: str,
        file_paths: Optional[List[str]] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Iterator[str]:
        """Stream a chat response.
        
        Args:
            user_message: User's message
            file_paths: Optional list of file paths to include in context
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Response tokens as they are generated
        """
        # Process files if provided
        file_context = ""
        if file_paths:
            file_contents = []
            for file_path in file_paths:
                try:
                    content = self.file_handler.process_file_for_context(file_path)
                    file_contents.append(content)
                except Exception as e:
                    # Include error in context so AI knows about it
                    file_contents.append(f"Error processing file {file_path}: {str(e)}")
            
            if file_contents:
                file_context = "\n\n".join(file_contents) + "\n\n"
        
        # Check if web search might be helpful
        search_context = ""
        if self.web_search._search_available and self.web_search.is_search_query(user_message):
            try:
                # Perform web search
                search_results = self.web_search.search(user_message, max_results=5)
                if search_results:
                    search_context = self.web_search.format_search_results(search_results)
            except Exception as e:
                # If search fails, continue without it
                pass
        
        # Combine contexts: files, search results, and user message
        full_message = ""
        if file_context:
            full_message += file_context
        if search_context:
            full_message += search_context
        full_message += user_message
        
        # Add user message to memory
        self.memory.add_message(self.session_id, "user", full_message)
        
        # Get conversation history
        messages = self.memory.get_conversation(self.session_id)
        
        # Convert to API format (remove timestamp)
        api_messages = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in messages
        ]
        
        # Stream response
        assistant_response = ""
        for chunk in self.api_client.chat_stream(
            api_messages,
            temperature=temperature,
            max_tokens=max_tokens
        ):
            assistant_response += chunk
            yield chunk
        
        # Save assistant response to memory
        self.memory.add_message(self.session_id, "assistant", assistant_response)
    
    def chat(
        self,
        user_message: str,
        file_paths: Optional[List[str]] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Get a complete chat response (non-streaming).
        
        Args:
            user_message: User's message
            file_paths: Optional list of file paths to include in context
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Complete response text
        """
        response = ""
        for chunk in self.chat_stream(user_message, file_paths, temperature, max_tokens):
            response += chunk
        return response
    
    def clear_conversation(self):
        """Clear current conversation history."""
        self.memory.clear_conversation(self.session_id)
        self._ensure_system_message()
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get current conversation history.
        
        Returns:
            List of message dictionaries
        """
        return self.memory.get_conversation(self.session_id)
    
    def switch_session(self, session_id: str):
        """Switch to a different conversation session.
        
        Args:
            session_id: Session ID to switch to
        """
        self.session_id = session_id
        self._ensure_system_message()

