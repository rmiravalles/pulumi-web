"""Build and deploy the site, then publish the updated resource inventory."""

import subprocess

from inventory import write_inventory
from site_builder import ROOT, build_site


def main() -> None:
    build_site(ROOT / "content", ROOT / "build" / "site")
    print("Deploying the site and infrastructure. Review the Pulumi preview.", flush=True)
    subprocess.run(["pulumi", "up"], check=True, cwd=ROOT)
    print("Publishing the resource inventory. Review the second preview.", flush=True)
    write_inventory(ROOT / "build" / "site" / "inventory.json")
    subprocess.run(["pulumi", "up"], check=True, cwd=ROOT)


if __name__ == "__main__":
    main()
