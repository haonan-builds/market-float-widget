import contextlib
import datetime
import itertools
import json
import os
import socket
import ssl
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

state = threading.local()
ids = itertools.count(1)
lock = threading.Lock()

def event(stage, context=None, **fields):
    path = os.environ.get("MFW_REQUEST_LOG")
    context = context or getattr(state, "context", None)
    if not path or not context:
        return
    row = {**context, "stage": stage, "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), **fields}
    row["elapsed_ms"] = round((time.monotonic() - row.pop("started")) * 1000)
    try:
        with lock, Path(path).open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(row, ensure_ascii=True) + "\n")
    except OSError:
        pass

def begin(kind, **fields):
    context = dict(id=next(ids), kind=kind, started=time.monotonic(), **fields)
    event("submitted", context)
    return context

@contextlib.contextmanager
def bind(context):
    previous = getattr(state, "context", None)
    state.context = context
    try:
        yield
    finally:
        state.context = previous

def reason(error):
    if isinstance(error, urllib.error.HTTPError):
        return f"HTTP {error.code}"
    inner = getattr(error, "reason", error)
    for cls, label in ((socket.gaierror, "DNS"), (ssl.SSLCertVerificationError, "TLS certificate"),
                       (ssl.SSLError, "TLS"), (TimeoutError, "timeout"),
                       (ConnectionError, "TCP connection"), (json.JSONDecodeError, "invalid JSON"),
                       (UnicodeError, "invalid encoding")):
        if isinstance(inner, cls):
            return label
    return type(inner).__name__ if isinstance(inner, BaseException) else "transport error"

def proxy_shape():
    import winreg
    fields = {}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings") as key:
            for name in ("ProxyEnable", "AutoConfigURL", "ProxyServer"):
                try:
                    fields[name] = winreg.QueryValueEx(key, name)[0]
                except OSError:
                    pass
    except OSError:
        return {"registry_access": False}
    raw = str(fields.get("ProxyServer", ""))
    return dict(registry_access=True, static_enabled=bool(fields.get("ProxyEnable")),
                pac_configured=bool(fields.get("AutoConfigURL")),
                static_shape=("per_protocol" if "=" in raw or ";" in raw else "single") if raw else "absent",
                static_keys=[name for name in ("http", "https", "socks", "ftp")
                             if any(part.partition("=")[0].strip().lower() == name and "=" in part
                                    for part in raw.split(";"))])

from proxy_route import open_https

def read_json(request, timeout):
    host = urlsplit(request.full_url).hostname
    if getattr(state, "context", None):
        env = urllib.request.getproxies_environment()
        proxy = urllib.request.getproxies().get("https")
        try:
            scheme = urlsplit(proxy if "://" in proxy else "http://" + proxy).scheme if proxy else None
        except ValueError:
            scheme = "invalid"
        event("http_start", host=host, endpoint=urlsplit(request.full_url).path,
              proxy_source="environment" if env else "windows_registry",
              https_proxy=bool(proxy), proxy_scheme=scheme, bypass=urllib.request.proxy_bypass(host),
              socket_timeout_s=timeout, static_proxy=proxy_shape())
    stage = "http_open"
    try:
        with open_https(request, timeout, event) as response:
            event("http_headers", status=response.status)
            stage = "body_read"
            body = response.read()
            event("body_read", bytes=len(body))
        stage = "json_parse"
        result = json.loads(body)
        event("json_parsed", count=len(result) if isinstance(result, (list, dict)) else None)
        return result
    except Exception as error:
        context = getattr(state, "context", None)
        if context is not None:
            context["failure"] = reason(error)
        event("request_failed", failed_stage=stage, error=type(error).__name__, reason=reason(error),
              status=getattr(error, "code", None), inner_type=type(getattr(error, "reason", error)).__name__,
              errno=getattr(getattr(error, "reason", error), "errno", None),
              winerror=getattr(getattr(error, "reason", error), "winerror", None))
        raise

