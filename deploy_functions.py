"""Publish the Azure Functions package to the currently selected Pulumi stack."""

import shutil
import subprocess

from site_builder import ROOT


def main() -> None:
    if shutil.which("func") is None:
        raise RuntimeError("Azure Functions Core Tools v4 is required to publish the Functions package.")

    app_name = subprocess.run(
        ["pulumi", "stack", "output", "feedbackFunctionAppName"],
        check=True,
        capture_output=True,
        text=True,
        cwd=ROOT,
    ).stdout.strip()
    if not app_name:
        raise RuntimeError("The selected Pulumi stack did not return feedbackFunctionAppName.")

    print(f"Publishing feedback functions to {app_name}.", flush=True)
    subprocess.run(
        ["func", "azure", "functionapp", "publish", app_name, "--python"],
        check=True,
        cwd=ROOT / "functions",
    )


if __name__ == "__main__":
    main()
