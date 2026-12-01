const container = document.getElementById("resource-list");

const groups = {
  website: ["Website hosting", "Serves the static pages visitors read."],
  feedback: ["Feedback processing", "Runs the functions that receive and process comments."],
  storage: ["Storage", "Stores the website, deployment package, feedback queue, and table."],
  monitoring: ["Monitoring", "Collects telemetry from the feedback service."],
  access: ["Access", "Grants the feedback service identity access to storage."],
  shared: ["Shared infrastructure", "Provides a home for the site's Azure resources."],
  other: ["Other resources", "Additional Azure resources recorded in this snapshot."],
};

const resourceTypes = {
  "azure-native:resources:ResourceGroup": ["shared", "Resource group"],
  "azure-native:storage:StorageAccountStaticWebsite": ["website", "Static website"],
  "azure-native:storage:StorageAccount": ["storage", "Storage account"],
  "azure-native:storage:Blob": ["storage", "Blob"],
  "azure-native:storage:BlobContainer": ["storage", "Blob container"],
  "azure-native:storage:Queue": ["storage", "Queue"],
  "azure-native:storage:Table": ["storage", "Table"],
  "azure-native:web:AppServicePlan": ["feedback", "Function hosting plan"],
  "azure-native:web:WebApp": ["feedback", "Function App"],
  "azure-native:operationalinsights:Workspace": ["monitoring", "Log Analytics workspace"],
  "azure-native:applicationinsights:Component": ["monitoring", "Application Insights"],
  "azure-native:authorization:RoleAssignment": ["access", "Role assignment"],
};

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function resourceList(resources) {
  const list = element("ul", undefined, "resource-list");
  for (const resource of resources) {
    const item = element("li");
    const description = element("div", undefined, "resource-description");
    const label = resourceTypes[resource.type]?.[1] || "Azure resource";
    description.append(element("strong", label), element("code", resource.type));
    item.append(description, element("span", `${resource.count} managed`));
    list.append(item);
  }
  return list;
}

function renderSnapshot(data) {
  const content = element("div", undefined, "inventory-content");
  if (data.summary) {
    const summary = element("dl", undefined, "snapshot-summary");
    const fields = [
      ["Project", data.summary.project],
      ["Stack", data.summary.stack],
      ["Azure region", data.summary.region],
      ["Azure resources", String(data.summary.resourceCount)],
      ["Snapshot generated", new Date(data.summary.generatedAt).toLocaleString(undefined, {
        dateStyle: "medium", timeStyle: "short", timeZone: "UTC",
      }) + " UTC"],
    ];
    for (const [label, value] of fields) {
      const field = element("div");
      field.append(element("dt", label), element("dd", value));
      summary.append(field);
    }
    content.append(summary);
  } else {
    content.append(element("p", "More snapshot details will appear after the next deployment."));
  }

  if (data.resources.length === 0) {
    content.append(element("p", "No Azure resources are recorded in this stack snapshot."));
  } else {
    const grouped = {};
    for (const resource of data.resources) {
      const group = resourceTypes[resource.type]?.[0] || "other";
      (grouped[group] ||= []).push(resource);
    }
    const grid = element("div", undefined, "inventory-groups");
    for (const [key, [title, description]] of Object.entries(groups)) {
      if (!grouped[key]) continue;
      const card = element("section", undefined, "inventory-group");
      card.append(element("h3", title), element("p", description));
      const details = element("details");
      const count = grouped[key].reduce((total, resource) => total + resource.count, 0);
      details.append(
        element("summary", `${count} managed ${count === 1 ? "resource" : "resources"} · View details`),
        resourceList(grouped[key]),
      );
      card.append(details);
      grid.append(card);
    }
    content.append(grid);
  }

  if (Array.isArray(data.components)) {
    for (const component of data.components) {
      if (component.type !== "pulumiweb:feedback:FeedbackService") continue;
      const details = element("details", undefined, "component-hierarchy");
      details.append(
        element("summary", "FeedbackService component · View its Azure children"),
        element("p", "A logical Pulumi component groups these resources; it is not itself an Azure resource."),
        resourceList(component.resources),
      );
      content.append(details);
    }
  }
  return content;
}

async function loadInventory() {
  try {
    const response = await fetch("inventory.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (!data.available || !Array.isArray(data.resources)) {
      container.textContent = "The inventory will appear after the first successful deployment.";
      return;
    }
    container.replaceChildren(renderSnapshot(data));
  } catch (error) {
    container.textContent = "The inventory could not be loaded. Please try again later.";
    console.error("Failed to load the stack inventory:", error);
  }
}

loadInventory();
