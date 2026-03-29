"""
Upstox OAuth Token Helper
Run this script once to generate your access token.

Usage:
    python get_upstox_token.py --api-key YOUR_KEY --api-secret YOUR_SECRET
"""

import argparse
import requests
import webbrowser
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

REDIRECT_URI = "http://localhost:8080"
AUTH_CODE = None


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global AUTH_CODE
        params = parse_qs(urlparse(self.path).query)
        AUTH_CODE = params.get("code", [None])[0]
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"""
        <html><body style="font-family:monospace;background:#080c12;color:#00ff88;
        display:flex;align-items:center;justify-content:center;height:100vh;margin:0;font-size:1.2rem;">
        <div>&#10003; Authorization successful! You can close this window and return to the terminal.</div>
        </body></html>""")

    def log_message(self, format, *args):
        pass  # Suppress request logging


def get_token(api_key: str, api_secret: str) -> str:
    global AUTH_CODE

    # Step 1: Build auth URL
    auth_url = (
        f"https://api.upstox.com/v2/login/authorization/dialog"
        f"?response_type=code"
        f"&client_id={api_key}"
        f"&redirect_uri={REDIRECT_URI}"
    )

    # Step 2: Start local callback server
    server = HTTPServer(("localhost", 8080), CallbackHandler)
    t = threading.Thread(target=server.handle_request)
    t.daemon = True
    t.start()

    print(f"\n🔗 Opening browser for Upstox authorization...")
    print(f"   If browser doesn't open, visit:\n   {auth_url}\n")
    webbrowser.open(auth_url)

    t.join(timeout=120)

    if not AUTH_CODE:
        print("❌ No authorization code received. Did you complete the login?")
        return ""

    print(f"✅ Got authorization code: {AUTH_CODE[:8]}...")

    # Step 3: Exchange code for token
    token_url = "https://api.upstox.com/v2/login/authorization/token"
    resp = requests.post(token_url, data={
        "code": AUTH_CODE,
        "client_id": api_key,
        "client_secret": api_secret,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    })

    if resp.status_code == 200:
        data = resp.json()
        token = data.get("access_token", "")
        print(f"\n✅ ACCESS TOKEN (expires in 24h):\n")
        print(f"   {token}\n")
        print("📋 Copy this token and paste it in the StockSage sidebar.")
        return token
    else:
        print(f"❌ Token exchange failed: {resp.status_code} — {resp.text}")
        return ""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Get Upstox OAuth access token")
    parser.add_argument("--api-key", required=True, help="Upstox API Key")
    parser.add_argument("--api-secret", required=True, help="Upstox API Secret")
    args = parser.parse_args()

    get_token(args.api_key, args.api_secret)
