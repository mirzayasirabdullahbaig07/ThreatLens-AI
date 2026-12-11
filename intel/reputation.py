"""VirusTotal v3 and Google Safe Browsing v4 lookups. Each returns (status, findings)."""
import base64, os
import requests
from analyzers.url import finding

def virustotal(url):
    key = os.getenv("VIRUSTOTAL_API_KEY")
    if not key:
        return "Not configured", []
    try:
        uid = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
        r = requests.get(f"https://www.virustotal.com/api/v3/urls/{uid}", headers={"x-apikey": key}, timeout=10)
        if r.status_code == 404:
            return "No existing report (unknown, not proven safe)", []
        r.raise_for_status()
        s = r.json()["data"]["attributes"]["last_analysis_stats"]
        bad, sus = s.get("malicious", 0), s.get("suspicious", 0)
        status = f"{bad} malicious, {sus} suspicious of {sum(s.values())} engines"
        pts = 60 if bad >= 3 else 30 if bad else 15 if sus else 0
        return status, [finding("VirusTotal detections", pts, status, "VirusTotal")] if pts else []
    except Exception as e:
        return f"Lookup failed ({type(e).__name__})", []

def safe_browsing(url):
    key = os.getenv("SAFE_BROWSING_API_KEY")
    if not key:
        return "Not configured", []
    body = {"client": {"clientId": "threatlens", "clientVersion": "0.1"}, "threatInfo": {
        "threatTypes": ["MALWARE", "SOCIAL_ENGINEERING", "UNWANTED_SOFTWARE"],
        "platformTypes": ["ANY_PLATFORM"], "threatEntryTypes": ["URL"], "threatEntries": [{"url": url}]}}
    try:
        r = requests.post("https://safebrowsing.googleapis.com/v4/threatMatches:find",
                          headers={"x-goog-api-key": key}, json=body, timeout=10)
        r.raise_for_status()
        kinds = sorted({m["threatType"] for m in r.json().get("matches", [])})
        if not kinds:
            return "No match (not proof of safety)", []
        return ", ".join(kinds), [finding("Google Safe Browsing match", 70, ", ".join(kinds), "Safe Browsing")]
    except Exception as e:
        return f"Lookup failed ({type(e).__name__})", []

def virustotal_file(sha256):
    """Hash lookup only: the file itself is never uploaded."""
    key = os.getenv("VIRUSTOTAL_API_KEY")
    if not key:
        return "Not configured", []
    try:
        r = requests.get(f"https://www.virustotal.com/api/v3/files/{sha256}", headers={"x-apikey": key}, timeout=10)
        if r.status_code == 404:
            return "No existing report (unknown, not proven safe)", []
        r.raise_for_status()
        s = r.json()["data"]["attributes"]["last_analysis_stats"]
        bad = s.get("malicious", 0)
        status = f"{bad} engines report it as malicious"
        return status, [finding("VirusTotal detections", 60 if bad >= 3 else 30, status, "VirusTotal")] if bad else []
    except Exception as e:
        return f"Lookup failed ({type(e).__name__})", []
