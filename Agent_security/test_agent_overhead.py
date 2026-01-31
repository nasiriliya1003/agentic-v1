#!/usr/bin/env python3
"""
Test security overhead with actual agent interactions
"""

import time
import asyncio
from mcp.client.stdio import stdio_client
from mcp import ClientSession


async def test_agent_interactions():
    """Test overhead with realistic agent workflows"""
    print("🤖 Testing Agent-Level Security Overhead")
    print("=" * 50)
    
    async with stdio_client(["python", "-m", "mcp_airline.app"]) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Test 1: Simple query vs secured query
            print("\n1. Simple Query vs Secured Query")
            
            # Simple query (no security triggers)
            start = time.time()
            result = await session.call_tool("search_direct_flight", {
                "origin": "SFO", 
                "destination": "JFK",
                "date": "2024-05-20"
            })
            simple_time = time.time() - start
            
            # Secured query (triggers authentication)
            start = time.time()
            result = await session.call_tool("get_reservation_details", {
                "reservation_id": "4WQ150",
                "auth_context": '{"authenticated": false}'
            })
            secured_time = time.time() - start
            
            overhead = secured_time - simple_time
            percentage = (overhead / simple_time) * 100
            
            print(f"   • Simple flight search: {simple_time:.3f}s")
            print(f"   • Secured reservation lookup: {secured_time:.3f}s")
            print(f"   • Security overhead: +{overhead:.3f}s ({percentage:.1f}%)")
            
            return {
                "simple_operation": f"{simple_time:.3f}s",
                "secured_operation": f"{secured_time:.3f}s", 
                "agent_overhead": f"+{overhead:.3f}s ({percentage:.1f}%)"
            }


if __name__ == "__main__":
    results = asyncio.run(test_agent_interactions())
    print(f"\n📊 Agent-Level Overhead: {results['agent_overhead']}")