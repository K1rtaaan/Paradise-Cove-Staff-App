"""
Paradise Cove Resort - Staff Dinner Ordering System
Streamlit app for employees to place dinner orders for the next day.
Orders are saved to a Google Sheet. Simple session-based login (no DB).
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path

import streamlit as st
from google.oauth2.service_account import Credentials
import gspread

# =============================================================================
# CONFIGURATION
# =============================================================================
PAGE_TITLE = "Paradise Cove Resort - Staff Dinner Orders"
PAGE_ICON = "🌴"

# Google Sheets settings (update via secrets or edit here for local testing)
# Recommended: set in .streamlit/secrets.toml  (spreadsheet_id + gcp_service_account)
SPREADSHEET_ID = "YOUR_GOOGLE_SHEET_ID_HERE"  # <-- Replace with your real Sheet ID (or use secrets)
WORKSHEET_NAME = "Staff Dinner Orders"

# Brand colors (tropical resort theme)
BRAND_PRIMARY = "#0A7C8A"      # Deep teal / ocean
BRAND_ACCENT = "#E07A5F"       # Warm coral / sunset
BRAND_BG = "#F4F7F6"           # Soft off-white sand
BRAND_TEXT = "#1A3A3A"         # Dark teal text

# Exact dinner menu data for June 2026 (from STAFF MEAL MENU 2026 JUNE.docx)
# Only Dinner options. Single selection per order.
DINNER_MENUS: dict[str, list[str]] = {
    "Monday": [
        "Chicken Pizza",
        "Beef Curry / Rice / Chutney",
        "Chicken Burger",
        "Sausages / Potato Salad / Gravy",
    ],
    "Tuesday": [
        "Oven Roasted Lamb neck / Vegs / Cassava",
        "Chicken In Black Bean Sauce / Rice",
        "Chicken Pizza",
    ],
    "Wednesday": [
        "Chicken In Tomato sauce / Rice / Sliced cucumber",
        "Chicken Pizza",
        "Chicken Burger",
        "Beef Soup / Veg / Kumala",
    ],
    "Thursday": [
        "Stew Chicken /Veg/ Rice",
        "Grilled Sausages / Kumala /Salad / Tomato Sauce",
        "Chicken cheese Pizza",
        "Chicken Fried Rice",
    ],
    "Friday": [
        "Fish Lolo / Cassava / Vegetables",
        "Chicken Palau / Salad",
        "Chicken Burger",
        "Chicken Pizza",
    ],
    "Saturday": [
        "Chicken Black Bean / Rice",
        "Beef Curry /Rice/Papadum",
        "Chicken Burger/Chips",
        "Chicken cheese Pizza",
    ],
    "Sunday": [
        "Lamb Neck Curry",
        "Chicken Burger/Chips",
        "Chicken cheese Pizza",
        "Roasted Chicken / Potato Salad / Vegs",
    ],
}

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def get_tomorrow() -> tuple[datetime.date, str]:
    """Return tomorrow's date object and its weekday name."""
    tomorrow = (datetime.now() + timedelta(days=1)).date()
    weekday = tomorrow.strftime("%A")
    return tomorrow, weekday


def format_order_date(d: datetime.date) -> str:
    """Human friendly date for the sheet 'Order For' column."""
    return d.strftime("%A, %B %d, %Y")


def get_dinner_menu(weekday: str) -> list[str]:
    """Return the list of dinner choices for the given weekday."""
    return DINNER_MENUS.get(weekday, [])


def get_gspread_client():
    """
    Authenticate with Google Sheets.
    Priority:
      1. Streamlit secrets (recommended for deployment & sharing)
      2. Local credentials.json file (good for development)
    """
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive",
    ]

    # 1. Try Streamlit secrets (works great on Streamlit Cloud / sharing)
    if "gcp_service_account" in st.secrets:
        creds_dict = dict(st.secrets["gcp_service_account"])
        creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
        return gspread.authorize(creds)

    # 2. Local service account JSON file (add to .gitignore!)
    cred_file = Path("credentials.json")
    if cred_file.exists():
        creds = Credentials.from_service_account_file(str(cred_file), scopes=scope)
        return gspread.authorize(creds)

    st.error(
        "🔐 Google Sheets credentials not found.\n\n"
        "Please either:\n"
        "• Add `credentials.json` next to app.py (see README), or\n"
        "• Configure `[gcp_service_account]` in `.streamlit/secrets.toml`\n\n"
        "The app cannot save orders until this is set up."
    )
    st.stop()


def get_orders_worksheet():
    """Return the worksheet object. Creates client + opens sheet."""
    client = get_gspread_client()

    # Allow spreadsheet ID to come from secrets (preferred) or the constant above
    sheet_id = st.secrets.get("spreadsheet_id", SPREADSHEET_ID)
    if sheet_id == "YOUR_GOOGLE_SHEET_ID_HERE":
        st.error(
            "No Google Sheet ID configured.\n\n"
            "Set `spreadsheet_id` in `.streamlit/secrets.toml` or replace the placeholder in app.py"
        )
        st.stop()

    try:
        sheet = client.open_by_key(sheet_id).worksheet(WORKSHEET_NAME)
    except gspread.exceptions.SpreadsheetNotFound:
        st.error(f"Spreadsheet ID not found or not shared with the service account: {sheet_id}")
        st.stop()
    except gspread.exceptions.WorksheetNotFound:
        st.error(f"Worksheet '{WORKSHEET_NAME}' not found in the spreadsheet.")
        st.stop()
    return sheet


def append_order(
    dinner_date: datetime.date,
    employee_name: str,
    email: str,
    employee_number: str,
    dinner_choice: str,
) -> str:
    """Append one row to the Google Sheet. Returns formatted timestamp."""
    sheet = get_orders_worksheet()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    date_str = dinner_date.strftime("%Y-%m-%d")
    order_for = format_order_date(dinner_date)

    row = [
        date_str,
        order_for,
        employee_name,
        email,
        employee_number,
        dinner_choice,
        timestamp,
    ]

    sheet.append_row(row, value_input_option="USER_ENTERED")
    return timestamp


def get_my_recent_orders(email: str, limit: int = 8) -> list[dict]:
    """
    Fetch recent orders for the logged-in user (by email).
    Returns list of dicts for display. Safe to call on button press.
    """
    try:
        sheet = get_orders_worksheet()
        records = sheet.get_all_records()
    except Exception:
        return []

    # Filter by email (case-insensitive), most recent first
    email_lower = email.lower().strip()
    user_orders = [
        r for r in records
        if str(r.get("Email", "")).lower().strip() == email_lower
    ]
    # Sort by Timestamp desc if present
    user_orders.sort(
        key=lambda x: str(x.get("Timestamp", "")),
        reverse=True,
    )
    return user_orders[:limit]


# =============================================================================
# CUSTOM CSS - Resort branding, mobile friendly
# =============================================================================
def inject_custom_css():
    """Inject resort-themed CSS for a polished, touch-friendly look."""
    css = f"""
    <style>
    /* Root & background */
    .stApp {{
        background-color: {BRAND_BG};
        color: {BRAND_TEXT};
    }}

    /* Main header / hero */
    .paradise-header {{
        background: linear-gradient(135deg, {BRAND_PRIMARY} 0%, #0D5C63 100%);
        padding: 1.25rem 1.5rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        color: white;
        box-shadow: 0 4px 15px rgba(10, 124, 138, 0.25);
    }}
    .paradise-header h1 {{
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.25rem 0;
        letter-spacing: -0.5px;
    }}
    .paradise-header p {{
        margin: 0;
        opacity: 0.92;
        font-size: 1.02rem;
    }}

    /* Section cards */
    .menu-card {{
        background: white;
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        border: 1px solid #D8E2E0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        margin-bottom: 1rem;
    }}

    /* Radio buttons - bigger touch targets for mobile */
    div[role="radiogroup"] > label {{
        background: #fff;
        border: 1.5px solid #D8E2E0;
        border-radius: 10px;
        padding: 0.75rem 1rem !important;
        margin-bottom: 0.4rem;
        font-size: 1.02rem;
        transition: all 0.15s ease;
    }}
    div[role="radiogroup"] > label:hover {{
        border-color: {BRAND_PRIMARY};
        background: #F0F7F6;
    }}
    div[role="radiogroup"] > label[data-checked="true"] {{
        border-color: {BRAND_PRIMARY};
        background: #E8F4F3;
        box-shadow: 0 0 0 3px rgba(10, 124, 138, 0.12);
    }}

    /* Primary action button */
    .stButton > button[kind="primary"] {{
        background-color: {BRAND_PRIMARY};
        color: white;
        font-weight: 600;
        font-size: 1.05rem;
        padding: 0.65rem 1.6rem;
        border-radius: 12px;
        border: none;
        box-shadow: 0 3px 10px rgba(10, 124, 138, 0.3);
        transition: transform 0.1s ease, box-shadow 0.1s ease;
    }}
    .stButton > button[kind="primary"]:hover {{
        transform: translateY(-1px);
        box-shadow: 0 5px 14px rgba(10, 124, 138, 0.35);
    }}

    /* Info / warning boxes */
    .stAlert {{
        border-radius: 10px;
    }}

    /* Sidebar polish */
    .css-1d391kg, .css-1v3fvcr {{
        background: #F8FBFA;
    }}

    /* Cutoff notice */
    .cutoff-notice {{
        background: #FFF4E5;
        border-left: 5px solid {BRAND_ACCENT};
        padding: 0.85rem 1rem;
        border-radius: 8px;
        font-size: 0.95rem;
        margin: 1rem 0;
    }}

    /* Footer */
    .app-footer {{
        text-align: center;
        padding: 1.5rem 0 0.75rem;
        font-size: 0.8rem;
        color: #5F7A78;
        border-top: 1px solid #D8E2E0;
        margin-top: 2rem;
    }}

    /* Mobile tweaks */
    @media (max-width: 768px) {{
        .paradise-header h1 {{
            font-size: 1.55rem;
        }}
        div[role="radiogroup"] > label {{
            padding: 0.85rem 1rem !important;
            font-size: 1.05rem;
        }}
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# =============================================================================
# UI COMPONENTS
# =============================================================================
def render_logo_and_header():
    """Top hero section with logo (if present) and resort name."""
    logo_path = Path("logo.jpg")
    has_logo = logo_path.exists()

    col1, col2 = st.columns([0.16, 0.84], vertical_alignment="center")
    with col1:
        if has_logo:
            st.image(str(logo_path), width=95)
        else:
            st.markdown(
                """
                <div style="font-size:2.8rem; line-height:1; margin-bottom:0.1rem;">🌴</div>
                <div style="font-size:0.7rem; opacity:0.65; margin-top:-4px;">PARADISE COVE</div>
                """,
                unsafe_allow_html=True,
            )
    with col2:
        st.markdown(
            f"""
            <div class="paradise-header">
                <h1>Paradise Cove Resort</h1>
                <p>Staff Dinner Ordering • June 2026</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_login_screen():
    """Clean login form using Email + Employee Number (+ Name for the sheet)."""
    st.markdown("### Welcome, Team Member")
    st.caption("Please sign in with your work details to place tomorrow's dinner order.")

    with st.form("login_form", clear_on_submit=False):
        name = st.text_input(
            "Full Name (as it appears on staff records)",
            placeholder="Maria Santos",
            help="This will appear on the order sheet.",
        )
        email = st.text_input(
            "Work Email Address",
            placeholder="maria.santos@paradisecove.com",
        )
        emp_num = st.text_input(
            "Employee Number",
            placeholder="PC-0427",
            help="Your employee ID / badge number.",
        )

        submitted = st.form_submit_button("Sign In & Continue", type="primary", use_container_width=True)

        if submitted:
            name = name.strip()
            email = email.strip()
            emp_num = emp_num.strip()

            if not name or not email or not emp_num:
                st.error("Please fill in all three fields.")
            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")
            else:
                st.session_state.logged_in = True
                st.session_state.employee_name = name
                st.session_state.email = email.lower()
                st.session_state.employee_number = emp_num
                st.success(f"Welcome, {name.split()[0]}! Loading ordering screen...")
                st.rerun()


def render_ordering_screen():
    """Main ordering UI after successful login."""
    # Sidebar with identity + logout
    with st.sidebar:
        st.markdown("### 👤 Signed In")
        st.write(f"**{st.session_state.employee_name}**")
        st.caption(f"{st.session_state.email}")
        st.caption(f"Employee #: {st.session_state.employee_number}")

        st.divider()

        if st.button("🚪 Logout", use_container_width=True):
            # Clear all session keys
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

        st.divider()
        st.markdown(
            "<small>Need help? Contact the Catering team<br>at extension 2450.</small>",
            unsafe_allow_html=True,
        )

    # Tomorrow's date & weekday
    tomorrow, weekday = get_tomorrow()
    menu_items = get_dinner_menu(weekday)

    # Header area
    render_logo_and_header()

    # Greeting
    first_name = st.session_state.employee_name.split()[0]
    st.markdown(f"### Good evening, {first_name}! 👋")
    st.markdown(f"**Ordering dinner for:** {format_order_date(tomorrow)}")

    # Cutoff notice (very important)
    st.markdown(
        """
        <div class="cutoff-notice">
            <strong>⏰ Order Cutoff:</strong> All dinner orders must be submitted before <strong>5:00 PM the previous day</strong>.<br>
            Orders placed after the cutoff cannot be processed. Thank you for planning ahead!
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not menu_items:
        st.error(f"No dinner menu defined for {weekday}. Please contact the administrator.")
        return

    # Menu selection card
    st.markdown("#### 🍽️ Tomorrow's Dinner Menu — Choose 1")
    st.caption("Only one selection per employee is permitted.")

    with st.container(border=True):
        # Use radio for clear single-choice UX (mobile friendly after CSS)
        selected = st.radio(
            "Select your dinner:",
            options=menu_items,
            index=None,
            label_visibility="collapsed",
            key="dinner_choice",
        )

    # Submit section
    st.write("")  # spacing

    col_submit, col_spacer = st.columns([0.55, 0.45])
    with col_submit:
        submit_clicked = st.button(
            "✅ Confirm & Submit My Dinner Order",
            type="primary",
            use_container_width=True,
            disabled=selected is None,
        )

    if submit_clicked and selected:
        try:
            ts = append_order(
                dinner_date=tomorrow,
                employee_name=st.session_state.employee_name,
                email=st.session_state.email,
                employee_number=st.session_state.employee_number,
                dinner_choice=selected,
            )
            st.balloons()
            st.success(
                f"**Order recorded!**\n\n"
                f"**Dinner date:** {format_order_date(tomorrow)}\n"
                f"**Your choice:** {selected}\n"
                f"**Submitted at:** {ts}\n\n"
                "The kitchen will prepare your selected meal. "
                "You can resubmit before the 5pm cutoff if you need to change your selection."
            )
            st.info("Thank you for using the Paradise Cove Staff Dinner system! 🌴")

        except Exception as exc:
            st.error(f"Could not save your order to Google Sheets.\n\nError: {exc}")
            st.warning(
                "Your selection was NOT recorded. Please try again in a moment, "
                "or ask a manager to check the Google Sheet connection."
            )

    # My recent orders (optional, on-demand to avoid constant API calls)
    st.divider()
    with st.expander("📋 View my recent dinner orders", expanded=False):
        if st.button("Load my last 8 orders", type="secondary"):
            with st.spinner("Fetching from Google Sheets..."):
                orders = get_my_recent_orders(st.session_state.email)
            if orders:
                # Display nicely without pandas
                for o in orders:
                    st.markdown(
                        f"- **{o.get('Order For', o.get('Date', 'N/A'))}** — "
                        f"`{o.get('Dinner Choice', 'N/A')}`  "
                        f"<small>({o.get('Timestamp', '')})</small>",
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("No previous orders found for your account yet.")

    # Footer
    st.markdown(
        """
        <div class="app-footer">
            Paradise Cove Resort • Internal Staff Tool • 
            Menu subject to change • Questions? Call Catering (ext. 2450)
        </div>
        """,
        unsafe_allow_html=True,
    )


# =============================================================================
# MAIN ENTRYPOINT
# =============================================================================
def main():
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "Get Help": "mailto:catering@paradisecove.com",
            "Report a bug": None,
            "About": "Paradise Cove Resort Staff Dinner Ordering v1.0",
        },
    )

    inject_custom_css()

    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    # Routing
    if not st.session_state.logged_in:
        render_login_screen()
    else:
        render_ordering_screen()


if __name__ == "__main__":
    main()
