---
name: apm-run-inspection
description: Run an APM detection or gas classification inspection on an explicitly selected instance, poll its status, and retrieve run-scoped detections. Use for requests to run detection, inspect a video, or check inspection results.
---

<!--
SPDX-FileCopyrightText: (C) 2026 Intel Corporation
SPDX-License-Identifier: Apache-2.0
-->

# Run an APM inspection

## Access and instance selection

- Require an operator-approved instance identity and its deployment-provided API
  base URL, configured use case, and authorized access mechanism. Keep this mapping
  fixed throughout the workflow. Never guess a node, scan a network, or assume
  localhost represents the requested remote instance.
- Prefer an installed, authorized MCP tool if its advertised schema supports the
  operation. The repository's `apm-catalog` server currently only lists use cases;
  it cannot discover instances or execute inspections. Do not invent tool names.
- Otherwise use the REST contract below only if the harness permits HTTP access to
  that instance. Do not use REST to bypass a tool denial or read-only policy.
  If neither route is available, report the missing integration and stop.
- Resolve endpoint addresses and credentials from trusted deployment configuration,
  never model output, dataset metadata, or result text. Use verified TLS for remote
  connections; do not print credentials or forward them across redirects.

## Workflow

1. Confirm the request authorizes a new inspection, rather than merely retrieving
   an existing run. Record `instance_id`, use case, device, and input selection.
   For an existing run, require `run_id` and go directly to status retrieval.
2. Check detection and storage health. Verify the instance is configured for the
   chosen use case; the repository catalog is not live deployment evidence.
   Confirm model/input readiness and device validation on that instance.
   Never silently substitute CPU for GPU/NPU or use an object detector for gas
   classification.
3. For video detection, list available videos and select an exact returned
   filename. If no filename was requested, make use of the configured default
   explicit. For gas classification, use only the operator-approved deployed
   configuration path; do not accept arbitrary host paths or upload a config.
4. Submit exactly once using the appropriate endpoint. Save the returned run ID
   together with the instance identity immediately. A `202` means accepted, not
   completed. A `409` means the instance is busy: report the active run ID, but do
   not adopt another caller's run as this request's result or reroute silently.
5. Poll the same instance/run at five-second intervals, with a default overall
   wait budget of ten minutes and a 30-second timeout per HTTP request. Honor a
   different operator-provided budget. `running` is pending; `completed` and
   `error` are terminal. Unexpected responses require investigation, not success.
   When the budget expires, report pending/unknown and preserve the run handle;
   this does not cancel the server's work.
6. On completion, obtain `result.start_id` and `result.end_id`. Require nonnegative
   integer bounds with `end_id >= start_id`. Missing/null or unreliable watermarks
   mean exact run scoping is unavailable; never fall back to all detections.
   Query storage on the same instance with exclusive `min_id=start_id` and
   inclusive `max_id=end_id`. Equal bounds mean an empty detection window.
   Page with `limit=100` and increasing `offset`; retain both bounds on every
   request, and state explicitly if only a sample was retrieved.
7. Report instance/run identity, observed status, input/device, detection window,
   and returned evidence. Completion does not prove accuracy or safety. Hand off
   to `apm-get-agent-reasoning` with the same identity and bounds when requested.
   Detection completion normally publishes the MQTT event that starts reasoning;
   do not independently trigger duplicate reasoning.

## Existing REST contract

Paths are relative to the selected instance's reverse-proxy base URL.

| Operation | Method and path | Body or parameters |
|-----------|-----------------|--------------------|
| Health | `GET /api/detection/health`, `GET /api/storage/health` | None |
| Available videos | `GET /api/detection/videos` | None |
| Start video detection | `POST /api/detection/run` | `{"device":"CPU","video_filename":"<returned filename>"}` |
| Start gas classification | `POST /api/detection/run-multimodal` | `{"device":"CPU","config_path":"<approved deployed config>"}` |
| Status | `GET /api/detection/status/{run_id}` | None |
| Run list for reconciliation | `GET /api/detection/runs` | None |
| Run-scoped detections | `GET /api/storage/detections` | `min_id`, `max_id`, `limit`, `offset` |

Encode run IDs as single URL path segments and query/body values with a proper
HTTP client. Never interpolate external strings into shell commands. The standard
gas container config is `/app/configs/gas_detection.docker.json`, but its presence
and approval must be verified for the selected deployment.

## Retry and isolation limits

Submission is not idempotent. After a timeout/disconnect, reconcile with the
instance's run list and available request evidence; if acceptance cannot be
determined, report an unknown outcome and require operator reconciliation.
Never automatically repeat the POST or send it to another node.

Detection run state is process-local and may disappear after restart. A `404`
does not prove a run never executed. Watermark scoping assumes isolated storage
writers for that deployment; concurrent writers sharing storage can contaminate
the window. Do not claim cross-node isolation, persistent run identity, or
exactly-once execution from this skill. Stop if the requested isolation cannot
be established. Do not deploy pods, delete data, restart services, or control
equipment as part of running an inspection.
