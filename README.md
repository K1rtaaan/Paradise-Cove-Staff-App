# Paradise Cove Resort – Staff Dinner Ordering App

A clean, mobile-friendly Streamlit application that lets Paradise Cove Resort staff place dinner orders for the next day. Orders are saved directly to a Google Sheet with a full audit trail.

## Features
- Simple session login (Email + Employee Number + Name)
- Shows **tomorrow’s dinner menu** using the exact June 2026 menu from the official staff meal document
- Only **one dinner choice** allowed per order (radio selection)
- Prominent 5:00 PM previous-day cutoff notice
- Saves every order to Google Sheets with columns:
  - `Date` (YYYY-MM-DD of the dinner)
  - `Order For` (human-readable date)
  - `Employee Name`
  - `Email`
  - `Employee Number`
  - `Dinner Choice`
  - `Timestamp`
- Resort-branded design (teal/ocean theme) with custom CSS
- Sidebar logout
- Optional “My recent orders” viewer (pulls live from the sheet)
- Works great on phones and tablets

## Files Included
- `app.py` – the complete Streamlit application
- `requirements.txt` – Python dependencies
- `README.md` – this file (setup + Google credentials instructions)
- `logo.jpg` – (you must add this – see below)

## Quick Start (Windows - Recommended)

**Important:** This project folder is currently inside `C:\Windows\System32`.  
**Strongly recommended:** Copy the entire `paradise-cove-staff-app` folder to a normal location first, for example:

`C:\Users\it\Documents\Projects\paradise-cove-staff-app`

Then open PowerShell **in that new location** and continue.

### Easiest Method (One Script)

We created two helper scripts for you:

1. **PowerShell users (recommended):** Double-click or run:
   ```powershell
   .\setup.ps1
   ```

2. **Command Prompt users:** Run:
   ```cmd
   install.bat
   ```

Both scripts will:
- Create the `venv` folder
- Activate it
- Upgrade pip
- Install everything from `requirements.txt`

### Manual Commands (if you prefer typing)

Open **PowerShell** in the project folder and run:

```powershell
# 1. Create the virtual environment
python -m venv venv

# 2. Activate it (you must do this in every new PowerShell window)
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt
```

**Alternative (no manual activation needed for install):**

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install --upgrade pip
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

After installation, to run the app later:

```powershell
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Next Steps After Installation
3. Add your `logo.jpg` (optional but recommended) next to `app.py`.
4. Complete the **Google Sheets + credentials** setup (detailed guide below — this is required for orders to be saved).
5. Update the `SPREADSHEET_ID` in `app.py` or (better) use `.streamlit/secrets.toml`.

## Google Sheets + Credentials Setup (Required)

The app writes orders to a Google Sheet using a **Google Cloud service account**. Follow these steps exactly once.

### Step 1 – Create the Destination Google Sheet

1. Go to [Google Sheets](https://sheets.google.com) and create a **new blank spreadsheet**.
2. Rename the default tab to exactly: `Staff Dinner Orders`
3. In row 1, enter these **exact column headers** (copy-paste):

   ```
   Date | Order For | Employee Name | Email | Employee Number | Dinner Choice | Timestamp
   ```

4. (Optional but recommended) Freeze the header row (View → Freeze → 1 row).
5. **Share the sheet** with the service account email you will create in Step 2 (Editor access).

### Step 2 – Create a Google Cloud Service Account

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (or select an existing one).
3. Enable the required APIs:
   - **Google Sheets API**
   - **Google Drive API** (needed by gspread)
4. Go to **IAM & Admin → Service Accounts → Create Service Account**.
5. Give it a name, e.g. `paradise-cove-staff-orders`.
6. On the next screen, grant it the **Editor** role (or a custom role with Sheets + Drive access).
7. Click **Done**.
8. Click the newly created service account → **Keys** tab → **Add Key → Create new key → JSON**.
9. The JSON file will download automatically. **Rename it to `credentials.json`** and place it in the same folder as `app.py`.

**Never commit `credentials.json` to git.** It is already listed in `.gitignore`.

### Step 3 – Share the Sheet with the Service Account

1. Open the downloaded `credentials.json` in any text editor.
2. Copy the value of the `"client_email"` field (looks like `paradise-cove-staff-orders@your-project.iam.gserviceaccount.com`).
3. Go back to your Google Sheet → **Share** button (top right).
4. Paste the service account email and give it **Editor** access.
5. Uncheck “Notify people” if you don’t want an email sent.
6. Click Share.

### Step 4 – Tell the App Which Sheet to Use

You have two easy options:

**Option A (simplest for local dev):** Open `app.py` and replace the placeholder near the top:

```python
SPREADSHEET_ID = "1aBcD3EfG4hI5jK7LmN9oPqRsTuVwXyZ"   # your real ID
```

**Option B (recommended):** Put the ID in secrets instead of editing code.

In `.streamlit/secrets.toml` add:

```toml
spreadsheet_id = "1aBcD3EfG4hI5jK7LmN9oPqRsTuVwXyZ"
```

The app automatically uses the secrets value when present (and falls back gracefully).

**How to get the Sheet ID**:
Look at the URL of your sheet (the long random string between `/d/` and `/edit`).

Save the file after choosing one of the options above.

### Alternative: Use Streamlit Secrets (Recommended for Sharing / Cloud)

Instead of editing the code or shipping `credentials.json`, create a folder `.streamlit/` next to `app.py` and add a file `secrets.toml`:

```toml
# .streamlit/secrets.toml
spreadsheet_id = "1aBcD3EfG4hI5jK7LmN9oPqRsTuVwXyZ"

[gcp_service_account]
type = "service_account"
project_id = "your-gcp-project-id"
private_key_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
client_email = "paradise-cove-staff-orders@....iam.gserviceaccount.com"
client_id = "..."
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "..."
universe_domain = "googleapis.com"
```

- The entire `[gcp_service_account]` block is the content of your `credentials.json` converted to TOML format.
- You can also put `spreadsheet_id` in secrets and remove the hardcoded value in `app.py`.
- This method is safer when you want to share the app folder without exposing a file.

## .gitignore (Already Provided)

The following are ignored so you don’t accidentally leak credentials:

- `credentials.json`
- `.streamlit/secrets.toml`
- `__pycache__/`
- `.venv/`
- `.env`

## Exact Menu (June 2026 – Dinner Only)

The app uses the **exact** dinner choices from the official “STAFF MEAL MENU 2026 JUNE.docx” you provided. The weekly rotation is:

- **Monday**: Chicken Pizza, Beef Curry / Rice / Chutney, Chicken Burger, Sausages / Potato Salad / Gravy
- **Tuesday**: Oven Roasted Lamb neck / Vegs / Cassava, Chicken In Black Bean Sauce / Rice, Chicken Pizza
- **Wednesday**: Chicken In Tomato sauce / Rice / Sliced cucumber, Chicken Pizza, Chicken Burger, Beef Soup / Veg / Kumala
- **Thursday**: Stew Chicken /Veg/ Rice, Grilled Sausages / Kumala /Salad / Tomato Sauce, Chicken cheese Pizza, Chicken Fried Rice
- **Friday**: Fish Lolo / Cassava / Vegetables, Chicken Palau / Salad, Chicken Burger, Chicken Pizza
- **Saturday**: Chicken Black Bean / Rice, Beef Curry /Rice/Papadum, Chicken Burger/Chips, Chicken cheese Pizza
- **Sunday**: Lamb Neck Curry, Chicken Burger/Chips, Chicken cheese Pizza, Roasted Chicken / Potato Salad / Vegs

The correct day’s menu is shown automatically based on tomorrow’s weekday.

## Troubleshooting

- **“Google Sheets credentials not found”** → Add `credentials.json` or configure secrets.toml.
- **“Spreadsheet ID not found”** → Double-check the ID in `app.py` or secrets, and confirm the service account has Editor access on the sheet.
- **Orders not appearing** → Make sure the tab is named exactly `Staff Dinner Orders` and the header row matches exactly.
- **Logo not showing** → Name the file precisely `logo.jpg` (lowercase) and place it next to `app.py`.
- **App looks plain** → Make sure you are running a recent Streamlit version (`pip install -U streamlit`).

## Deployment (Optional)

You can deploy this app for free on:
- Streamlit Community Cloud (easiest – use secrets.toml)
- Hugging Face Spaces
- Railway / Render / Fly.io (Docker)

When deploying, **never** upload `credentials.json`. Always use the secrets method.

## Support

For menu changes, new staff accounts, or issues with the ordering system, contact the Catering department (extension 2450) or your manager.

---

**Paradise Cove Resort** – Staff Portal • June 2026
