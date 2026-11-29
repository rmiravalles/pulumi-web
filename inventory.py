"""Prepare a deliberately limited public view of Pulumi stack state."""

import json
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


def summarize_resources(state: dict[str, Any]) -> list[dict[str, Any]]:
    try:
        resources = state["deployment"]["resources"]
    except (KeyError, TypeError) as error:
        raise ValueError("Pulumi state does not contain a resource list") from error
    if not isinstance(resources, list):
        raise ValueError("Pulumi state does not contain a resource list")
    counts: Counter[str] = Counter()
    for resource in resources:
        if not isinstance(resource, dict) or not isinstance(resource.get("type"), str):
            raise ValueError("Invalid resource in Pulumi state")
        kind = resource["type"]
        if resource.get("custom") is True and not resource.get("delete") and kind.startswith(("azure-native:", "azure:")):
            counts[kind] += 1
    return [{"type": kind, "count": count} for kind, count in sorted(counts.items())]


def write_inventory(path: Path) -> None:
    result = subprocess.run(
        ["pulumi", "stack", "export"], check=True, stdout=subprocess.PIPE, text=True
    )
    state = json.loads(result.stdout)
    if not isinstance(state, dict):
        raise ValueError("Invalid Pulumi stack state")
    app_name_result = subprocess.run(
        ["pulumi", "stack", "output", "feedbackFunctionAppName"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    app_name = app_name_result.stdout.strip()
    inventory = {
        "available": True,
        "resources": summarize_resources(state),
        "feedbackEndpoint": f"https://{app_name}.azurewebsites.net/api/feedback" if app_name else None,
    }
    path.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_inventory(Path("build/site/inventory.json"))
