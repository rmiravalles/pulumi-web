# Updating the Pulumi Journey site

This guide covers editing existing pages, adding new entries, previewing the
site locally, and publishing changes to Azure.

## How the site works

The site is generated from Markdown files and published as static HTML. Pulumi
manages the Azure resources and the published website files.

| Location | Purpose |
| --- | --- |
| `content/fundamentals/` | Markdown source for fundamentals pages |
| `content/deeper-dive/` | Markdown source for deeper-dive pages |
| `assets/style.css` | Colors, typography, spacing, and responsive styles |
| `assets/favicon.svg` | Browser tab icon |
| `assets/inventory.js` | Displays the published resource inventory |
| `site_builder.py` | Generates the homepage, concept pages, and shared layout |
| `__main__.py` | Defines the Azure infrastructure and uploads the site |
| `deploy.py` | Builds the site and runs the two Pulumi updates |
| `functions/` | Azure Functions HTTP and queue-triggered feedback handlers |
| `deploy_functions.py` | Publishes the Function package after infrastructure deployment |
| `build/site/` | Generated HTML and assets; do not edit these files directly |

Run the commands below from the repository root. They use the project's
`venv` Python environment. If it is not set up yet, follow the installation
steps in the [README](../README.md); if the stack already exists, select it
rather than running `pulumi stack init` again.

## A typical update

1. Edit a Markdown file in `content/fundamentals/` or `content/deeper-dive/`, or add a new one to the appropriate section.
2. Build the site and preview it locally:

   ```bash
   venv/bin/python site_builder.py
   venv/bin/python -m http.server --directory build/site 8000
   ```

3. Visit <http://localhost:8000>, open the changed pages, and check their links
   and formatting. Stop the local server with **Ctrl+C** when finished.
4. If you make more edits, rebuild with `venv/bin/python site_builder.py` and
   reload the browser. The browser does not rebuild the site automatically.
5. When ready to publish, check the selected stack and Azure subscription,
   then run:

   ```bash
   pulumi stack --show-name
   az account show --query "{name:name,id:id}" -o json
   venv/bin/python deploy.py
   ```

   Review and approve both Pulumi updates. More detail is in
   [Publishing to Azure](#publishing-to-azure).
6. If the feedback Function code changed, publish it after the infrastructure
   update:

   ```bash
   venv/bin/python deploy_functions.py
   ```

   This requires Azure Functions Core Tools and uses the selected stack's
   `feedbackFunctionAppName` output.

Changes remain local until you publish them. Changes to documents that are not
part of the website, such as the README, do not require a deployment.

## Editing an existing page

Open the relevant file in `content/fundamentals/` or `content/deeper-dive/`:

- `projects.md` for projects
- `programs.md` for programs
- `stacks.md` for stacks

Edit its text and save the file. The first line must remain a level-one
heading, such as `# Projects`: this becomes the page heading and its homepage
card title. Use lower-level headings such as `##` for sections within the
page.

The filename controls the page URL, not the heading. For example, changing the
heading in `projects.md` changes the title, but the page remains at
`fundamentals/projects.html`. Changing the filename changes the URL.

## Adding a new entry

Create a Markdown file directly inside the appropriate section folder:
`content/fundamentals/` or `content/deeper-dive/`. Use lowercase letters,
digits, and single hyphens between words. Do not use spaces, underscores,
uppercase letters, or nested folders. For example:

```text
content/deeper-dive/outputs-and-inputs.md
```

Give it a nonempty first-line heading, followed by the entry. For example:

````markdown
# Outputs and Inputs

Pulumi uses inputs and outputs to connect resources.

## What I learned

- An input can receive a value from another resource.
- An output represents a value that may be available later.

## Example

```python
import pulumi

pulumi.export("message", "Hello, Pulumi!")
```

Read more in the [Pulumi documentation](https://www.pulumi.com/docs/).
````

After building, the entry is available at
`deeper-dive/outputs-and-inputs.html`. A homepage card is generated
automatically; there is no separate index to edit.

The Fundamentals section lists `what-is-infrastructure-as-code` first,
followed by `what-is-pulumi`, `pulumi-vs-terraform`, `projects`, `programs`,
`stacks`, and then `component-resources` and any additional fundamentals
entries alphabetically by filename. Deeper-dive entries are listed
alphabetically by filename.

### Useful Markdown

```markdown
## Section heading

A paragraph with **bold** and *italic* text, and `inline code`.

- First point
- Second point

[External link](https://www.pulumi.com/docs/)
[Another concept](projects.html)

| Term | Description |
| --- | --- |
| Stack | An instance of a project |
```

Use triple backticks around a code block, optionally followed by the language
name, as in the example above. Fenced code blocks and tables are supported.
Fundamentals pages are generated in `fundamentals/` and Deeper-dive pages in
`deeper-dive/`. Links within the same section can use the target filename,
for example `[Projects](projects.html)`. Links to another section need a
relative path, for example `[Stack configuration](../deeper-dive/stack-configuration.html)`.

The builder copies the stylesheet, scripts, and favicon explicitly; adding
another image to `content/` or `assets/` does not automatically publish it.
Supporting additional images would require changing the build process.

## Renaming or removing an entry

To rename a page URL, rename its Markdown file using the filename rules above.
Update links in other entries that point to the old `.html` filename. Rebuild
and check the new link locally. Existing external links to the old URL will no
longer work; the site does not create redirects.

To remove an entry, delete its Markdown source file, rebuild, and check that
the card and page are gone. Review the Pulumi preview before publishing:
removing or renaming an entry also removes its old website blob when applied.

## Changing the design or homepage

- Edit `assets/style.css` for the site's visual appearance. Rebuild and preview
  at both desktop and mobile widths.
- Edit `site_builder.py` to change the homepage text, shared header or footer,
  page layout, or generated error page. These are currently defined in the
  Python builder, not in Markdown.
- Edit `assets/inventory.js` only if you want to change how the inventory is
  displayed. The inventory data itself is generated during deployment.

After changing any of these files, rebuild and preview locally. For changes to
the builder or inventory logic, also run the existing tests:

```bash
venv/bin/python -m unittest discover -s tests -v
node --test tests/test_inventory_ui.js
```

## Publishing to Azure

The current site uses the `dev` Pulumi stack and the Azure region configured
for it. Before publishing, check that you have selected the intended stack
and subscription:

```bash
pulumi stack --show-name
pulumi config get azure-native:location
az account show --query "{name:name,id:id}" -o json
```

If needed, select the intended stack with `pulumi stack select dev` and use
`az account set --subscription <subscription-name-or-id>` to select the
subscription. Authenticate with `pulumi login` and `az login` if necessary.
Do not share credentials or place secrets in site content: the site is public.

Run:

```bash
venv/bin/python deploy.py
```

To publish Function code after the infrastructure update, install Azure
Functions Core Tools v4 and run:

```bash
venv/bin/python deploy_functions.py
```

The Function's HTTP trigger requires a Function key. The static site does not
send submissions or contain that key while public abuse protection is
undecided. Do not change the trigger to anonymous or expose a key in browser
code; add a CAPTCHA or an Azure-managed rate-limiting layer first.

For local development, copy `functions/local.settings.example.json` to
`functions/local.settings.json`, replace the storage account placeholders with
the values from the selected stack outputs, and authenticate with `az login`.
The local identity needs data-plane access to the Function host storage account
(blobs, queues, and tables) and the feedback table. The local settings file is
ignored by Git.

The script:

1. Rebuilds the site in `build/site/`.
2. Runs `pulumi up`. Review the proposed website and infrastructure changes
   and approve them only if they are expected.
3. Reads the selected stack's state and generates a public inventory snapshot.
4. Runs `pulumi up` again to publish that inventory. Review and approve this
   second update as well.

The inventory is a snapshot of Azure Native and Azure Classic custom resources
in the selected Pulumi stack's state, including managed website blobs. It
includes the project and stack names, resource-group region, generation time,
resource types and counts, and the feedback component's Azure children. The
feedback endpoint and public Application Insights connection string are also
published for the form and opt-in browser analytics. It does not publish other
resource names, IDs, secrets, or arbitrary configuration, and it is not a live Azure
query. The generation time is from between the two updates, not the time of
the second update. Changes made outside Pulumi are not reflected until the
stack state and inventory are updated. The build preserves an existing local
inventory; when switching stacks it can temporarily contain the previous
stack's snapshot until the second update completes.

If either update is cancelled or fails, inspect the output and the selected
stack before retrying. An update that already succeeded is not automatically
rolled back. Rerunning `deploy.py` rebuilds and attempts both steps again.
Review all previews, especially unexpected deletes or replacements. Azure
storage, operations, and bandwidth can incur charges.

To obtain and check the published address:

```bash
pulumi stack output originURL
```

Open the URL, visit the changed page, and check the infrastructure section.
If the old content is still visible, reload the browser. Running `pulumi up`
alone does not regenerate the resource inventory.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Build reports a missing heading | The first line of every entry must be `# ` followed by a nonempty title. |
| Build rejects a filename | Use lowercase letters or digits separated by single hyphens, with a `.md` extension. |
| A new page does not appear locally | Save it in `content/fundamentals/` or `content/deeper-dive/`, rebuild, and reload the browser. |
| The build refuses to overwrite a directory | `build/site/` is reserved for generated output. Check its contents before removing or moving anything; do not discard files you need. |
| A link to another entry fails | Check the target filename and use its generated `.html` URL, such as `projects.html`. |
| The site looks unchanged after publishing | Check that both updates succeeded, that the selected stack is correct, and that you opened its `originURL`; then reload. |
| Inventory is missing or stale | Complete both steps of `deploy.py` on the intended stack and check the second update's output. |
| Pulumi or Azure reports an authentication error | Check `pulumi login`, `az login`, the selected stack, and the Azure subscription. Do not paste credentials into public content. |

For more background, see the [Pulumi documentation](https://www.pulumi.com/docs/).
