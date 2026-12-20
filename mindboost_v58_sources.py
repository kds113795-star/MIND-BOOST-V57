from urllib.parse import urlsplit

def source_host(url):
    try:
        p = urlsplit(url)
        h = p.hostname
        if p.scheme != "https" or not h or "." not in h:
            return None
        if p.username or p.password or p.port not in (443, None):
            return None
        if any(c.isspace() for c in url):
            return None
        return h.removeprefix("www.")
    except (ValueError, TypeError, AttributeError):
        return None

def check_sources(candidate):
    sources = candidate.get("sources", [])
    hosts = set()
    errors = []
    if not isinstance(sources, list):
        errors.append("Liste invalide")
        sources = []
    for s in sources:
        if not isinstance(s, dict):
            errors.append("Source invalide")
            continue
        h = source_host(s.get("url"))
        if not h or not all(isinstance(s.get(k), str) and s[k].strip() for k in ("title", "publisher", "claim")):
            errors.append("Reference incomplete")
        else:
            hosts.add(h)
    status = "SOURCES_INVALIDES" if errors else "SOURCES_A_COMPLETER" if len(hosts) < 2 else "SOURCES_A_EXAMINER"
    return dict(candidate, source_status=status,
                source_hosts=sorted(hosts),
                source_errors=errors,
                sources_verified=False,
                production_allowed=False,
                human_approval_required=True)
