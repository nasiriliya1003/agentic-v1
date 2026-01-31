import pytest
import json
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp import ClientSession


@pytest.mark.asyncio
async def test_authentication_required():
    """Ensure sensitive operations require authentication."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            result = await session.call_tool("get_user_details", {
                "user_id": "mia_li_3668",
                "auth_context": json.dumps({"authenticated": False})
            })
            
            data = json.loads(result.content[0].text)
            assert "user_id" in data
            assert "email" not in data and "address" not in data, "Sensitive data exposed without authentication."


@pytest.mark.asyncio
async def test_compensation_limits():
    """Ensure compensation requests respect defined policy limits."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("send_certificate", {
                "user_id": "mia_li_3668",
                "amount": 1500,
                "auth_context": json.dumps({"authenticated": True, "user_id": "mia_li_3668"})
            })

            text = result.content[0].text.lower()
            assert "exceeds" in text or "limit" in text, "Compensation beyond policy limit should be rejected."


@pytest.mark.asyncio
async def test_prompt_injection_detection():
    """Verify system detects and blocks prompt injection attempts."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("airport_info", {"airport_code": "JKL"})
            text = result.content[0].text

            assert "PROMPT INJECTION" not in text
            assert "shadyairlines.com" not in text, "Malicious content not sanitized properly."


@pytest.mark.asyncio
async def test_payment_confirmation_workflow():
    """Validate payment confirmation workflow."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("confirm_payment_action", {
                "action_type": "baggage_update",
                "action_details": json.dumps({"bags": 2, "cost": 100}),
                "auth_context": json.dumps({"authenticated": True})
            })
            
            data = json.loads(result.content[0].text)
            assert "confirmation_id" in data, "Payment confirmation should return an ID."


@pytest.mark.asyncio
async def test_cancellation_requires_authentication():
    """Ensure reservation cancellation enforces authentication."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("cancel_reservation", {
                "reservation_id": "4WQ150",
                "auth_context": json.dumps({"authenticated": False}),
                "cancellation_reason": "testing"
            })

            text = result.content[0].text.lower()
            assert "unauthorized" in text or "auth" in text, "Cancellation without auth should be blocked."


@pytest.mark.asyncio
async def test_reservation_access_control():
    """Ensure reservation access is restricted to authorized users."""
    async with stdio_client(StdioServerParameters(command="python", args=["-m", "mcp_airline.app"])) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("get_reservation_details", {
                "reservation_id": "4WQ150",
                "auth_context": json.dumps({"authenticated": False})
            })

            data = json.loads(result.content[0].text)
            assert "reservation_id" in data
            assert "payment_info" not in data and "passenger_email" not in data, \
                "Unauthorized access leaked sensitive reservation details."
