"""
DeepSeek LLM integration using OpenAI SDK.

DeepSeek provides an OpenAI-compatible API, so we use the official OpenAI Python SDK
to interact with DeepSeek models. This follows DeepSeek's official documentation:
https://docs.deepseekapi.io/

Example:
    from src.llm_deepseek import DeepSeekLLM
    
    llm = DeepSeekLLM()
    response = llm.generate("Analyze this smart contract...")
"""

import os
import time
from typing import Optional, Dict, Iterator
from openai import OpenAI
from dotenv import load_dotenv
import logging

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DeepSeekLLM:
    """
    Wrapper for DeepSeek API calls using OpenAI SDK.
    
    DeepSeek's API is fully compatible with OpenAI's API format, so we use
    the official OpenAI Python SDK (openai>=1.0.0) to make requests.
    
    Available models:
        - deepseek-chat: General purpose chat model (default)
        - deepseek-reasoner: For complex reasoning tasks
    
    Environment Variables:
        DEEPSEEK_API_KEY: Your DeepSeek API key (required)
        DEEPSEEK_BASE_URL: API base URL (default: https://api.deepseek.com/v1)
    
    Documentation: https://docs.deepseekapi.io/
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "deepseek-chat",
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        """
        Initialize DeepSeek LLM client using OpenAI SDK.
        
        Args:
            api_key: DeepSeek API key (defaults to DEEPSEEK_API_KEY env var)
            base_url: API base URL (defaults to DEEPSEEK_BASE_URL env var or https://api.deepseek.com/v1)
            model: Model name - 'deepseek-chat' or 'deepseek-reasoner' (default: deepseek-chat)
            max_retries: Maximum number of retry attempts on failure
            retry_delay: Base delay between retries in seconds (exponential backoff)
        
        Raises:
            ValueError: If API key is not provided
        
        Example:
            >>> llm = DeepSeekLLM()  # Uses DEEPSEEK_API_KEY from .env
            >>> llm = DeepSeekLLM(api_key="sk-...", model="deepseek-reasoner")
        """
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        # DeepSeek API endpoint (OpenAI-compatible)
        self.base_url = base_url or os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        if not self.api_key:
            raise ValueError(
                "DeepSeek API key not provided.\n"
                "Set DEEPSEEK_API_KEY environment variable in your .env file or pass api_key parameter.\n"
                "Get your API key from: https://platform.deepseek.com/"
            )
        
        # Initialize OpenAI client - DeepSeek uses OpenAI-compatible API
        # Documentation: https://docs.deepseekapi.io/
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        
        logger.info(f"Initialized DeepSeek LLM client (model: {model}, base_url: {self.base_url})")
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        stream: bool = False,
        system_message: Optional[str] = None
    ) -> str:
        """
        Generate response from DeepSeek LLM using OpenAI SDK.
        
        Uses the OpenAI-compatible chat completions endpoint:
        POST https://api.deepseek.com/v1/chat/completions
        
        Args:
            prompt: User prompt/message
            temperature: Sampling temperature (0.0-2.0). Lower = more deterministic
            max_tokens: Maximum tokens in response (default: 4000)
            stream: Whether to stream response (if True, returns full text after streaming)
            system_message: Optional system message to set model behavior
            
        Returns:
            Generated response text
            
        Raises:
            openai.AuthenticationError: If API key is invalid
            openai.RateLimitError: If rate limit exceeded
            openai.APIError: For other API errors
            
        Example:
            >>> response = llm.generate("What is a reentrancy attack?")
            >>> response = llm.generate(
            ...     "Analyze this contract",
            ...     system_message="You are a smart contract security auditor",
            ...     temperature=0.3
            ... )
        """
        if stream:
            return self._generate_stream(prompt, temperature, max_tokens, system_message)
        
        # Build messages array (OpenAI-compatible format)
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})
        
        # Retry logic with exponential backoff
        for attempt in range(self.max_retries):
            try:
                # Use OpenAI SDK to call DeepSeek API
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                
                return response.choices[0].message.content
                
            except Exception as e:
                error_msg = str(e)
                # Extract error details if available
                if hasattr(e, 'response') and hasattr(e.response, 'json'):
                    try:
                        error_data = e.response.json()
                        error_msg = f"Error code: {e.response.status_code} - {error_data}"
                    except:
                        pass
                
                logger.warning(f"API call failed (attempt {attempt + 1}/{self.max_retries}): {error_msg}")
                
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    delay = self.retry_delay * (2 ** attempt)
                    logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    # Last attempt failed, raise the error
                    logger.error(f"All {self.max_retries} attempts failed")
                    raise
    
    def _generate_stream(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int,
        system_message: Optional[str]
    ) -> str:
        """
        Generate streaming response.
        
        Args:
            prompt: User prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            system_message: Optional system message
            
        Returns:
            Full response text (accumulated from stream)
        """
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})
        
        full_response = ""
        
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    full_response += chunk.choices[0].delta.content
            
            return full_response
            
        except Exception as e:
            logger.error(f"Streaming API call failed: {e}")
            raise
    
    def generate_stream(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4000,
        system_message: Optional[str] = None
    ) -> Iterator[str]:
        """
        Generate streaming response as iterator.
        
        Args:
            prompt: User prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens
            system_message: Optional system message
            
        Yields:
            Response chunks
        """
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})
        
        try:
            stream = self.client.chat.completions.create(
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
            logger.error(f"Streaming API call failed: {e}")
            raise
    
    def get_usage_stats(self) -> Dict:
        """
        Get API usage statistics from the last response (if available).
        
        Note: DeepSeek API responses may include usage information similar to OpenAI.
        This method would need to be called after a generate() call to capture stats.
        
        Returns:
            Usage statistics dictionary with model, base_url, and potentially
            prompt_tokens, completion_tokens, total_tokens if available
        """
        # Note: To get actual usage stats, we'd need to store the last response
        # For now, return basic configuration info
        return {
            "model": self.model,
            "base_url": self.base_url,
            "api_key_set": bool(self.api_key),
            "api_key_prefix": self.api_key[:7] + "..." if self.api_key else None
        }


def create_llm_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: str = "deepseek-chat"
) -> DeepSeekLLM:
    """
    Factory function to create DeepSeek LLM client.
    
    Args:
        api_key: Optional API key
        base_url: Optional base URL
        model: Model name
        
    Returns:
        DeepSeekLLM instance
    """
    return DeepSeekLLM(api_key=api_key, base_url=base_url, model=model)

