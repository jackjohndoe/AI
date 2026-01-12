"""Conversation memory management for MIDE."""

import json
import os
from typing import List, Dict, Optional
from datetime import datetime
from mide.config import Config


class ConversationMemory:
    """Manages conversation history and memory."""
    
    def __init__(self, storage_path: Optional[str] = None):
        """Initialize conversation memory.
        
        Args:
            storage_path: Path to JSON file for storing conversations
        """
        self.storage_path = storage_path or Config.MEMORY_STORAGE_PATH
        self.max_history_length = Config.MAX_HISTORY_LENGTH
        self.conversations: Dict[str, List[Dict[str, str]]] = {}
        self.load()
    
    def load(self):
        """Load conversations from storage file."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversations = data.get("conversations", {})
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning: Could not load memory file: {e}")
                self.conversations = {}
        else:
            self.conversations = {}
    
    def save(self):
        """Save conversations to storage file."""
        try:
            data = {
                "conversations": self.conversations,
                "last_updated": datetime.now().isoformat()
            }
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Warning: Could not save memory file: {e}")
    
    def get_conversation(self, session_id: str) -> List[Dict[str, str]]:
        """Get conversation history for a session.
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            List of message dictionaries
        """
        return self.conversations.get(session_id, [])
    
    def add_message(self, session_id: str, role: str, content: str):
        """Add a message to conversation history.
        
        Args:
            session_id: Unique session identifier
            role: Message role ("user", "assistant", "system")
            content: Message content
        """
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        self.conversations[session_id].append(message)
        
        # Trim history if it exceeds max length
        if len(self.conversations[session_id]) > self.max_history_length:
            # Keep system messages and recent messages
            system_messages = [
                msg for msg in self.conversations[session_id]
                if msg["role"] == "system"
            ]
            recent_messages = self.conversations[session_id][-self.max_history_length:]
            self.conversations[session_id] = system_messages + recent_messages
        
        self.save()
    
    def clear_conversation(self, session_id: str):
        """Clear conversation history for a session.
        
        Args:
            session_id: Unique session identifier
        """
        if session_id in self.conversations:
            # Keep system messages if any
            system_messages = [
                msg for msg in self.conversations[session_id]
                if msg["role"] == "system"
            ]
            self.conversations[session_id] = system_messages
            self.save()
    
    def delete_conversation(self, session_id: str):
        """Delete entire conversation for a session.
        
        Args:
            session_id: Unique session identifier
        """
        if session_id in self.conversations:
            del self.conversations[session_id]
            self.save()
    
    def get_all_sessions(self) -> List[str]:
        """Get list of all session IDs.
        
        Returns:
            List of session IDs
        """
        return list(self.conversations.keys())
    
    def get_conversation_summary(self, session_id: str, max_length: int = 100) -> str:
        """Get a summary of the conversation.
        
        Args:
            session_id: Unique session identifier
            max_length: Maximum length of summary
            
        Returns:
            Conversation summary string
        """
        messages = self.get_conversation(session_id)
        if not messages:
            return "No conversation history"
        
        # Get first user message as summary
        for msg in messages:
            if msg["role"] == "user":
                content = msg["content"]
                if len(content) > max_length:
                    return content[:max_length] + "..."
                return content
        
        return "Conversation started"


