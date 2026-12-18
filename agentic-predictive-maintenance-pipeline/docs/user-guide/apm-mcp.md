<!--
SPDX-FileCopyrightText: (C) 2026 Intel Corporation
SPDX-License-Identifier: Apache-2.0
-->

# APM Catalog MCP and Operator Skills

This initial increment provides a read-only catalog MCP server and four operator
skills for use-case selection, inspection execution, reasoning retrieval, and
troubleshooting.

The optional, harness-independent MCP server exposes a **repository catalog**,
not live-instance discovery or inspection execution tools. It has no HTTP listener and makes no network
requests. It does not read `.env` files, models, datasets, or deployment state.
Existing APM services and deployment commands are unchanged.

## Setup

From the component root, use a separate environment:

```bash
python3 -m venv .venv-apm-mcp
.venv-apm-mcp/bin/python -m pip install -r scripts/requirements-mcp.txt
.venv-apm-mcp/bin/python -m unittest discover -s scripts/tests -p 'test_apm_*.py' -v
```

Configure your harness's MCP client for **stdio**, using absolute paths:

```json
{
  "mcpServers": {
    "apm-catalog": {
      "command": "/absolute/path/to/agentic-predictive-maintenance-pipeline/.venv-apm-mcp/bin/python",
      "args": ["/absolute/path/to/agentic-predictive-maintenance-pipeline/scripts/apm_mcp_server.py"]
    }
  }
}
```

The JSON is a common client configuration shape; adapt its enclosing keys to
the harness. The client starts and stops the server process. No port, credentials,
Docker socket, or elevated privileges are required. Local process access is the
trust boundary; this is not a multi-user authenticated service. Do not expose it
through a remote transport without adding appropriate authorization.

## Tools

| Tool | Arguments | Result |
|------|-----------|--------|
| `apm_list_use_cases` | None | `schema_version`, `scope`, and all curated `use_cases` |
| `apm_get_use_case` | `use_case_id`: `pipeline-defect-detection` or `gas-detection` | One catalog entry |

Entries describe task, inputs, classes, model provisioning/revision, configured
devices, limitations, and documentation. Unknown IDs, directory aliases, and
paths are rejected. `deployment_readiness` is always `not_checked`; GPU/NPU
configuration is not a compatibility guarantee. The gas classifier is supplied
by the operator, so its revision is deliberately null.

The catalog is curated in `scripts/apm_catalog.py`; update it
with use-case changes. Tests check labels, pinned model revision, and device
entries against repository configuration, but do not validate inference.

## Operator skills

Load the appropriate `skills/<name>/SKILL.md` through your harness's skill
mechanism. Each skill is self-contained and can be installed separately.

| Skill | Purpose |
|-------|---------|
| `apm-use-case-selection` | Explain catalog choices and prerequisites |
| `apm-run-inspection` | Submit a detection/classification run, poll, and retrieve bounded detections |
| `apm-get-agent-reasoning` | Retrieve correlated AQH outputs; request a bounded reasoning rerun only when explicitly authorized |
| `apm-troubleshoot-run` | Diagnose detection, storage, handoff, and reasoning failures without changing deployment state |

The operational skills use existing REST APIs when the harness permits access,
or matching authorized MCP tools if separately installed. They do not add those
tools to this catalog server. AQH MCP availability depends on the deployed AQH
version and configuration. Never bypass a denied tool operation using REST.

For example, provide an approved instance mapping through trusted harness
configuration, then request: "On instance edge-a, run detection on the available
inspection.mp4 video using the validated CPU configuration." Retain the returned
instance/run handle for "Get reasoning for that inspection" or "Diagnose that
run." For gas classification, supply the deployment-approved config selection
instead of treating it as a generic video-detection run.

These are agent workflow instructions, not an instance registry, scheduler,
authorization enforcement layer, or guarantee of exactly-once execution.
Deployment-provided instance mappings and permissions remain prerequisites.
Detection uses process-local run state and storage ID watermarks; shared storage
writers can invalidate run isolation. The skills explicitly stop or report
uncertainty instead of claiming reliable multinode correlation in that case.

## Remaining scope

This increment does **not** implement dataset screening, new-use-case scaffolding,
live instance discovery, inspection submission/status/results **MCP tools**,
request deduplication, or remote authorization. Those need separate implementation and integration
validation. AQH reasoning and maintenance-report tools belong to the AQH MCP
interface, not this catalog.
