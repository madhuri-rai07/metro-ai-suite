# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Optional, read-only stdio MCP interface for APM use-case selection."""

from typing import Any

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from apm_catalog import UseCaseId, get_use_case, list_use_cases

server = FastMCP("apm-catalog")
_READ_ONLY = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)


@server.tool(annotations=_READ_ONLY)
def apm_list_use_cases() -> dict[str, Any]:
    """List repository use cases; this does not discover live instances or readiness."""
    return list_use_cases()


@server.tool(annotations=_READ_ONLY)
def apm_get_use_case(use_case_id: UseCaseId) -> dict[str, Any]:
    """Get model/input requirements for an exact use-case ID, not a filesystem path."""
    return get_use_case(use_case_id)


if __name__ == "__main__":
    server.run(transport="stdio")
