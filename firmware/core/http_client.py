import usocket
import ujson

try:
    import ussl
except Exception:
    ussl = None


def _parse_url(url):
    if "://" not in url:
        raise ValueError("Invalid URL: {}".format(url))
    scheme, rest = url.split("://", 1)
    host_port, path = (rest.split("/", 1) + [""])[:2]
    path = "/" + path

    if ":" in host_port:
        host, port_s = host_port.rsplit(":", 1)
        port = int(port_s)
    else:
        host = host_port
        port = 443 if scheme == "https" else 80
    return scheme, host, port, path


def get_json(url, headers=None):
    return get_json_with_timeout(url, headers=headers, timeout_ms=2000)


def get_json_with_timeout(url, headers=None, timeout_ms=2000):
    scheme, host, port, path = _parse_url(url)
    if headers is None:
        headers = {}

    addr = usocket.getaddrinfo(host, port)[0][-1]
    s = usocket.socket()
    try:
        try:
            # MicroPython expects seconds for socket timeout.
            s.settimeout(max(1, int(timeout_ms // 1000)))
        except Exception:
            pass
        s.connect(addr)
        if scheme == "https":
            if ussl is None:
                raise ValueError("HTTPS requested but ussl unavailable")
            s = ussl.wrap_socket(s, server_hostname=host)
            try:
                s.settimeout(max(1, int(timeout_ms // 1000)))
            except Exception:
                pass

        req = "GET {} HTTP/1.1\r\nHost: {}\r\nConnection: close\r\n".format(path, host)
        for k, v in headers.items():
            req += "{}: {}\r\n".format(k, v)
        req += "\r\n"
        s.send(req.encode())

        chunks = []
        while True:
            data = s.recv(512)
            if not data:
                break
            chunks.append(data)
    finally:
        s.close()

    raw = b"".join(chunks)
    if b"\r\n\r\n" not in raw:
        raise ValueError("Malformed HTTP response from {}".format(url))
    head, body = raw.split(b"\r\n\r\n", 1)
    status_line = head.split(b"\r\n", 1)[0]
    try:
        status = int(status_line.split()[1])
    except Exception:
        status = 0

    if status < 200 or status >= 300:
        raise ValueError("HTTP {} for {}".format(status, url))

    return ujson.loads(body.decode())
