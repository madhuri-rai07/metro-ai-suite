# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Exercise discovery and validation through an actual MCP stdio connection."""

import importlib.util
from pathlib import Path
import sys
import unittest

HAS_MCP = importlib.util.find_spec("mcp") is not None
if HAS_MCP:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

SERVER = Path(__file__).resolve().parents[1] / "apm_mcp_server.py"


@unittest.skipUnless(HAS_MCP, "Install scripts/requirements-mcp.txt for MCP integration tests")
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio_discovery_selection_and_invalid_arguments(self):
        params = StdioServerParameters(command=sys.executable, args=[str(SERVER)])
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as client:
                await client.initialize()
                tools = (await client.list_tools()).tools
                self.assertEqual(
                    {tool.name for tool in tools},
                    {"apm_list_use_cases", "apm_get_use_case"},
                )
                for tool in tools:
                    self.assertTrue(tool.annotations.readOnlyHint)
                listing = await client.call_tool("apm_list_use_cases", {})
                self.assertFalse(listing.isError)
                self.assertEqual(listing.structuredContent["scope"], "repository_catalog")
                selected = await client.call_tool(
                    "apm_get_use_case", {"use_case_id": "gas-detection"}
                )
                self.assertFalse(selected.isError)
                self.assertEqual(
                    selected.structuredContent["directory"], "apps/gas-detection-multimodal"
                )
                for arguments in ({}, {"use_case_id": "../secrets"}, {"use_case_id": 7}):
                    with self.subTest(arguments=arguments):
                        result = await client.call_tool("apm_get_use_case", arguments)
                        self.assertTrue(result.isError)


if __name__ == "__main__":
    unittest.main()
