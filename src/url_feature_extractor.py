
import re
import ipaddress
from urllib.parse import urlparse


SHORTENING_SERVICES = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "buff.ly",
    "ow.ly",
    "cutt.ly",
    "rebrand.ly",
    "shorturl.at"
}


def extract_url_features(url):

    url = url.strip()

    if not url:
        raise ValueError("Please enter a website URL.")

    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url

    parsed = urlparse(url)

    hostname = parsed.hostname

    if not hostname:
        raise ValueError("Invalid website URL.")

    hostname = hostname.lower()

    # 1. IP Address
    try:
        ipaddress.ip_address(hostname)
        having_ip = -1
    except ValueError:
        having_ip = 1

    # 2. URL Length
    length = len(url)

    if length < 54:
        url_length = 1
    elif length <= 75:
        url_length = 0
    else:
        url_length = -1

    # 3. URL Shortening Service
    shortener = any(
        hostname == domain or hostname.endswith("." + domain)
        for domain in SHORTENING_SERVICES
    )

    shortening_service = -1 if shortener else 1

    # 4. @ Symbol
    having_at = -1 if "@" in url else 1

    # 5. Double Slash Redirecting
    path_position = url.find("//", 8)

    double_slash = -1 if path_position != -1 else 1

    # 6. Prefix Suffix
    prefix_suffix = -1 if "-" in hostname else 1

    # 7. Subdomain
    try:
        ipaddress.ip_address(hostname)
        dot_count = 0
    except ValueError:
        dot_count = hostname.count(".")

    if dot_count <= 1:
        subdomain = 1
    elif dot_count == 2:
        subdomain = 0
    else:
        subdomain = -1

    # 8. Port
    try:
        port = parsed.port
    except ValueError:
        raise ValueError("Invalid port in URL.")

    if port is None or port in (80, 443):
        port_feature = 1
    else:
        port_feature = -1

    # 9. HTTPS Token in Domain
    https_token = -1 if "https" in hostname else 1

    features = {
        "having_IP_Address": having_ip,
        "URL_Length": url_length,
        "Shortining_Service": shortening_service,
        "having_At_Symbol": having_at,
        "double_slash_redirecting": double_slash,
        "Prefix_Suffix": prefix_suffix,
        "having_Sub_Domain": subdomain,
        "port": port_feature,
        "HTTPS_token": https_token
    }

    return features
