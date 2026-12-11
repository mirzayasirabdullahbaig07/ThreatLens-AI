def defang(u):
    return u.replace("http", "hxxp").replace(".", "[.]").replace("`", "%60")

def build(s):
    lines = [f"# ThreatLens investigation #{s['id']}", f"Date: {s['created']}", "",
             f"Target: `{defang(s['url'])}`", f"**{s['level']}**, score {s['score']}/100 (heuristic, not a probability)",
             "", "## Evidence"]
    lines += [f"- {f['title']} (+{f['points']}, {f['source']}): `{defang(f['detail'])}`" for f in s["findings"]] or ["- No indicators triggered."]
    lines += ["", "## Reputation"] + [f"- {k}: {v}" for k, v in s["reputation"].items()]
    if s["redirects"]:
        lines += ["", "## Redirects"] + [f"- `{defang(u)}`" for u in s["redirects"]]
    if "sha256" in s:
        lines += ["", "## File", f"- SHA-256: {s['sha256']}"] + [f"- Link: `{defang(u)}`" for u in s["links"]]
    lines += ["", "## Limitations"] + [f"- {n}" for n in s["limitations"] + ["Static checks cannot prove a link or file is safe."]]
    lines += ["", "## Next steps"] + [f"- {a}" for a in s["actions"]]
    if s.get("ai"):
        lines += ["", "## AI investigation (Groq, may contain errors)", "~~~text", defang(s["ai"]).replace("~~~", ""), "~~~"]
        lines += [f"- Tool call: {t}" for t in s.get("ai_log", [])]
    return "\n".join(lines)
