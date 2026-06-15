import base64
import json
import os
import hashlib
import requests
import webbrowser
import urllib.parse
import sys

# Define constants
CLIENT_ID = 'ownerapi'
REDIRECT_URI = 'tesla://auth/callback'
AUTH_URL = 'https://auth.tesla.com/oauth2/v3/authorize'
TOKEN_URL = 'https://auth.tesla.com/oauth2/v3/token'
SCOPE = 'openid email offline_access'
CODE_CHALLENGE_METHOD = 'S256'

def color_text(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

def print_banner(title):
    print(color_text("=" * 60, "96"))
    print(color_text(f"{title:^60}", "97"))
    print(color_text("=" * 60, "96"))

def generate_code_verifier_and_challenge():
    code_verifier = base64.urlsafe_b64encode(os.urandom(32)).rstrip(b'=').decode('utf-8')
    code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode('utf-8')).digest()).rstrip(
        b'=').decode('utf-8')
    return code_verifier, code_challenge

def main():
    print_banner("TESLA OAUTH TOKEN GENERATOR")
    print()
    
    # Generate PKCE verifier and challenge
    code_verifier, code_challenge = generate_code_verifier_and_challenge()
    state = os.urandom(16).hex()
    
    # Prepare URL
    auth_params = {
        'client_id': CLIENT_ID,
        'redirect_uri': REDIRECT_URI,
        'response_type': 'code',
        'scope': SCOPE,
        'state': state,
        'code_challenge': code_challenge,
        'code_challenge_method': CODE_CHALLENGE_METHOD,
    }
    auth_url = f"{AUTH_URL}?{urllib.parse.urlencode(auth_params)}"
    
    print(color_text("> Step 1: Open the browser to log in to your Tesla account.", '94'))
    print(color_text("Opening URL in browser:", '90'), auth_url)
    print()
    
    try:
        webbrowser.open(auth_url)
    except Exception as e:
        print(color_text(f"Failed to open browser automatically: {e}", '91'))
        print("Please copy and paste the URL above manually into your browser.")
        print()

    print(color_text("> Step 2: Log in and get the redirect URL.", '94'))
    print(color_text(
        "After signing in, your browser will try to redirect you to a page starting with:\n"
        "  tesla://auth/callback?code=...\n"
        "Your browser or OS may show an error/warning that it cannot open this address. This is EXPECTED.\n"
        "Copy the **entire URL from your browser's address bar** (starts with tesla://auth/callback...).",
        '90'
    ))
    print()
    
    try:
        raw_input = input(color_text("Please enter the redirected URL (or JSON response): ", '93')).strip()
    except KeyboardInterrupt:
        print("\nExiting.")
        sys.exit(0)

    # Robust parsing of code and state
    redirected_url = raw_input
    
    # 1. Try to find a JSON object
    if '{' in raw_input and '}' in raw_input:
        try:
            start = raw_input.find('{')
            end = raw_input.rfind('}') + 1
            data = json.loads(raw_input[start:end])
            if isinstance(data, dict) and 'redirect' in data:
                redirected_url = data['redirect']
        except json.JSONDecodeError:
            pass
    
    # 2. If it looks like a URL with junk at the end, clean it
    if 'tesla://' in redirected_url:
        start = redirected_url.find('tesla://')
        redirected_url = redirected_url[start:].split()[0]

    # Handle literal unicode escapes if pasted from some developer tools/JSON
    redirected_url = redirected_url.replace('\\u0026', '&').replace('\\u003d', '=')

    parsed_url = urllib.parse.urlparse(redirected_url)
    qs = urllib.parse.parse_qs(parsed_url.query)
    codes = qs.get('code')
    if not codes:
        if 'authorize' in redirected_url or 'response_type=code' in redirected_url:
            print(color_text("\nERROR: You pasted the initial login/authorization URL, not the callback URL.", '91'))
            print("You must first complete the login process in the browser window that opened.")
            print("After logging in, copy the URL of the page you land on (starts with: " + color_text("tesla://auth/callback?code=...", "92") + ") and paste that here.")
        else:
            print(color_text("\nERROR: No OAuth 'code' found in the URL/JSON you pasted.", '91'))
            print("Make sure you copy the entire URL from the browser address bar after logging in successfully.")
        sys.exit(1)
        
    auth_code = codes[0]
    returned_state = (qs.get('state') or [None])[0]
    
    if returned_state != state:
        print(color_text("\nWARNING: OAuth 'state' mismatch!", '91'))
        print(f"Generated state: {state}")
        print(f"Received state:  {returned_state}")
        print("This could mean you pasted a URL from a previous attempt or the request was intercepted.")
        proceed = input(color_text("Do you want to proceed anyway? (y/n): ", '93')).lower()
        if proceed != 'y':
            print("Aborted.")
            sys.exit(1)

    print()
    print(color_text("> Step 3: Exchanging code for tokens...", '94'))
    
    token_data = {
        'grant_type': 'authorization_code',
        'client_id': CLIENT_ID,
        'code': auth_code,
        'redirect_uri': REDIRECT_URI,
        'code_verifier': code_verifier,
    }
    
    try:
        response = requests.post(TOKEN_URL, data=token_data)
        response.raise_for_status()
        tokens = response.json()
    except requests.exceptions.RequestException as e:
        print(color_text(f"\nERROR: Request to Tesla token endpoint failed: {e}", '91'))
        if e.response is not None:
            print("Response:", e.response.text)
        sys.exit(1)

    access_token = tokens.get('access_token')
    refresh_token = tokens.get('refresh_token')

    if not access_token or not refresh_token:
        print(color_text("\nERROR: Response did not contain access_token or refresh_token.", '91'))
        print("Response:", json.dumps(tokens, indent=2))
        sys.exit(1)

    print()
    print_banner("YOUR TESLA TOKENS")
    print(color_text("Copy the tokens below and paste them into TeslaMate.", "93"))
    print()
    print(color_text("ACCESS TOKEN:", "96"))
    print(access_token)
    print()
    print(color_text("-" * 60, "90"))
    print()
    print(color_text("REFRESH TOKEN:", "96"))
    print(refresh_token)
    print()
    print(color_text("=" * 60, "96"))
    print(color_text("SECURITY NOTICE: These tokens are not saved to disk.", "93"))
    print(color_text("Keep them private and do not share them.", "93"))
    print(color_text("=" * 60, "96"))
    print()

if __name__ == "__main__":
    main()
