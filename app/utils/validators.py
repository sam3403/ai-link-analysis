import ipaddress
import socket
from urllib.parse import urlparse



class URLValidationError(ValueError):
    pass



def validate_public_url(url: str) -> str:
    """Reject malformed URLs, credentials, non-web schemes, and private/reserved IP targets."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise URLValidationError("Only http and https URLs are allowed.")
    if not parsed.hostname:
        raise URLValidationError("URL must include a hostname.")
    if parsed.username or parsed.password:
        raise URLValidationError("URLs containing credentials are not allowed.")
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
        raise URLValidationError("Local hostnames are not allowed.")
    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            addresses = {ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host, None)}
        except (socket.gaierror, OSError):
            raise URLValidationError("Hostname could not be resolved.")
    if not addresses:
        raise URLValidationError("Hostname could not be resolved.")
    for addr in addresses:
        if not addr.is_global:
            raise URLValidationError("Private, local, or reserved IP addresses are not allowed.")
    return url
