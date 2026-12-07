import base64
import re
import socket
import urllib.request as web
from urllib.parse import unquote, urlsplit

import winreg


def static_rules():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
            if winreg.QueryValueEx(key, "ProxyEnable")[0]:
                return str(winreg.QueryValueEx(key, "ProxyOverride")[0])
    except OSError:
        pass
    return ""


def match_rules(host, rules):
    """Return legacy and sanitized first match categories, without returning rule text."""
    if not rules:
        return None, None
    # Empty overrides never participate in routing, so they need no DNS lookup.
    if not any(rule.strip() for rule in rules.split(";")):
        return ("empty" if "" in rules.split(";") else None), None
    names = [("hostname", host)]
    for category, resolve in (("ipv4", socket.gethostbyname), ("canonical", socket.getfqdn)):
        try:
            value = resolve(host)
        except OSError:
            continue
        if value != host:
            names.append((category, value))
    first = effective = None
    for rule in rules.split(";"):
        if not rule.strip():
            if not rule and first is None:
                first = "empty"
            continue
        if rule == "<local>" and "." not in host:
            category = "other"
        else:
            pattern = rule.replace(".", r"\.").replace("*", ".*").replace("?", ".")
            category = next((kind for kind, value in names if re.match(pattern, value, re.I)), None)
        if category:
            effective = category
            break
    return first or effective, effective


def open_https(request, timeout, event):
    proxies = web.getproxies()
    from_env = bool(web.getproxies_environment())
    rules = static_rules() if not from_env else ""

    class Proxy(web.ProxyHandler):
        def proxy_open(self, req, proxy, protocol):
            host = urlsplit(req.full_url).hostname
            if protocol != "https" or from_env or urlsplit(proxy).scheme != "http":
                return super().proxy_open(req, proxy, protocol)
            legacy, effective = match_rules(host, rules)
            event("proxy_decision", proxy_bypass=bool(effective),
                  legacy_match=legacy, effective_match=effective,
                  empty_rule_ignored=legacy == "empty")
            if effective:
                return None
            endpoint = urlsplit(proxy)
            if endpoint.username and endpoint.password:
                login = unquote(endpoint.username) + ":" + unquote(endpoint.password)
                token = base64.b64encode(login.encode()).decode("ascii")
                req.add_header("Proxy-authorization", "Basic " + token)
            req.set_proxy(unquote(endpoint.netloc.rsplit("@", 1)[-1]), "http")

    class HTTPS(web.HTTPSHandler):
        def https_open(self, req):
            route = "proxy" if req._tunnel_host or req.has_proxy() else "direct"
            event("connection_target", route=route, target="proxy" if route == "proxy" else "origin")
            return super().https_open(req)

    return web.build_opener(Proxy(proxies), HTTPS()).open(request, timeout=timeout)
