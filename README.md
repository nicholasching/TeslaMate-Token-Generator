# Tesla Auth Token Generator

This script allows you to generate Tesla Owner API Access and Refresh tokens using your Tesla account. These tokens can be used to authenticate third-party applications like **TeslaMate**.

For security, this script **only outputs the tokens to the terminal** and does not write them to disk.

---

## Setup Instructions

### 1. Prerequisites
You must have Python 3 installed. You can download it from [python.org](https://www.python.org/downloads/).

### 2. Activate Virtual Environment

> **Already created a venv?** If a virtual environment has already been created (e.g., you already have a `venv` folder), you **only need to run the activation command** for your platform. You do not need to recreate the folder or re-run the dependency installation.
>
> **How to verify activation:** Once activated, you will see `(venv)` prepended to your command line prompt (for example: `(venv) PS C:\Users\...` or `(venv) user@host:...`).

You can either activate the existing virtual environment in the parent directory, or create a new one.

#### Option A: Reuse the existing virtual environment in the parent directory (Recommended)

##### Windows (PowerShell / Command Prompt)
Activate the parent directory's virtual environment:
```powershell
# In PowerShell:
..\venv\Scripts\Activate.ps1

# In Command Prompt:
..\venv\Scripts\activate.bat
```

##### macOS / Linux
Activate the parent directory's virtual environment:
```bash
source ../venv/bin/activate
```

---

#### Option B: Create and activate a new standalone virtual environment

##### Windows (PowerShell / Command Prompt)
Create and activate a new virtual environment in this directory:
```powershell
# Create the virtual environment
python -m venv venv

# Activate the virtual environment
# In PowerShell:
.\venv\Scripts\Activate.ps1
# In Command Prompt:
.\venv\Scripts\activate.bat
```

##### macOS / Linux
Create and activate a new virtual environment in this directory:
```bash
# Create the virtual environment
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate
```

### 3. Install Dependencies
Once the virtual environment is activated, install the required `requests` library:
```bash
pip install requests
```

---

## Usage Instructions

### 1. Run the Generator
With your virtual environment active, run the script:
```bash
python generate_tokens.py
```

### 2. Perform Authentication
1. The script will automatically attempt to open a browser window displaying the Tesla login page. (If it fails to open, copy and paste the displayed authorization URL manually into your browser.)
2. Log in using your Tesla account credentials and perform multi-factor authentication (MFA) if prompted.
3. After logging in, you need to extract the redirected URL which contains the authorization code. Since modern browsers may block the `tesla://` callback protocol, use the following developer tools steps to find it:
   - Open your browser's **Developer Tools** (press `F12` or right-click the page and select **Inspect**).
   - Select the **Network** tab at the top.
   - In the filter input bar, filter the network requests by **Fetch/XHR**.
   - **Refresh the page** (press `F5` or `Ctrl+R` / `Cmd+R`).
   - Find the network request named `authorize?client_id` (or containing `client_id=ownerapi`) and click it.
   - Select the **Preview** or **Response** tab for that request.
   - Find the `"redirect"` key in the JSON response and copy the full URL text within the double quotes (it starts with `tesla://auth/callback?code=...`).

### 3. Retrieve Tokens
1. Paste the copied URL into the terminal prompt and press `Enter`.
2. The script will exchange the authorization code for the tokens.
3. Your **Access Token** and **Refresh Token** will be printed to the console in a clear, formatted banner.
4. Copy these values and paste them directly into the TeslaMate login page.
