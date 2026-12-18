# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Curated repository capabilities, not a registry of running APM instances."""

from copy import deepcopy
from typing import Literal

UseCaseId = Literal["pipeline-defect-detection", "gas-detection"]

_CATALOG = {
    "pipeline-defect-detection": {
        "use_case_id": "pipeline-defect-detection",
        "directory": "apps/pipeline-defect-detection",
        "task": "object_detection",
        "inputs": ["video"],
        "classes": [
            "gas-pipelines", "deformation", "corrosion",
            "coating degradation", "deformations",
        ],
        "model": {
            "architecture": "YOLOX-L",
            "format": "OpenVINO IR",
            "repository": "open-edge-platform/apm-pipeline-defect-detection",
            "revision": "86a3169310e91fcdaea0aab45f1ade616fced081",
            "provisioning": "Download and verify using the use-case downloader.",
        },
        "data_requirements": [
            "Prepare resources/videos/datastream.mp4 using the documented data workflow.",
            "Review DATASET_ATTRIBUTION.txt before obtaining or using sample data.",
        ],
        "limitations": [
            "Demonstration only; predictions require qualified human review.",
            "gas-pipelines is context, not proof of damage or normal operation.",
            "deformation and deformations are distinct model labels.",
        ],
    },
    "gas-detection": {
        "use_case_id": "gas-detection",
        "directory": "apps/gas-detection-multimodal",
        "task": "multimodal_classification",
        "inputs": ["video", "sensor_csv", "frame_manifest"],
        "classes": ["Mixture", "NoGas", "Perfume", "Smoke"],
        "model": {
            "architecture": "YOLOv8s classifier + sensor MLP",
            "format": "OpenVINO IR",
            "repository": None,
            "revision": None,
            "provisioning": "Supply or train the gas image classifier; it is not bundled.",
        },
        "data_requirements": [
            "Use paired gas images and sensor rows with a frame manifest.",
            "Image output must contain four normalized probabilities in class order.",
            "Review DATASET_ATTRIBUTION.txt before obtaining or using sample data.",
        ],
        "limitations": [
            "A generic object detector cannot replace the gas classifier.",
            "Training and model installation do not establish end-to-end accuracy.",
            "Record the supplied model revision and validation evidence before deployment.",
        ],
    },
}


def get_use_case(use_case_id: UseCaseId) -> dict:
    """Return an isolated catalog entry, rejecting unknown IDs and folder aliases."""
    if not isinstance(use_case_id, str) or use_case_id not in _CATALOG:
        raise ValueError(
            "Unknown use case; choose pipeline-defect-detection or gas-detection."
        )
    entry = deepcopy(_CATALOG[use_case_id])
    entry.update({
        "configured_devices": ["CPU", "GPU", "NPU"],
        "device_validation": "Required on target hardware; configuration is not certification.",
        "deployment_readiness": "not_checked",
        "documentation": f"{entry['directory']}/README.md",
    })
    return entry


def list_use_cases() -> dict:
    """Return the bounded catalog without reading environment files or model data."""
    return {
        "schema_version": 1,
        "scope": "repository_catalog",
        "use_cases": [get_use_case(name) for name in _CATALOG],
    }
