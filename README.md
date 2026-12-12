# The Pulumi Journey

A small, Markdown-powered learning site hosted on Azure Storage and managed by
Pulumi. The infrastructure follows Pulumi's
[`static-website-azure-python` template](https://github.com/pulumi/templates/tree/master/static-website-azure-python).

## Getting started

Install Python, the [Pulumi CLI](https://www.pulumi.com/docs/iac/download-install/),
and the [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli).
Publishing the feedback Function also requires
[Azure Functions Core Tools](https://learn.microsoft.com/azure/azure-functions/functions-run-local).
Authenticate with `pulumi login` and `az login`, and select the intended Azure
subscription with `az account set --subscription <subscription>`.

```bash
python3 -m venv venv
venv/bin/python -m pip install -r requirements.txt
pulumi stack init dev
pulumi config set azure-native:location westeurope
venv/bin/python site_builder.py
pulumi preview
```

Review the preview before creating resources. Azure charges for storage,
requests and bandwidth. For deployment and subsequent updates, run:

```bash
venv/bin/python deploy.py
```

The command runs two interactive Pulumi updates. The first builds the site and
updates the infrastructure; after it succeeds, the script reads the stack
state, writes a public inventory snapshot, and runs a second update to publish
that snapshot. Review and approve both previews.
If either update is cancelled or fails, the command stops; rerun it to
complete publication. Running `pulumi up` directly skips inventory publication.

The feedback Function package is published separately after the infrastructure
exists:

```bash
venv/bin/python deploy_functions.py
```

This uses the selected stack's `feedbackFunctionAppName` output and Azure
Functions Core Tools. The HTTP trigger currently requires a Function key, and
the public site does not include a submission form. Do not put a Function key
in site assets; choose and configure an abuse-protection layer before enabling
anonymous submissions.

Get the website URL with `pulumi stack output originURL`. The site is public.
The public inventory includes the project and stack names, resource-group
region, snapshot time, Azure resource types and counts, and the Azure children
of the feedback component. It does not publish resource names, IDs, secrets,
or arbitrary configuration. The feedback endpoint is also published for the
comment form, along with the Application Insights connection string used by
the browser analytics SDK. This public identifier is not an authentication
secret; it can be used to send telemetry to the resource. The inventory is a snapshot of Azure Native and Azure Classic
custom resources in this stack's state, not a live Azure query. It is generated
after the first update, before the second update publishes it. Changes made
outside Pulumi or by another deployment workflow are not reflected until the
stack state and inventory are updated.

## Edit the site

For a detailed walkthrough, see [Updating the site](docs/updating-the-site.md).

Place a lowercase, hyphenated Markdown file in `content/fundamentals/` or
`content/deeper-dive/`. Start it with a
level-one heading (`# My concept`); the file name becomes the page URL and the
heading becomes the homepage card title. “What Is Infrastructure As Code?”
appears first, followed by “What Is Pulumi”, “Pulumi vs Terraform”, projects,
programs, and stacks. Component resources and any additional entries follow
alphabetically. Edit `assets/style.css` to change the design.

For a local preview:

```bash
venv/bin/python site_builder.py
venv/bin/python -m http.server --directory build/site 8000
```

Open <http://localhost:8000>. `build/site` is generated and should not be
edited manually. Use `venv/bin/python -m unittest discover -s tests -v` to run the Python tests.
Run `node --test tests/test_inventory_ui.js` to test the inventory display.

### Visitor analytics

Visitors may opt in to Application Insights page views and homepage section
views. Analytics preferences can be changed in the footer. The browser SDK
loads only after consent; it does not collect form contents, request
dependencies, or exceptions. It has cookies and SDK storage disabled; the
site stores the visitor's choice in local storage. Browser telemetry can be
blocked by extensions and is not an exact visitor count. The SDK sends
temporary browser and session identifiers; Azure also receives the visitor's
network address.

In the connected Log Analytics workspace, use these queries to inspect the
last 30 days:

```kusto
AppPageViews
| where TimeGenerated > ago(30d)
| summarize Views = sum(ItemCount) by Name
| order by Views desc
```

```kusto
AppEvents
| where TimeGenerated > ago(30d) and Name == "SectionViewed"
| summarize Views = sum(ItemCount) by Section = tostring(Properties.section)
| order by Views desc
```

This sends telemetry to Azure and may incur ingestion charges. The Application
Insights connection string is public and does not authenticate submissions;
monitor ingestion and cost for misuse. See [Application Insights connection
strings](https://learn.microsoft.com/en-us/azure/azure-monitor/app/connection-strings).

## Extend or remove infrastructure

Add future Pulumi resources in `__main__.py` or imported modules, then deploy
through `deploy.py` so their types appear in the inventory. Feedback messages
are written to a private Azure Table by a queue-triggered Function. The Function
uses managed identity for queue and table access; Application Insights and its
Log Analytics workspace collect runtime telemetry. Storage, Functions, and
monitoring can incur Azure charges, including telemetry ingestion. Review every
preview, especially deletions or replacements, and use Pulumi secrets for
sensitive values.

To remove the resources, select the correct stack, review `pulumi destroy
--preview-only`, and run `pulumi destroy` only when you are ready to delete
them.
