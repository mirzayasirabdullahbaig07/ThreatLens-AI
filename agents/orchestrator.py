"""Runs the URL and threat intelligence agents and correlates their evidence."""
from analyzers import url as ua
from intel import reputation
from scoring import risk

def investigate(raw, probe=True):
    url = ua.normalize(raw)
    host, findings = ua.inspect(url)
    chain, probe_error = ua.trace_redirects(url) if probe else ([url], "Skipped by user.")
    if len(chain) > 1:
        final_host, extra = ua.inspect(chain[-1])
        if final_host != host:
            findings.append(ua.finding("Redirects to another host", 15, f"{host} to {final_host}"))
        seen = {f["title"] for f in findings}
        findings += [f for f in extra if f["title"] not in seen]
    reputations, notes = {}, []
    for name, lookup in (("VirusTotal", reputation.virustotal), ("Safe Browsing", reputation.safe_browsing)):
        results = [lookup(u) for u in dict.fromkeys([url, chain[-1]])]
        reputations[name] = " | final: ".join(s for s, _ in results)
        best = max((f for _, f in results), key=lambda f: sum(x["points"] for x in f))
        findings += best
        if any(s.startswith(("Not configured", "Lookup failed", "No existing")) for s, _ in results):
            notes.append(f"{name} coverage is incomplete.")
    flagged = {f["source"] for f in findings if f["source"] != "URL agent"}
    if len(flagged) == 1:
        notes.append(f"Only {flagged.pop()} flagged this among reputation sources; review manually.")
    if probe_error:
        notes.append("Redirect probe: " + probe_error)
    score, level = risk.assess(findings)
    return {"url": url, "host": host, "score": score, "level": level, "findings": findings,
            "redirects": chain, "reputation": reputations, "limitations": notes, "actions": risk.actions(level)}

def investigate_document(name, data):
    from analyzers import document
    d = document.analyze(name, data)
    status, hits = reputation.virustotal_file(d["sha256"])
    findings = d["findings"] + hits
    score, level = risk.assess(findings)
    notes = d["limitations"] + ["No indicators does not mean the file is malware-free."]
    if status.startswith(("Not configured", "Lookup failed", "No existing")):
        notes.append("VirusTotal coverage is incomplete.")
    steps = {"High Risk": ["Do not open the file.", "Send it to your security team."],
             "Suspicious": ["Confirm with the sender through a separate channel.", "Do not enable macros or editing."],
             "Low Risk": ["Keep macros disabled and your reader updated."]}[level]
    return {**d, "url": name, "host": name, "score": score, "level": level, "findings": findings,
            "redirects": [], "reputation": {"VirusTotal (file hash)": status}, "limitations": notes, "actions": steps}
