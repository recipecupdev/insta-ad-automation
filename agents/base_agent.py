"""
Base agent class with retry logic and structured output handling.
"""

import json
from typing import Any, Dict, Optional, Type
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from openai import OpenAI, APIError, RateLimitError
import structlog
import os

logger = structlog.get_logger()


class BaseAgent:
    """Base class for all LLM agents with retry logic and structured output."""
    
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_retries: int = 3
    ):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.temperature = temperature
        self.max_retries = max_retries
        
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((APIError, RateLimitError)),
        reraise=True
    )
    def _call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        response_format: Optional[Type[BaseModel]] = None
    ) -> Dict[str, Any]:
        """
        Call OpenAI API with retry logic.
        
        Args:
            system_prompt: System instructions for the agent
            user_prompt: User input/task
            response_format: Pydantic model for structured output
            
        Returns:
            Parsed JSON response as dictionary
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        start_time = logger.bind()
        
        try:
            if response_format:
                response = self.client.beta.chat.completions.parse(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    response_format=response_format
                )
                result = response.choices[0].message.parsed.model_dump()
            else:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    response_format={"type": "json_object"}
                )
                result = json.loads(response.choices[0].message.content)
            
            tokens_used = response.usage.total_tokens
            cost = self._calculate_cost(tokens_used)
            
            logger.info(
                "llm_call_success",
                model=self.model,
                tokens=tokens_used,
                cost=cost,
                agent=self.__class__.__name__
            )
            
            return result
            
        except ValidationError as e:
            logger.error(
                "llm_validation_error",
                error=str(e),
                agent=self.__class__.__name__
            )
            raise
        except Exception as e:
            logger.error(
                "llm_call_failed",
                error=str(e),
                agent=self.__class__.__name__
            )
            raise
    
    def _calculate_cost(self, tokens: int) -> float:
        """Calculate cost based on model and token usage."""
        costs_per_1m = {
            "gpt-4o-mini": 0.15,
            "gpt-4o": 2.50,
            "gpt-4-turbo": 10.0
        }
        cost_per_token = costs_per_1m.get(self.model, 0.15) / 1_000_000
        return tokens * cost_per_token
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the agent. Must be implemented by subclasses.
        
        Returns:
            Agent output as dictionary
        """
        raise NotImplementedError("Subclasses must implement execute()")
