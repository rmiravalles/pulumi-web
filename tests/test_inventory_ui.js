const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

class Element {
  constructor(tagName) {
    this.tagName = tagName;
    this.children = [];
    this.className = "";
    this.value = "";
  }
  set textContent(value) {
    this.value = value;
    this.children = [];
  }
  get textContent() {
    return this.value + this.children.map(child => child.textContent).join("");
  }
  append(...children) {
    this.children.push(...children);
  }
  replaceChildren(...children) {
    this.value = "";
    this.children = children;
  }
}

async function render(data) {
  const container = new Element("div");
  const context = {
    document: {
      getElementById: () => container,
      createElement: tag => new Element(tag),
    },
    fetch: async () => ({ ok: true, json: async () => data }),
    console,
  };
  vm.runInNewContext(
    fs.readFileSync(path.join(__dirname, "../assets/inventory.js"), "utf8"),
    context,
  );
  await new Promise(resolve => setImmediate(resolve));
  return container;
}

function findElements(element, tag) {
  return [
    ...(element.tagName === tag ? [element] : []),
    ...element.children.flatMap(child => findElements(child, tag)),
  ];
}

test("renders a readable summary, grouped resources, and expandable component hierarchy", async () => {
  const container = await render({
    available: true,
    summary: {
      project: "example", stack: "dev", region: "westeurope",
      resourceCount: 3, generatedAt: "2026-12-01T10:00:00+00:00",
    },
    resources: [
      { type: "azure-native:storage:StorageAccountStaticWebsite", count: 1 },
      { type: "azure-native:storage:StorageAccount", count: 2 },
    ],
    components: [{
      type: "pulumiweb:feedback:FeedbackService",
      resources: [{ type: "azure-native:storage:StorageAccount", count: 1 }],
    }],
  });
  assert.match(container.textContent, /example/);
  assert.match(container.textContent, /dev/);
  assert.match(container.textContent, /westeurope/);
  assert.match(container.textContent, /3/);
  assert.match(container.textContent, /Website hosting/);
  assert.match(container.textContent, /Storage/);
  assert.match(container.textContent, /FeedbackService/);
  assert.match(container.textContent, /azure-native:storage:StorageAccount/);
  assert.ok(findElements(container, "details").some(item => item.textContent.includes("FeedbackService")));
});

test("keeps older published snapshots readable while details are unavailable", async () => {
  const container = await render({
    available: true,
    resources: [{ type: "azure-native:storage:StorageAccount", count: 2 }],
  });
  assert.match(container.textContent, /Storage/);
  assert.match(container.textContent, /snapshot details.*next deployment/i);
});

test("groups uploaded blobs with storage rather than unknown resources", async () => {
  const container = await render({
    available: true,
    resources: [{ type: "azure-native:storage:Blob", count: 13 }],
  });
  assert.match(container.textContent, /Storage/);
  assert.match(container.textContent, /Blob/);
  assert.doesNotMatch(container.textContent, /Other resources/);
});
