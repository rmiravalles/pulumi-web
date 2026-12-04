const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

async function setup(choice) {
  const elements = {};
  for (const id of ["analytics-consent", "analytics-settings", "analytics-accept", "analytics-decline", "analytics-status"]) {
    elements[id] = { hidden: true, textContent: "", addEventListener(type, handler) { this[type] = handler; } };
  }
  const sections = ["concepts", "infrastructure", "about"].map(id => ({ dataset: { analyticsSection: id } }));
  const values = new Map(choice ? [["analytics-consent", choice]] : []);
  const calls = { loads: 0, fetches: 0, pages: [], events: [], observers: [], reloads: 0 };
  const location = { origin: "https://example.com", pathname: "/index.html", reload() { calls.reloads++; } };
  class ApplicationInsights {
    constructor({ config }) { this.config = config; calls.sdk = this; }
    loadAppInsights() {}
    addTelemetryInitializer(callback) { calls.initializer = callback; }
    trackPageView(event) { calls.pages.push(event); }
    trackEvent(event) { calls.events.push(event); }
  }
  class IntersectionObserver {
    constructor(callback) { this.callback = callback; calls.observers.push(this); }
    observe() {}
    unobserve(target) { (this.unobserved ||= []).push(target); }
    disconnect() { this.disconnected = true; }
  }
  const document = {
    currentScript: { dataset: { configUrl: "inventory.json" } },
    title: "Home | The Pulumi Journey",
    getElementById: id => elements[id],
    querySelectorAll: () => sections,
    createElement: () => ({}),
    head: { appendChild(script) { calls.loads++; queueMicrotask(() => script.onload()); } },
  };
  const window = {
    location,
    localStorage: {
      getItem: key => values.get(key) || null,
      setItem: (key, value) => values.set(key, value),
    },
    Microsoft: { ApplicationInsights: { ApplicationInsights } },
    addEventListener() {},
    IntersectionObserver,
  };
  const context = {
    document, window, IntersectionObserver, console,
    fetch: async () => { calls.fetches++; return { ok: true, json: async () => ({ analyticsConnectionString: "InstrumentationKey=test" }) }; },
  };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "../assets/analytics.js"), "utf8"), context);
  const settle = () => new Promise(resolve => setImmediate(resolve));
  await settle();
  return { elements, sections, calls, values, settle };
}

test("does not load analytics until consent is granted", async () => {
  const { elements, calls } = await setup();
  assert.equal(elements["analytics-consent"].hidden, false);
  assert.equal(calls.fetches, 0);
  assert.equal(calls.loads, 0);
});

test("opt-in tracks a page and each visible section only once", async () => {
  const { elements, sections, calls, values, settle } = await setup();
  elements["analytics-accept"].click();
  await settle();
  assert.equal(values.get("analytics-consent"), "granted");
  assert.equal(calls.loads, 1);
  assert.equal(calls.pages.length, 1);
  assert.equal(calls.pages[0].uri, "https://example.com/index.html");
  assert.equal(calls.sdk.config.disableCookiesUsage, true);
  assert.equal(calls.sdk.config.disableFetchTracking, true);
  const pageView = { baseType: "PageviewData", baseData: { refUri: "https://example.com/?secret=value" } };
  calls.initializer(pageView);
  assert.equal(pageView.baseData.refUri, undefined);
  assert.equal(calls.initializer({ baseType: "RemoteDependencyData" }), false);
  const observer = calls.observers[0];
  observer.callback([{ target: sections[0], isIntersecting: true }]);
  observer.callback([{ target: sections[0], isIntersecting: true }]);
  observer.callback([{ target: sections[1], isIntersecting: true }]);
  assert.deepEqual(calls.events.map(event => event.properties.section), ["concepts", "infrastructure"]);
});

test("declining or withdrawing consent prevents further collection", async () => {
  const declined = await setup("denied");
  assert.equal(declined.calls.loads, 0);
  const active = await setup("granted");
  active.elements["analytics-settings"].click();
  active.elements["analytics-decline"].click();
  assert.equal(active.values.get("analytics-consent"), "denied");
  assert.equal(active.calls.sdk.config.disableTelemetry, true);
  assert.equal(active.calls.observers[0].disconnected, true);
  assert.equal(active.calls.reloads, 1);
});

test("a saved opt-in starts analytics on the next page", async () => {
  const active = await setup("granted");
  assert.equal(active.calls.loads, 1);
  assert.equal(active.calls.pages.length, 1);
  assert.equal(active.elements["analytics-consent"].hidden, true);
});
