# Website Health Monitor

A Python script to monitor the health and availability of websites, including SSL certificate checks, HTTP status, response times, and more.

## Features

- **Reachability Check**: Verifies if websites are accessible.
- **HTTP Status Monitoring**: Checks response codes and handles various errors (timeouts, SSL issues, redirects, etc.).
- **Response Metrics**: Measures response time and content size.
- **SSL Certificate Validation**: Checks SSL validity and expiry dates for HTTPS sites.
- **IP Resolution**: Displays the IP address of the hostname.
- **Live Mode**: Continuous monitoring with automatic refreshes every 60 seconds.
- **Password Protection**: Secure access with hashed password verification.

## Requirements

- Python 3.7 or higher
- Required packages: `requests`

## Installation

1. Clone or download the script to your local machine.
2. Install dependencies:
   ```
   pip install requests
   ```

## Setup

### Password Configuration

The script requires a password for access. To set it up:

1. Run the following in a Python shell to generate a hash:
   ```python
   import hashlib
   print(hashlib.sha256("your_password_here".encode()).hexdigest())
   ```
2. Replace `"Your Hash Here"` in the script with the generated hash.

### URL Configuration

Edit the `URLS` list in the script to include the websites you want to monitor:

```python
URLS = [
    "https://example.com",
    "https://another-site.com"
]
```

## Usage

### One-Time Check
Run a single health check for all configured URLs:
```
python system-health.py
```

### Live Monitoring
Run continuous monitoring that refreshes every 60 seconds:
```
python system-health.py --live
```
Press `Ctrl+C` to stop live mode.

## Output

The script displays a formatted report for each URL, including:
- Reachability status
- HTTP status code
- Response time and size
- SSL certificate details (for HTTPS)
- IP address
- Error details (if any)

Example output:
```
=======================================================
  🌐 https://example.com
  Checked at : 2023-10-01 12:00:00
-------------------------------------------------------
  Reachable          : ✅ True
  HTTP Status        : ✅ 200
  Response Time      : ⏱️  150.5 ms
  Response Size      : 📦 2048 bytes
  IP Address         : 🔌 93.184.216.34
  SSL Valid          : ✅ True
  SSL Expiry         : 📅 2024-01-01 (90 days left)
=======================================================
```

## Troubleshooting

- **Password Issues**: Ensure the password hash is correctly set. Regenerate if needed.
- **Network Errors**: Check your internet connection and firewall settings.
- **SSL Warnings**: For sites with SSL issues, the script will report details. Ensure certificates are valid.
- **Timeouts**: Increase the timeout value in the script if needed (currently set to 10 seconds).
- **Deprecation Warnings**: Update `datetime.datetime.utcnow()` to `datetime.datetime.now(datetime.UTC)` for Python 3.12+ compatibility.

## License

This script is provided as-is for personal use. Modify and distribute at your own risk.