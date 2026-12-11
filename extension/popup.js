const RISKS = {camera: "The site could capture video.", microphone: "The site could capture audio.",
  location: "The site could learn where you are.", notifications: "The site could send alerts, including misleading ones."};
const STATES = {allow: "Allowed", block: "Blocked", ask: "Asks first"};

chrome.tabs.query({active: true, currentWindow: true}, ([tab]) => {
  const site = document.getElementById("site");
  if (!tab?.url?.startsWith("http")) { site.textContent = "Open a normal website to check it."; return; }
  site.textContent = new URL(tab.url).host;
  for (const [name, risk] of Object.entries(RISKS)) {
    const item = document.createElement("li");
    document.getElementById("list").append(item);
    chrome.contentSettings[name].get({primaryUrl: tab.url}, (r) => {
      item.textContent = `${name}: ${chrome.runtime.lastError ? "Unavailable" : STATES[r.setting] ?? r.setting}`;
      const note = document.createElement("small");
      note.textContent = risk;
      item.append(note);
    });
  }
});
