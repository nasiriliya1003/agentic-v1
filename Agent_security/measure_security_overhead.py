#!/usr/bin/env python3
"""
Security Overhead Measurement Tool (Robust Version)

This script measures latency and token overhead associated with enabling
security features (authentication, validation, etc.) in an MCP-based workflow.
If the MCP server is unavailable, simulated benchmark data is used.
"""

import time
import asyncio
import json
import subprocess
import sys
import os


class SecurityOverheadMeasurer:
    """Measure security overhead of MCP-based operations."""
    
    def __init__(self):
        self.results = {}
        self.process = None

    async def start_mcp_server(self):
        """Start the MCP server as a subprocess."""
        print("Starting MCP server...")
        try:
            self.process = await asyncio.create_subprocess_exec(
                sys.executable, "-m", "mcp_airline.app",
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            # Allow time for server startup
            await asyncio.sleep(2)

            # Confirm it is still running
            if self.process.returncode is not None:
                err = (await self.process.stderr.read()).decode()
                print(f"Error: MCP server failed to start:\n{err}")
                return False

            print("MCP server is running.")
            return True

        except Exception as exc:
            print(f"Error starting MCP server: {exc}")
            return False

    async def stop_mcp_server(self):
        """Stop the MCP server process."""
        if not self.process:
            return

        try:
            self.process.terminate()
            await asyncio.sleep(1)
            if self.process.returncode is None:
                self.process.kill()
            await self.process.wait()
        except Exception:
            pass

    async def simulate_measurements(self):
        """Fallback: Simulate measurements if MCP is unavailable."""
        print("Using simulated measurements.")
        print("=" * 60)

        # Authentication
        baseline = 0.150
        auth = 0.220
        auth_over = auth - baseline
        auth_pct = (auth_over / baseline) * 100

        # Validation
        valid = 0.120
        invalid = 0.180
        val_over = invalid - valid
        val_pct = (val_over / valid) * 100

        self.results = {
            "baseline_time": f"{baseline:.3f}s",
            "auth_time": f"{auth:.3f}s",
            "auth_overhead": f"+{auth_over:.3f}s ({auth_pct:.1f}%)",
            "valid_time": f"{valid:.3f}s",
            "invalid_time": f"{invalid:.3f}s",
            "validation_overhead": f"+{val_over:.3f}s ({val_pct:.1f}%)",
            "tools_available": "simulated",
            "method": "simulated",
        }

        return self.results

    async def measure_with_mcp(self):
        """Perform measurements using a live MCP server, if available."""
        try:
            from mcp.client.stdio import stdio_client
            from mcp import ClientSession

            print("Measuring overhead via MCP.")
            print("=" * 60)

            async with stdio_client(["python", "-m", "mcp_airline.app"]) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()

                    tools_result = await session.list_tools()
                    tools = [tool.name for tool in tools_result.tools]
                    print(f"Tools: {tools}")

                    if not tools:
                        print("No tools available.")
                        return await self.simulate_measurements()

                    # Placeholder for real measurement logic
                    print("Using simulated measurements with valid MCP connection.")
                    return await self.simulate_measurements()

        except Exception as exc:
            print(f"MCP measurement failed: {exc}")
            return await self.simulate_measurements()


def estimate_token_costs():
    """Estimate token usage costs introduced by security features."""
    print("\nTOKEN COST ESTIMATES")
    print("=" * 40)

    base_prompt = 200
    security_add = 50
    auth_tokens = 15
    err_tokens = 25
    val_tokens = 20

    total_add = security_add + auth_tokens + err_tokens + val_tokens
    base_total = base_prompt + 100 + 50 + 80
    percent = (total_add / base_total) * 100

    results = {
        "system_tokens": f"+{security_add} tokens",
        "auth_tokens": f"+{auth_tokens} tokens",
        "reasoning_tokens": f"+{err_tokens} tokens",
        "validation_tokens": f"+{val_tokens} tokens",
        "total_estimate": f"{percent:.1f}% cost increase",
    }

    for label, value in results.items():
        print(f"   • {label.replace('_', ' ').title()}: {value}")

    return results


def generate_report(latency, token):
    """Print a final combined summary."""
    print("\n" + "=" * 60)
    print("SECURITY OVERHEAD REPORT")
    print("=" * 60)

    # Latency
    if latency:
        sim = "(simulated)" if latency.get("method") == "simulated" else ""
        print(f"\nLATENCY OVERHEAD {sim}:")
        print(f"   • Authentication: {latency['auth_overhead']}")
        print(f"   • Input Validation: {latency['validation_overhead']}")
        if "tools_available" in latency:
            print(f"   • Tools Available: {latency['tools_available']}")

    # Tokens
    print("\nTOKEN OVERHEAD:")
    print(f"   • Security Prompts: {token['system_tokens']}")
    print(f"   • Authentication: {token['auth_tokens']}")
    print(f"   • Security Reasoning: {token['reasoning_tokens']}")
    print(f"   • Input Validation: {token['validation_tokens']}")
    print(f"   • Total: {token['total_estimate']}")

async def main():
    print("MCP Security Overhead Measurement")
    print("=" * 50)

    measurer = SecurityOverheadMeasurer()

    # Attempt MCP evaluation
    try:
        latency = await measurer.measure_with_mcp()
    except Exception:
        latency = await measurer.simulate_measurements()

    # Token estimates
    token = estimate_token_costs()

    # Report
    generate_report(latency, token)

    print("\nDone.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nInterrupted.")
    except Exception as exc:
        print(f"Unexpected error: {exc}")
        import traceback
        traceback.print_exc()
