"""Prepare a deliberately limited public view of Pulumi stack state."""

import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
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


def summarize_snapshot(state: dict[str, Any]) -> dict[str, Any]:
    resources = summarize_resources(state)
    entries = state["deployment"]["resources"]
    stacks = [
        resource for resource in entries
        if resource["type"] == "pulumi:pulumi:Stack" and not resource.get("delete")
    ]
    if len(stacks) != 1 or not isinstance(stacks[0].get("urn"), str):
        raise ValueError("Pulumi state does not contain a valid stack identity")
    parts = stacks[0]["urn"].split("::")
    if len(parts) != 4 or not parts[0].startswith("urn:pulumi:") or not parts[1]:
        raise ValueError("Pulumi state does not contain a valid stack identity")
    stack = parts[0].removeprefix("urn:pulumi:")
    if not stack:
        raise ValueError("Pulumi state does not contain a valid stack identity")

    regions = set()
    for resource in entries:
        if resource["type"] == "azure-native:resources:ResourceGroup" and not resource.get("delete"):
            outputs = resource.get("outputs")
            location = outputs.get("location") if isinstance(outputs, dict) else None
            if not isinstance(location, str) or not location:
                raise ValueError("Pulumi state does not contain a valid resource group region")
            regions.add(location)
    if not regions:
        raise ValueError("Pulumi state does not contain a resource group region")

    components = []
    for resource in entries:
        if (
            resource["type"] == "pulumiweb:feedback:FeedbackService"
            and resource.get("custom") is not True
            and not resource.get("delete")
        ):
            urn = resource.get("urn")
            if not isinstance(urn, str) or not urn:
                raise ValueError("Pulumi state does not contain a valid feedback component identity")
            children = [child for child in entries if child.get("parent") == urn]
            components.append({
                "type": "pulumiweb:feedback:FeedbackService",
                "resources": summarize_resources({"deployment": {"resources": children}}),
            })

    return {
        "summary": {
            "project": parts[1],
            "stack": stack,
            "region": ", ".join(sorted(regions)),
            "resourceCount": sum(resource["count"] for resource in resources),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
        },
        "resources": resources,
        "components": components,
    }


def write_inventory(path: Path) -> None:
    result = subprocess.run(
        ["pulumi", "stack", "export"], check=True, stdout=subprocess.PIPE, text=True
    )
    state = json.loads(result.stdout)
    if not isinstance(state, dict):
        raise ValueError("Invalid Pulumi stack state")
    snapshot = summarize_snapshot(state)
    app_name_result = subprocess.run(
        ["pulumi", "stack", "output", "feedbackFunctionAppName"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    app_name = app_name_result.stdout.strip()
    analytics_result = subprocess.run(
        ["pulumi", "stack", "output", "analyticsConnectionString"],
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    analytics_connection_string = analytics_result.stdout.strip()
    if not analytics_connection_string:
        raise ValueError("The stack did not return an analytics connection string")
    inventory = {
        "available": True,
        **snapshot,
        "feedbackEndpoint": f"https://{app_name}.azurewebsites.net/api/feedback" if app_name else None,
        "analyticsConnectionString": analytics_connection_string,
    }
    path.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_inventory(Path("build/site/inventory.json"))
