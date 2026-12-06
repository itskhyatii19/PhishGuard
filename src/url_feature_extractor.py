import whois
from datetime import datetime, timezone
import re
import socket
import ipaddress
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin


SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl",
    "is.gd", "buff.ly", "ow.ly", "cutt.ly",
    "rebrand.ly", "shorturl.at"
}


FEATURE_ORDER = [
    "having_IP_Address", "URL_Length", "Shortining_Service",
    "having_At_Symbol", "double_slash_redirecting",
    "Prefix_Suffix", "having_Sub_Domain", "SSLfinal_State",
    "Domain_registeration_length", "Favicon", "port",
    "HTTPS_token", "Request_URL", "URL_of_Anchor",
    "Links_in_tags", "SFH", "Submitting_to_email",
    "Abnormal_URL", "Redirect", "on_mouseover",
    "RightClick", "popUpWidnow", "Iframe", "age_of_domain",
    "DNSRecord", "web_traffic", "Page_Rank", "Google_Index",
    "Links_pointing_to_page", "Statistical_report"
]


def extract_url_features(url):

    url = url.strip()

    if not url:
        raise ValueError("Please enter a website URL.")

    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url

    parsed = urlparse(url)
    hostname = parsed.hostname

    if not hostname:
        raise ValueError("Invalid website URL.")

    hostname = hostname.lower()
    domain = hostname

    # Basic registered-domain approximation
    parts = hostname.split(".")
    if len(parts) >= 2:
        domain = ".".join(parts[-2:])

    features = {}

    # 1. IP Address
    try:
        ipaddress.ip_address(hostname)
        features["having_IP_Address"] = -1
    except ValueError:
        features["having_IP_Address"] = 1

    # 2. URL Length
    length = len(url)
    features["URL_Length"] = (
        1 if length < 54 else
        0 if length <= 75 else -1
    )

    # 3. Shortening Service
    features["Shortining_Service"] = (
        -1 if any(
            hostname == s or hostname.endswith("." + s)
            for s in SHORTENERS
        ) else 1
    )

    # 4. @ Symbol
    features["having_At_Symbol"] = (
        -1 if "@" in url else 1
    )

    # 5. Double Slash Redirecting
    features["double_slash_redirecting"] = (
        -1 if url.find("//", 8) != -1 else 1
    )

    # 6. Prefix Suffix
    features["Prefix_Suffix"] = (
        -1 if "-" in domain else 1
    )

    # 7. Subdomain
    try:
        ipaddress.ip_address(hostname)
        dots = 0
    except ValueError:
        dots = hostname.count(".")

    features["having_Sub_Domain"] = (
        1 if dots <= 1 else
        0 if dots == 2 else -1
    )

    # 8. SSL final state
    features["SSLfinal_State"] = (
        1 if parsed.scheme == "https" else -1
    )

   # 9. Domain Registration Length
# 1 = registered for more than one year
# -1 = expires within one year

# 24. Age of Domain
# 1 = older than six months
# -1 = six months old or newer

    try:
        domain_data = whois.whois(domain)

        creation = domain_data.creation_date
        expiry = domain_data.expiration_date

        if isinstance(creation, list):
           creation = min(d for d in creation if d)

        if isinstance(expiry, list):
           expiry = max(d for d in expiry if d)

        now = datetime.now(timezone.utc)

        def make_aware(date):
           if date.tzinfo is None:
               return date.replace(tzinfo=timezone.utc)
           return date

        if creation:
           creation = make_aware(creation)
           age_days = (now - creation).days
           features["age_of_domain"] = (
               1 if age_days > 180 else -1
        )
        else:
           features["age_of_domain"] = None

        if expiry:
            expiry = make_aware(expiry)
            remaining_days = (expiry - now).days
            features["Domain_registeration_length"] = (
               1 if remaining_days > 365 else -1
           )
        else:
           features["Domain_registeration_length"] = None

    except Exception:
        features["Domain_registeration_length"] = None
        features["age_of_domain"] = None

    # 10. Favicon
    features["Favicon"] = None

    # 11. Port
    try:
        port = parsed.port
        features["port"] = (
            -1 if port is not None and port not in (80, 443)
            else 1
        )
    except ValueError:
        features["port"] = -1

    # 12. HTTPS token in domain
    features["HTTPS_token"] = (
        -1 if "https" in hostname else 1
    )

    # Fetch webpage
    response = None
    soup = None

    try:
        response = requests.get(
            url,
            timeout=7,
            headers={"User-Agent": "Mozilla/5.0"},
            allow_redirects=True
        )
        soup = BeautifulSoup(response.text, "html.parser")
    except requests.RequestException:
        pass

    # 8. Improve SSL result using actual HTTPS request
    if response is not None and parsed.scheme == "https":
        features["SSLfinal_State"] = 1
    elif response is None and parsed.scheme == "https":
        features["SSLfinal_State"] = -1

    # 10. Favicon
    if soup:
        icon = soup.find(
            "link",
            rel=lambda value: value and "icon" in str(value).lower()
        )

        if icon and icon.get("href"):
            icon_url = urlparse(
                urljoin(url, icon["href"])
            )

            features["Favicon"] = (
                1 if icon_url.hostname == hostname else -1
            )
        else:
            features["Favicon"] = 1
    else:
        features["Favicon"] = None

    # 13. Request URL
    if soup:
        resources = soup.find_all(
            ["img", "audio", "video", "source"]
        )

        external = sum(
            1 for tag in resources
            if tag.get("src") and
            urlparse(urljoin(url, tag["src"])).hostname
            not in [hostname, None]
        )

        ratio = external / len(resources) if resources else 0

        features["Request_URL"] = (
            1 if ratio < 0.22 else
            0 if ratio <= 0.61 else -1
        )
    else:
        features["Request_URL"] = None

    # 14. URL of Anchor
    if soup:
        anchors = soup.find_all("a", href=True)

        external = sum(
            1 for a in anchors
            if urlparse(urljoin(url, a["href"])).hostname
            not in [hostname, None]
        )

        ratio = external / len(anchors) if anchors else 0

        features["URL_of_Anchor"] = (
            1 if ratio < 0.31 else
            0 if ratio <= 0.67 else -1
        )
    else:
        features["URL_of_Anchor"] = None

    # 15. Links in Tags
    if soup:
        tags = soup.find_all(["meta", "script", "link"])

        external = sum(
            1 for tag in tags
            if (tag.get("src") or tag.get("href"))
            and urlparse(
                urljoin(url, tag.get("src") or tag.get("href"))
            ).hostname not in [hostname, None]
        )

        ratio = external / len(tags) if tags else 0

        features["Links_in_tags"] = (
            1 if ratio < 0.17 else
            0 if ratio <= 0.81 else -1
        )
    else:
        features["Links_in_tags"] = None

    # 16. Server Form Handler
    if soup:
        forms = soup.find_all("form")

        if not forms:
            features["SFH"] = 1
        else:
            action = forms[0].get("action", "").strip()

            if not action or action.lower() == "about:blank":
                features["SFH"] = -1
            else:
                action_host = urlparse(
                    urljoin(url, action)
                ).hostname

                features["SFH"] = (
                    1 if action_host == hostname else 0
                )
    else:
        features["SFH"] = None

    # 17. Submitting to Email
    if soup:
        features["Submitting_to_email"] = (
            -1 if any(
                "mailto:" in f.get("action", "").lower()
                for f in soup.find_all("form")
            ) else 1
        )
    else:
        features["Submitting_to_email"] = None

    # 18. Abnormal URL
    features["Abnormal_URL"] = (
        1 if hostname in url else -1
    )

    # 19. Redirect
    features["Redirect"] = (
        0 if response and len(response.history) > 1 else 1
    ) if response else None

    # 20. On Mouseover
    if soup:
        features["on_mouseover"] = (
            -1 if soup.find(attrs={"onmouseover": True})
            else 1
        )
    else:
        features["on_mouseover"] = None

    # 21. Right Click
    if soup:
        html = str(soup).lower()
        features["RightClick"] = (
            -1 if "event.button==2" in html or
            "contextmenu" in html else 1
        )
    else:
        features["RightClick"] = None

    # 22. Popup Window
    if soup:
        features["popUpWidnow"] = (
            -1 if "window.open" in str(soup).lower()
            else 1
        )
    else:
        features["popUpWidnow"] = None

    # 23. Iframe
    if soup:
        features["Iframe"] = (
            -1 if soup.find("iframe") else 1
        )
    else:
        features["Iframe"] = None

    # 24. Age of Domain
    #features["age_of_domain"] = None

    # 25. DNS Record
    try:
        socket.gethostbyname(hostname)
        features["DNSRecord"] = 1
    except (socket.gaierror, OSError):
        features["DNSRecord"] = -1

    # 26. Web Traffic
    features["web_traffic"] = None

    # 27. Page Rank
    features["Page_Rank"] = None

    # 28. Google Index
    features["Google_Index"] = None

    # 29. Links Pointing to Page
    features["Links_pointing_to_page"] = None

    # 30. Statistical Report
    features["Statistical_report"] = None

    # Enforce exact model feature order
    return {
        feature: features[feature]
        for feature in FEATURE_ORDER
    }
