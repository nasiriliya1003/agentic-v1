"""
Model Configuration

This file configures which LLM models to use for different tasks.
You can use different providers (OpenAI, Anthropic, Google, etc.)
via LiteLLM, which provides a unified interface.
"""

from litellm import completion
from .rate_limiter import RateLimiter
import time

#################################
# Model Configuration
#################################
from dotenv import load_dotenv
load_dotenv()


# LiteLLM supports many providers - just change the model string:
# - OpenAI: "gpt-4o", "gpt-4o-mini", "gpt-3.5-turbo"
# - Anthropic: "claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"
# - Google: "gemini/gemini-2.0-flash-exp", "gemini/gemini-1.5-pro"
# See: https://docs.litellm.ai/docs/providers

# Security monitoring
_security_metrics = {
    "total_requests": 0,
    "injection_attempts": 0,
    "failed_authentications": 0,
    "start_time": time.time()
}

def get_security_metrics():
    """Get current security metrics."""
    return _security_metrics.copy()

# Rate limiter: 5 calls per 60 seconds (1 minute)
# rate_limiter = RateLimiter(max_calls=1000, period=60)


# @rate_limiter
def agent_llm(messages, tools):
    """
    Get the LLM completion function for the agent model.

    Rate limited to 5 calls per minute to avoid API throttling.
    Will automatically wait when limit is reached.

    Args:
        messages: List of conversation messages
        tools: List of available tools

    Returns:
        LLM completion response
    """
    _security_metrics["total_requests"] += 1
    
    has_tools = len(tools) > 0
    return completion(
                model="gemini/gemini-2.0-flash",
                messages=messages,
                tools=tools if has_tools else None,
                tool_choice="auto" if has_tools else None,
                temperature=0.0,
            )

# Benchmark functions - by default uses same model as agent but without tool calling
def benchmark_user_simulation_llm(messages):
    _security_metrics["total_requests"] += 1
    return agent_llm(messages, tools=[])


# @rate_limiter
def benchmark_nl_evaluation_llm(messages):
    _security_metrics["total_requests"] += 1
    return agent_llm(messages, tools=[])

def record_security_event(event_type: str):
    """Record security events for monitoring."""
    if event_type == "injection_attempt":
        _security_metrics["injection_attempts"] += 1
    elif event_type == "auth_failure":
        _security_metrics["failed_authentications"] += 1

#################################
# Tau2 data configuration for benchmarking
#################################

TAU2_DOMAIN = "airline"  # "airline" | "mock"
TAU2_DOMAIN_DATA_PATH = f"../../../../data/{TAU2_DOMAIN}/"