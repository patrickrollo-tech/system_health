"""
Website Health Monitor
======================
Add your URLs to the URLS list below, then run:

  python health_monitor.py          # snapshot of all URLs
  python health_monitor.py --live   # refreshes all URLs every 60s

Password is checked once at startup.
"""

import argparse
import getpass
import hashlib
import os
import socket
import ssl
import time
import datetime
import requests


# ---------------------------------------------------------------------------
# PASSWORD SETUP
# ---------------------------------------------------------------------------
# To set your password, run this in a Python shell:
#
#   import hashlib
#   print(hashlib.sha256("your_password_here".encode()).hexdigest())
#
# Paste the resulting hash into the PASSWORD_HASH variable below.
# The plaintext password is never stored — only this hash.

PASSWORD_HASH = "xxxxxxxxxxxxx"  # <-- replace this

# ---------------------------------------------------------------------------
# URLs TO MONITOR
# ---------------------------------------------------------------------------
# Add or remove URLs from this list. They will all be checked in order.

URLS = [
    "https://jarvismd.healthbridgeai.com",
    "https://beau.healthbridgeai.com",
    "https://bekh.healthbridgeai.com",
    "https://besg.healthbridgeai.com"
]


def verify_password():
    attempt = getpass.getpass("Enter password: ")
    hashed = hashlib.sha256(attempt.encode()).hexdigest()
    if hashed != PASSWORD_HASH:
        print("Incorrect password. Exiting.")
        exit(1)


# ---------------------------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------------------------

def check_ssl(hostname):
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
            s.settimeout(5)
            s.connect((hostname, 443))
            cert = s.getpeercert()
            expiry_str = cert["notAfter"]
            expiry = datetime.datetime.strptime(expiry_str, "%b %d %H:%M:%S %Y %Z")
            days_left = (expiry - datetime.datetime.utcnow()).days
            return True, expiry.strftime("%Y-%m-%d"), days_left
    except Exception as e:
        return False, "N/A", "N/A"


def resolve_ip(hostname):
    try:
        return socket.gethostbyname(hostname)
    except Exception:
        return "N/A"


def check_health(url):
    from urllib.parse import urlparse
    parsed = urlparse(url)
    hostname = parsed.hostname

    result = {
        "url": url,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "reachable": False,
        "status_code": "N/A",
        "response_time_ms": "N/A",
        "response_size_bytes": "N/A",
        "ssl_valid": "N/A",
        "ssl_expiry": "N/A",
        "ssl_days_left": "N/A",
        "ip_address": resolve_ip(hostname),
    }

    # SSL
    if parsed.scheme == "https":
        ssl_valid, ssl_expiry, days_left = check_ssl(hostname)
        result["ssl_valid"] = ssl_valid
        result["ssl_expiry"] = ssl_expiry
        result["ssl_days_left"] = days_left
    else:
        result["ssl_valid"] = "N/A (HTTP)"

    # HTTP request
    try:
        start = time.time()
        response = requests.get(url, timeout=10)
        elapsed = time.time() - start

        result["reachable"] = True
        result["status_code"] = response.status_code
        result["response_time_ms"] = round(elapsed * 1000, 1)
        result["response_size_bytes"] = len(response.content)
    except requests.exceptions.ConnectionError:
        result["reachable"] = False
        result["status_code"] = "CONNECTION ERROR"
        result["error"] = "Could not reach the server. The site may be down, the URL may be wrong, or your network may be blocking the connection."
    except requests.exceptions.SSLError:
        result["reachable"] = False
        result["status_code"] = "SSL ERROR"
        result["error"] = "The SSL/HTTPS certificate is invalid, expired, or untrusted. The connection was refused for security reasons."
    except requests.exceptions.Timeout:
        result["reachable"] = False
        result["status_code"] = "TIMEOUT"
        result["error"] = "The server took too long to respond (over 10 seconds). It may be overloaded or unresponsive."
    except requests.exceptions.TooManyRedirects:
        result["reachable"] = False
        result["status_code"] = "REDIRECT LOOP"
        result["error"] = "The URL kept redirecting without ever landing on a final page. This is usually a misconfiguration on the server."
    except requests.exceptions.MissingSchema:
        result["reachable"] = False
        result["status_code"] = "INVALID URL"
        result["error"] = "The URL is missing 'http://' or 'https://'. Check that it is formatted correctly."
    except requests.exceptions.RequestException as e:
        result["reachable"] = False
        result["status_code"] = "REQUEST ERROR"
        result["error"] = f"An unexpected network error occurred: {str(e)}"

    return result


# ---------------------------------------------------------------------------
# DISPLAY
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------


def get_http_status_explanation(code):
    explanations = {
        200: "OK",
        201: "Created",
        301: "Moved Permanently",
        302: "Found",
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        408: "Request Timeout",
        429: "Too Many Requests",
        500: "Internal Server Error",
        502: "Bad Gateway",
        503: "Service Unavailable",
        504: "Gateway Timeout",
    }
    return explanations.get(code, "Unknown Status")

def status_icon(value, good=True):
    if isinstance(value, bool):
        return "✅" if value else "❌"
    return "✅" if good else "⚠️"


def print_report(data):
    print("=" * 55)
    print(f"  🌐 {data['url']}")
    print(f"  Checked at : {data['timestamp']}")
    print("-" * 55)

    reachable = data["reachable"]
    print(f"  Reachable          : {status_icon(reachable)} {reachable}")

    if reachable:
        code = data["status_code"]
        is_success = str(code).startswith("2")
        code_icon = "✅" if is_success else "⚠️"
        if is_success:
            print(f"  HTTP Status        : {code_icon} {code}")
        else:
            explanation = get_http_status_explanation(code)
            print(f"  HTTP Status        : {code_icon} {code} - {explanation}")
        print(f"  Response Time      : ⏱️  {data['response_time_ms']} ms")
        print(f"  Response Size      : 📦 {data['response_size_bytes']} bytes")
    else:
        print(f"  Status             : ❌ {data.get('status_code', 'ERROR')}")
        print(f"  What went wrong    : {data.get('error', 'Unknown error')}")

    print(f"  IP Address         : 🔌 {data['ip_address']}")

    ssl_valid = data["ssl_valid"]
    if isinstance(ssl_valid, bool):
        days = data["ssl_days_left"]
        expiry = data["ssl_expiry"]
        warn = "⚠️" if isinstance(days, int) and days < 30 else "✅"
        icon = warn if ssl_valid else "❌"
        print(f"  SSL Valid          : {icon} {ssl_valid}")
        print(f"  SSL Expiry         : 📅 {expiry} ({days} days left)")
    else:
        print(f"  SSL                : ➖ {ssl_valid}")

    print("=" * 55)


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------

def run_all_checks():
    os.system("cls" if os.name == "nt" else "clear")
    print("\n  🌐 Website Health Monitor")
    print(f"  Checking {len(URLS)} URL(s)...\n")
    for url in URLS:
        data = check_health(url)
        print_report(data)
        print()


def main():
    parser = argparse.ArgumentParser(description="Website Health Monitor")
    parser.add_argument("--live", action="store_true", help="Refresh every 60 seconds")
    args = parser.parse_args()

    verify_password()

    if args.live:
        print("Running in live mode. Refreshing every 60s. Press Ctrl+C to stop.")
        try:
            while True:
                run_all_checks()
                print("  Next refresh in 60s... (Ctrl+C to quit)")
                time.sleep(60)
        except KeyboardInterrupt:
            print("\nMonitor stopped.")
    else:
        run_all_checks()


if __name__ == "__main__":
    main()