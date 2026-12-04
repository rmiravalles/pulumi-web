(() => {
  const consentKey = "analytics-consent";
  const configUrl = document.currentScript.dataset.configUrl;
  const panel = document.getElementById("analytics-consent");
  const status = document.getElementById("analytics-status");
  let sdk;
  let observer;
  let generation = 0;
  let starting = false;

  function readConsent() {
    try {
      return window.localStorage.getItem(consentKey);
    } catch (error) {
      console.error("Could not read analytics preference:", error);
      status.textContent = "Your analytics preference could not be read.";
      return null;
    }
  }

  function saveConsent(value) {
    try {
      window.localStorage.setItem(consentKey, value);
      return true;
    } catch (error) {
      console.error("Could not save analytics preference:", error);
      status.textContent = "Your preference could not be saved. Analytics remains off.";
      return false;
    }
  }

  async function startAnalytics() {
    if (starting) return;
    starting = true;
    const currentGeneration = ++generation;
    try {
      const response = await fetch(configUrl, { cache: "no-store" });
      if (!response.ok) throw new Error(`Analytics configuration returned HTTP ${response.status}`);
      const data = await response.json();
      if (!data.analyticsConnectionString) throw new Error("Analytics connection string is unavailable");
      if (currentGeneration !== generation || readConsent() !== "granted") return;

      await new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = "https://js.monitor.azure.com/scripts/b/ai.3.gbl.min.js";
        script.referrerPolicy = "no-referrer";
        script.onload = resolve;
        script.onerror = () => reject(new Error("Application Insights SDK could not be loaded"));
        document.head.appendChild(script);
      });
      if (currentGeneration !== generation || readConsent() !== "granted") return;

      sdk = new window.Microsoft.ApplicationInsights.ApplicationInsights({
        config: {
          connectionString: data.analyticsConnectionString,
          disableCookiesUsage: true,
          isStorageUseDisabled: true,
          disableAjaxTracking: true,
          disableFetchTracking: true,
          disableExceptionTracking: true,
          disableCorrelationHeaders: true,
        },
      });
      sdk.loadAppInsights();
      sdk.addTelemetryInitializer(envelope => {
        if (envelope.baseType !== "PageviewData" && envelope.baseType !== "EventData") return false;
        if (envelope.baseData) delete envelope.baseData.refUri;
      });
      sdk.trackPageView({
        name: document.title,
        uri: window.location.origin + window.location.pathname,
      });

      if (!window.IntersectionObserver) {
        console.warn("Section analytics requires IntersectionObserver.");
        return;
      }
      const seen = new Set();
      observer = new IntersectionObserver(entries => {
        for (const entry of entries) {
          const section = entry.target.dataset.analyticsSection;
          if (entry.isIntersecting && !seen.has(section) && readConsent() === "granted") {
            seen.add(section);
            sdk.trackEvent({ name: "SectionViewed", properties: { section } });
            observer.unobserve(entry.target);
          }
        }
      }, { threshold: 0.1 });
      document.querySelectorAll("[data-analytics-section]").forEach(section => observer.observe(section));
    } catch (error) {
      if (currentGeneration !== generation) return;
      if (sdk) sdk.config.disableTelemetry = true;
      sdk = undefined;
      console.error("Could not start site analytics:", error);
      status.textContent = "Analytics could not be started. You can try again or decline.";
      panel.hidden = false;
    } finally {
      starting = false;
    }
  }

  document.getElementById("analytics-settings").addEventListener("click", () => {
    panel.hidden = false;
  });
  document.getElementById("analytics-accept").addEventListener("click", () => {
    if (!saveConsent("granted")) return;
    status.textContent = "";
    panel.hidden = true;
    if (!sdk) startAnalytics();
  });
  document.getElementById("analytics-decline").addEventListener("click", () => {
    const saved = saveConsent("denied");
    generation++;
    if (observer) observer.disconnect();
    if (sdk) sdk.config.disableTelemetry = true;
    if (!saved) return;
    if (sdk) {
      window.location.reload();
    } else {
      panel.hidden = true;
    }
  });
  window.addEventListener("storage", event => {
    if (event.key === consentKey && event.newValue !== "granted") {
      generation++;
      if (observer) observer.disconnect();
      if (sdk) {
        sdk.config.disableTelemetry = true;
        window.location.reload();
      }
    }
  });
  const choice = readConsent();
  if (choice === "granted") startAnalytics();
  else if (choice !== "denied") panel.hidden = false;
})();
