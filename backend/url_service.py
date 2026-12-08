
import socket
import ipaddress
from urllib.parse import urlparse, urljoin

import requests
import trafilatura
from trafilatura import extract_metadata


def validate_public_url(url):
    """Validate URL and reject private or local network destinations."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please provide a valid article URL.")

    url = url.strip()
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Invalid URL. Please check the address.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not allowed.")

    hostname = parsed.hostname.lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local URLs are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname, None, type=socket.SOCK_STREAM
        )

        if not addresses:
            raise ValueError("Unable to resolve website address.")

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or local network URLs are not allowed."
                )

    except socket.gaierror:
        raise ValueError("Unable to find the website.")

    return url


def extract_article(url):
    """Download and extract the main article content."""

    try:
        current_url = validate_public_url(url)

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "en-US,en;q=0.9"
        }

        with requests.Session() as session:
            session.trust_env = False

            for attempt in range(5):
                current_url = validate_public_url(current_url)

                response = session.get(
                    current_url,
                    headers=headers,
                    timeout=(5, 20),
                    allow_redirects=False,
                    stream=True
                )

                if response.is_redirect:
                    location = response.headers.get("Location")
                    response.close()

                    if not location:
                        raise ValueError("Invalid website redirect.")

                    current_url = urljoin(current_url, location)
                    continue

                if response.status_code != 200:
                    status = response.status_code
                    response.close()

                    raise ValueError(
                        f"Website returned status {status}. "
                        "Try another article URL."
                    )

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" not in content_type:
                    response.close()
                    raise ValueError(
                        "The provided URL is not an HTML article."
                    )

                chunks = []
                total_size = 0
                max_size = 3 * 1024 * 1024

                try:
                    for chunk in response.iter_content(8192):
                        if not chunk:
                            continue

                        total_size += len(chunk)

                        if total_size > max_size:
                            raise ValueError(
                                "Article webpage is too large."
                            )

                        chunks.append(chunk)
                finally:
                    response.close()

                html = b"".join(chunks)

                extracted = trafilatura.extract(
                    html,
                    include_comments=False,
                    include_tables=True,
                    favor_precision=True
                )

                # Fallback: try recall-focused extraction.
                if not extracted or len(extracted.strip()) < 100:
                    extracted = trafilatura.extract(
                        html,
                        include_comments=False,
                        include_tables=True,
                        favor_recall=True
                    )

                metadata = extract_metadata(html)

                if not extracted or len(extracted.strip()) < 100:
                    raise ValueError(
                        "Could not extract enough article text. "
                        "The website may block automated access."
                    )

                title = (
                    metadata.title
                    if metadata and metadata.title
                    else "Untitled Article"
                )

                return {
                    "success": True,
                    "url": current_url,
                    "title": title,
                    "text": extracted.strip(),
                    "word_count": len(extracted.split())
                }

            raise ValueError("Too many website redirects.")

    except requests.Timeout:
        return {
            "success": False,
            "error": "The website took too long to respond."
        }

    except requests.RequestException as error:
        print("Website Request Error:", error)
        return {
            "success": False,
            "error": "Unable to access this website."
        }

    except ValueError as error:
        return {
            "success": False,
            "error": str(error)
        }

    except Exception as error:
        print("Article Extraction Error:", error)
        return {
            "success": False,
            "error": "Unable to extract the article."
        }
