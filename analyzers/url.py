"""Static URL checks and an SSRF-safe redirect probe."""
import ipaddress, socket
from urllib.parse import urlsplit, urljoin
import urllib3

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "cutt.ly"}
WORDS = ("login", "verify", "secure", "account", "update", "password", "wallet")

def normalize(raw: str) -> str:
    raw = raw.strip()
    if "://" not in raw:
        raw = "https://" + raw
    p = urlsplit(raw)
    host = p.hostname or ""
    p.port  # raises ValueError on a bad port
    if p.scheme not in ("http", "https") or len(raw) > 2048 or any(c.isspace() for c in raw):
        raise ValueError("Enter a valid http or https URL.")
    if "." not in host and ":" not in host:
        raise ValueError("The URL needs a full domain name or IP address.")
    return raw

def _is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False

def finding(title, points, detail, source="URL agent"):
    return {"title": title, "points": points, "detail": detail, "source": source}

def inspect(url: str):
    p = urlsplit(url)
    host = p.hostname.lower().rstrip(".")
    out = []
    if p.scheme != "https":
        out.append(finding("No HTTPS", 15, "Traffic to this address is not encrypted."))
    if _is_ip(host):
        out.append(finding("IP address instead of domain", 30, f"Host is {host}."))
    if p.username is not None:
        out.append(finding("User info in URL", 30, "Text before '@' can disguise the real host."))
    if any(l.startswith("xn--") for l in host.split(".")) or not host.isascii():
        out.append(finding("Internationalized domain", 20, "Can imitate another name with lookalike letters."))
    if host in SHORTENERS:
        out.append(finding("URL shortener", 15, "The destination is hidden."))
    if not _is_ip(host) and host.count(".") >= 4:
        out.append(finding("Many subdomains", 10, host))
    hits = [w for w in WORDS if w in url.lower()]
    if hits:
        out.append(finding("Credential-related words", 10, ", ".join(hits) + " (also common on real sites)."))
    if len(url) > 100:
        out.append(finding("Very long URL", 5, f"{len(url)} characters."))
    return host, out

def _public_ip(host, port):
    ips = [i[4][0] for i in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)]
    if not ips or any(not ipaddress.ip_address(i.split("%")[0]).is_global for i in ips):
        raise PermissionError("Blocked: address is private, local or reserved.")
    return ips[0]

def trace_redirects(url: str, limit: int = 5):
    """Follow redirects without reading bodies. Connects to the validated IP to stop DNS rebinding."""
    chain, error = [url], None
    try:
        for _ in range(limit):
            p = urlsplit(chain[-1])
            if p.scheme not in ("http", "https"):
                raise PermissionError("Blocked: non-web redirect.")
            port = p.port or (443 if p.scheme == "https" else 80)
            if port not in (80, 443):
                raise PermissionError("Blocked: only ports 80 and 443 are probed.")
            ip = _public_ip(p.hostname, port)
            if p.scheme == "https":
                pool = urllib3.HTTPSConnectionPool(ip, port, server_hostname=p.hostname, assert_hostname=p.hostname)
            else:
                pool = urllib3.HTTPConnectionPool(ip, port)
            path = (p.path or "/") + (f"?{p.query}" if p.query else "")
            r = pool.urlopen("GET", path, headers={"Host": p.netloc.split("@")[-1], "User-Agent": "ThreatLens/0.1"},
                             redirect=False, retries=False, timeout=5, preload_content=False)
            status, location = r.status, r.headers.get("Location")
            r.close(); pool.close()
            if status not in (301, 302, 303, 307, 308) or not location:
                break
            chain.append(urljoin(chain[-1], location))
        else:
            error = "Redirect limit reached."
    except PermissionError as e:
        error = str(e)
    except Exception as e:
        error = f"Could not complete the probe ({type(e).__name__})."
    return chain, error
