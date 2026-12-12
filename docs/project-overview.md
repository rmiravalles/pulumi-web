# The Pulumi Journey: Developer Overview

The Pulumi Journey is a small, Markdown-driven learning site about Pulumi and
infrastructure as code. The site is built as static HTML and hosted on Azure
Storage. Its Azure infrastructure is defined in Python with Pulumi, so the
website, storage, and feedback service can be provisioned and updated from
code.

## Architecture

![Architecture diagram showing the site build, Azure hosting, and feedback flow](./project-architecture.png)

### Static site

Markdown pages live in `content/fundamentals/` and `content/deeper-dive/`.
`site_builder.py` converts them into homepage sections and individual pages,
then copies the supported browser
assets from `assets/`. The generated output goes in `build/site/`; it should
not be edited directly.

The homepage also loads a resource inventory and provides the feedback form.
After a visitor opts in, the browser sends page views and visible homepage
sections to the existing Application Insights resource. Visitors can change
their choice using the footer's analytics preferences.
`inventory.js` reads `inventory.json` to display the stack snapshot, while
`feedback.js` reads the feedback endpoint from that same file and submits
comments to it.

### Pulumi program and Azure resources

`Pulumi.yaml` identifies the project as a Python Pulumi program. Pulumi runs
`__main__.py`, which creates the shared Azure resource group, the storage
account and static website configuration, and a synced-folder resource that
publishes `build/site/` to the website container.

The entry point also constructs a `FeedbackService` from
`feedback_infrastructure.py`. This is a Pulumi component—not a separate
program or stack—that groups the resources supporting feedback:

- A Function App and its Flex Consumption plan.
- Storage for the Function host and deployment package.
- A separate storage account for feedback data.
- A queue, poison queue, and feedback table.
- Application Insights and a Log Analytics workspace.
- Role assignments that allow the Function App's system-assigned managed
  identity to access the required storage services.

The main program exports values such as the website URL and Function App name.
Other scripts use these stack outputs rather than duplicating resource names.

### Feedback processing

The Function source is in `functions/`. The HTTP-triggered handler validates a
submission and places it on an Azure Queue. A queue-triggered handler processes
the message and writes it to the `Feedback` Azure Table. This keeps the
browser-facing request separate from storage work.

The current HTTP trigger is configured as anonymous in
`functions/submit_feedback/function.json`; the website calls it directly using
the endpoint published in `inventory.json`.

## How Pulumi manages Azure

The selected Pulumi stack stores the program's deployment state. When an
update runs, Pulumi compares the desired resources declared by the Python
program with that stack's state and plans the necessary creates, updates, or
deletes. Resource outputs, such as a storage account name, can be passed as
inputs to dependent resources so Pulumi can track their relationships and
deployment order.

The `FeedbackService` component gives its related resources a logical parent
in the Pulumi resource tree. The component and the website resources are still
managed together by the same stack; separating the component into a Python
module organizes the code, not the deployment.

`inventory.py` reads the selected stack's exported state and writes a public
snapshot with the project and stack names, resource-group region, generation
time, Azure resource types and counts, and the feedback component's Azure
children. It also publishes the feedback endpoint and the public Application
Insights connection string. It does not publish other resource names, IDs,
secrets, or arbitrary configuration. The browser
displays that generated snapshot; it is not a live query to Azure.

## Deployment workflow

`deploy.py` coordinates a site deployment:

1. Build the static site from the Markdown and assets.
2. Run `pulumi up` to apply infrastructure changes and publish the site files.
   Review the proposed changes before approving.
3. Generate an inventory snapshot from the updated Pulumi stack state.
4. Run `pulumi up` again to publish the updated inventory file.

The Function's Azure resources are managed by the Pulumi program, but its
Python handler package is published separately. When Function code changes,
`deploy_functions.py` reads the Function App name from the selected stack and
uses Azure Functions Core Tools to publish the package. A content-only site
change does not require that separate Function-code publish.

For local development, run `site_builder.py` and serve `build/site/` with a
local HTTP server. See [Updating the site](./updating-the-site.md) for detailed
steps and constraints.
