const container = document.getElementById("resource-list");

async function loadInventory() {
  try {
    const response = await fetch("inventory.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    if (!data.available || !Array.isArray(data.resources)) {
      container.textContent = "The inventory will appear after the first successful deployment.";
      return;
    }
    if (data.resources.length === 0) {
      container.textContent = "No Azure resources are recorded in this stack snapshot.";
      return;
    }
    const list = document.createElement("ul");
    list.className = "resource-list";
    for (const resource of data.resources) {
      const item = document.createElement("li");
      const type = document.createElement("code");
      const count = document.createElement("span");
      type.textContent = resource.type;
      count.textContent = `${resource.count} managed`;
      item.append(type, count);
      list.append(item);
    }
    container.replaceChildren(list);
  } catch (error) {
    container.textContent = "The inventory could not be loaded. Please try again later.";
    console.error("Failed to load the stack inventory:", error);
  }
}

loadInventory();
