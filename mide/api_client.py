"""AI API client for OpenAI and Anthropic."""

import os
from typing import Optional, Iterator, Dict, Any, List
from mide.config import Config


class APIClient:
    """Client for interacting with AI APIs."""
    
    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None):
        """Initialize the API client.
        
        Args:
            provider: API provider ("openai" or "anthropic")
            model: Model name to use
        """
        self.provider = provider or Config.DEFAULT_PROVIDER
        self.model = model or Config.get_model_name(self.provider)
        self.temperature = Config.TEMPERATURE
        self.max_tokens = Config.MAX_TOKENS
        
        # Initialize API clients
        self._openai_client = None
        self._anthropic_client = None
        
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "anthropic":
            self._init_anthropic()
    
    def _init_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            if not Config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not configured")
            self._openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)
        except ImportError:
            raise ImportError("openai package not installed. Install with: pip install openai")
    
    def _init_anthropic(self):
        """Initialize Anthropic client."""
        try:
            from anthropic import Anthropic
            if not Config.ANTHROPIC_API_KEY:
                raise ValueError("ANTHROPIC_API_KEY not configured")
            self._anthropic_client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        except ImportError:
            raise ImportError("anthropic package not installed. Install with: pip install anthropic")
    
    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Iterator[str]:
        """Stream chat completion from the API.
        
        Args:
            messages: List of message dictionaries with "role" and "content"
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Token strings as they are generated
        """
        temperature = temperature or self.temperature
        max_tokens = max_tokens or self.max_tokens
        
        if self.provider == "openai":
            yield from self._openai_stream(messages, temperature, max_tokens)
        elif self.provider == "anthropic":
            yield from self._anthropic_stream(messages, temperature, max_tokens)
    
    def _openai_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> Iterator[str]:
        """Stream from OpenAI API."""
        try:
            stream = self._openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")
    
    def _anthropic_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int
    ) -> Iterator[str]:
        """Stream from Anthropic API."""
        try:
            # Convert messages format for Anthropic
            system_message = None
            conversation_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    # Anthropic uses "user" and "assistant" roles
                    role = "user" if msg["role"] == "user" else "assistant"
                    conversation_messages.append({
                        "role": role,
                        "content": msg["content"]
                    })
            
            with self._anthropic_client.messages.stream(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_message if system_message else "",
                messages=conversation_messages
            ) as stream:
                for text in stream.text_stream:
                    yield text
        except Exception as e:
            raise RuntimeError(f"Anthropic API error: {str(e)}")
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Get a complete chat response (non-streaming).
        
        Args:
            messages: List of message dictionaries with "role" and "content"
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Complete response text
        """
        response = ""
        for chunk in self.chat_stream(messages, temperature, max_tokens):
            response += chunk
        return response

