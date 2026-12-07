# ============================================================
# PharmaTrack - Chemist Inventory & Expiry Analytics System
# Class XII - Informatics Practices (065) Project
# ============================================================
# Core Capabilities:
#   1. Medicine Inventory Management & Intake (CSV-based)
#   2. Point of Sale (POS) Dispensing with Live Stock Updating
#   3. Expiry Surveillance (90-Day Warning Window) & Low Stock Watchlist
#   4. Multi-Period Top Sellers (Month / Quarter / Year Intelligence)
#   5. B2B & Retail Financing & Credit Ledger (Udhaar / Hospital Supply)
#   6. Interactive Business Charts with Dynamic Themes (Dark / Light / Mono)
# ============================================================
# Libraries: pandas, matplotlib, rich, datetime, json, os, sys
# ============================================================

import os
import sys
import json
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt

# Terminal UI Enhancement using Rich
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.columns import Columns
    from rich import box
    from rich.align import Align
    from rich.prompt import Prompt, IntPrompt, FloatPrompt
    HAS_RICH = True
    console = Console()
except ImportError:
    HAS_RICH = False
    console = None

# -------------------- FILE PATHS --------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEDICINES_FILE = os.path.join(BASE_DIR, "medicines.csv")
SALES_FILE = os.path.join(BASE_DIR, "sales.csv")
CREDIT_FILE = os.path.join(BASE_DIR, "credit_ledger.csv")
CHART_SETTINGS_FILE = os.path.join(BASE_DIR, "chart_settings.json")

# -------------------- DATA ACCESS LAYER --------------------

def load_medicines():
    """Load medicines data from CSV with robust multi-format date parsing."""
    if not os.path.exists(MEDICINES_FILE):
        return pd.DataFrame(columns=[
            'MedicineID', 'Name', 'Category', 'Manufacturer', 'BatchNo',
            'MfgDate', 'ExpiryDate', 'CostPrice', 'SellingPrice', 'Stock'
        ])
    df = pd.read_csv(MEDICINES_FILE)
    df['MfgDate'] = pd.to_datetime(df['MfgDate'], format='mixed', errors='coerce')
    df['ExpiryDate'] = pd.to_datetime(df['ExpiryDate'], format='mixed', errors='coerce')
    return df

def load_sales():
    """Load sales data from CSV with robust multi-format date parsing."""
    if not os.path.exists(SALES_FILE):
        return pd.DataFrame(columns=[
            'SaleID', 'Date', 'MedicineID', 'Name', 'Category',
            'Quantity', 'SellingPrice', 'TotalAmount'
        ])
    df = pd.read_csv(SALES_FILE)
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
    return df

def load_credit():
    """Load credit & financing ledger from CSV with real-time status calculation."""
    if not os.path.exists(CREDIT_FILE):
        cols = [
            'CreditID', 'Date', 'CustomerName', 'AccountType', 'Contact',
            'Description', 'TotalAmount', 'PaidAmount', 'BalanceDue', 'DueDate', 'Status'
        ]
        return pd.DataFrame(columns=cols)
    df = pd.read_csv(CREDIT_FILE)
    df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
    df['DueDate'] = pd.to_datetime(df['DueDate'], format='mixed', errors='coerce')
    
    # Auto-update status based on balance and current date
    today = datetime.now()
    for idx, row in df.iterrows():
        bal = float(row.get('BalanceDue', 0))
        due = row.get('DueDate')
        if bal <= 0:
            df.at[idx, 'Status'] = 'SETTLED'
        elif pd.notna(due) and due < today:
            df.at[idx, 'Status'] = 'OVERDUE'
        elif float(row.get('PaidAmount', 0)) > 0:
            df.at[idx, 'Status'] = 'PARTIAL'
        else:
            df.at[idx, 'Status'] = 'PENDING'
            
    return df

def save_medicines(df):
    """Save updated medicines DataFrame back to CSV."""
    df_copy = df.copy()
    if 'MfgDate' in df_copy.columns and pd.api.types.is_datetime64_any_dtype(df_copy['MfgDate']):
        df_copy['MfgDate'] = df_copy['MfgDate'].dt.strftime('%Y-%m-%d')
    if 'ExpiryDate' in df_copy.columns and pd.api.types.is_datetime64_any_dtype(df_copy['ExpiryDate']):
        df_copy['ExpiryDate'] = df_copy['ExpiryDate'].dt.strftime('%Y-%m-%d')
    df_copy.to_csv(MEDICINES_FILE, index=False)

def save_sales(df):
    """Save updated sales DataFrame back to CSV."""
    df_copy = df.copy()
    if 'Date' in df_copy.columns and pd.api.types.is_datetime64_any_dtype(df_copy['Date']):
        df_copy['Date'] = df_copy['Date'].dt.strftime('%Y-%m-%d %H:%M:%S')
    df_copy.to_csv(SALES_FILE, index=False)

def save_credit(df):
    """Save updated credit ledger DataFrame back to CSV."""
    df_copy = df.copy()
    if 'Date' in df_copy.columns and pd.api.types.is_datetime64_any_dtype(df_copy['Date']):
        df_copy['Date'] = df_copy['Date'].dt.strftime('%Y-%m-%d %H:%M:%S')
    if 'DueDate' in df_copy.columns and pd.api.types.is_datetime64_any_dtype(df_copy['DueDate']):
        df_copy['DueDate'] = df_copy['DueDate'].dt.strftime('%Y-%m-%d')
    df_copy.to_csv(CREDIT_FILE, index=False)

# -------------------- CHART THEME SETTINGS --------------------

def load_chart_settings():
    """Load user's preferred chart appearance settings."""
    if os.path.exists(CHART_SETTINGS_FILE):
        try:
            with open(CHART_SETTINGS_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"theme": "dark", "dpi": 150}

def save_chart_settings(settings):
    """Save chart appearance preferences to json."""
    try:
        with open(CHART_SETTINGS_FILE, "w") as f:
            json.dump(settings, f, indent=2)
    except Exception:
        pass

def get_theme_palette():
    """Return styling palette dictionary based on active theme."""
    settings = load_chart_settings()
    theme = settings.get("theme", "dark")
    
    if theme == "dark":
        return {
            "name": "Dark Mode (Cyber Slate)",
            "fig_bg": "#0f172a",
            "ax_bg": "#1e293b",
            "text": "#f8fafc",
            "subtext": "#94a3b8",
            "grid": "#334155",
            "bar": "#00e676",
            "bar_edge": "#00b894",
            "line": "#00d2d3",
            "line_marker": "#ff7675",
            "fill": "#00d2d322",
            "hist": "#818cf8",
            "donut": ['#00d2d3', '#ff7675', '#55efc4', '#a29bfe', '#ffeaa7', '#fab1a0', '#fd79a8', '#74b9ff', '#81ecec', '#fab1a0'],
            "border": "#475569"
        }
    elif theme == "monochrome":
        return {
            "name": "Monochrome (Swiss Minimal)",
            "fig_bg": "#000000",
            "ax_bg": "#0a0a0a",
            "text": "#ffffff",
            "subtext": "#a3a3a3",
            "grid": "#262626",
            "bar": "#ffffff",
            "bar_edge": "#737373",
            "line": "#ffffff",
            "line_marker": "#ffffff",
            "fill": "#ffffff22",
            "hist": "#d4d4d4",
            "donut": ['#ffffff', '#e5e5e5', '#cccccc', '#b3b3b3', '#999999', '#808080', '#666666', '#4d4d4d', '#333333', '#1a1a1a'],
            "border": "#ffffff"
        }
    else:  # light
        return {
            "name": "Light Mode (Publication Clean)",
            "fig_bg": "#ffffff",
            "ax_bg": "#f8fafc",
            "text": "#0f172a",
            "subtext": "#475569",
            "grid": "#e2e8f0",
            "bar": "#00b894",
            "bar_edge": "#006266",
            "line": "#0984e3",
            "line_marker": "#e17055",
            "fill": "#74b9ff33",
            "hist": "#6c5ce7",
            "donut": ['#ff7675', '#74b9ff', '#55efc4', '#ffeaa7', '#a29bfe', '#fd79a8', '#fab1a0', '#81ecec', '#00cec9', '#b2bec3'],
            "border": "#cbd5e1"
        }

# -------------------- TERMINAL UI BANNER --------------------

def render_banner():
    """Display the top executive terminal banner."""
    palette = get_theme_palette()
    theme_label = palette["name"]
    if HAS_RICH:
        title_text = Text()
        title_text.append("💊  P H A R M A T R A C K   v 3 . 0\n", style="bold cyan")
        title_text.append("Chemist Inventory, Financial Credit Ledger & Analytics Engine\n", style="bold white")
        title_text.append("Class XII Informatics Practices (065) · Local Medical Store System", style="dim italic")

        banner = Panel(
            Align.center(title_text),
            box=box.ROUNDED,
            border_style="bright_cyan",
            padding=(0, 2),
            subtitle=f"[dim]Chart Theme: {theme_label}[/]"
        )
        console.print(banner)
    else:
        print("=" * 72)
        print("     PHARMATRACK v3.0 - Chemist Inventory, Credit & Analytics")
        print(f"       Class XII Informatics Practices (065) · [{theme_label}]")
        print("=" * 72)

# ==================== 1. DISPLAY MEDICINES ====================

def display_medicines():
    """Display the complete inventory of medicines in a polished table."""
    df = load_medicines()

    if df.empty:
        if HAS_RICH:
            console.print("[yellow]⚠ Inventory database is empty.[/]\n")
        else:
            print(">> No medicines registered in database.\n")
        return

    today = datetime.now()

    if HAS_RICH:
        table = Table(
            title="📦 Complete Medicine Inventory",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_blue",
            show_lines=True
        )
        table.add_column("ID", justify="center", style="bold cyan", width=6)
        table.add_column("Medicine Name", style="bold white")
        table.add_column("Category", style="dim")
        table.add_column("Manufacturer", style="white")
        table.add_column("Batch", justify="center", style="dim")
        table.add_column("Price (₹)", justify="right", style="bold green")
        table.add_column("Stock", justify="right")
        table.add_column("Expiry Date", justify="center", style="dim")
        table.add_column("Health Status", justify="center")

        for _, row in df.iterrows():
            stock_val = row['Stock']
            # Stock formatting
            if stock_val <= 30:
                stock_str = f"[bold red]{stock_val}[/]"
            elif stock_val <= 60:
                stock_str = f"[yellow]{stock_val}[/]"
            else:
                stock_str = f"[green]{stock_val}[/]"

            # Expiry status formatting
            exp_date = row['ExpiryDate']
            if pd.isna(exp_date):
                status_str = "[dim]UNKNOWN[/]"
                exp_str = "N/A"
            else:
                days_left = (exp_date - today).days
                exp_str = exp_date.strftime('%d-%b-%Y')
                if days_left < 0:
                    status_str = "[bold white on red] EXPIRED [/]"
                elif days_left <= 90:
                    status_str = f"[bold black on yellow] {days_left}d LEFT [/]"
                else:
                    status_str = "[bold green]OK[/]"

            table.add_row(
                str(row['MedicineID']),
                str(row['Name']),
                str(row['Category']),
                str(row['Manufacturer']),
                str(row['BatchNo']),
                f"₹{row['SellingPrice']:.2f}",
                stock_str,
                exp_str,
                status_str
            )

        console.print(table)
        console.print(f"[dim]Total unique items in database: [bold white]{len(df)}[/] medicines[/]\n")
    else:
        print("\n" + "=" * 80)
        print("                        COMPLETE INVENTORY")
        print("=" * 80)
        print(f"{'ID':<6} {'Name':<24} {'Category':<14} {'Price (Rs)':<10} {'Stock':<8} {'Expiry Date':<12} {'Status'}")
        print("-" * 80)
        for _, row in df.iterrows():
            exp_date = row['ExpiryDate']
            if pd.isna(exp_date):
                stat = "UNKNOWN"
                exp_s = "N/A"
            else:
                days_left = (exp_date - today).days
                exp_s = exp_date.strftime('%d-%b-%Y')
                stat = "EXPIRED" if days_left < 0 else (f"{days_left}d left" if days_left <= 90 else "OK")

            print(f"{row['MedicineID']:<6} {row['Name'][:23]:<24} {row['Category'][:13]:<14} {row['SellingPrice']:<10.2f} {row['Stock']:<8} {exp_s:<12} {stat}")
        print(f"\nTotal Medicines: {len(df)}\n")

# ==================== 2. SEARCH MEDICINE ====================

def search_medicine():
    """Search for a medicine by name with case-insensitive partial matching."""
    df = load_medicines()

    if HAS_RICH:
        query = Prompt.ask("\n[bold cyan]🔍 Enter medicine name to search[/]").strip()
    else:
        query = input("\nEnter medicine name to search: ").strip()

    if not query:
        if HAS_RICH:
            console.print("[yellow]⚠ Search cancelled (empty query).[/]\n")
        return

    result = df[df['Name'].str.contains(query, case=False, na=False)]

    if result.empty:
        if HAS_RICH:
            console.print(f"[bold red]✖ No medicines matching '{query}' found in database.[/]\n")
        else:
            print(f">> No medicine found matching '{query}'.\n")
        return

    if HAS_RICH:
        table = Table(
            title=f"Search Results for '{query}' ({len(result)} match{'es' if len(result)>1 else ''})",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_cyan"
        )
        table.add_column("ID", justify="center", style="bold cyan")
        table.add_column("Medicine Name", style="bold white")
        table.add_column("Category", style="dim")
        table.add_column("Manufacturer", style="white")
        table.add_column("Batch", justify="center")
        table.add_column("MRP (₹)", justify="right", style="bold green")
        table.add_column("Stock", justify="right", style="bold yellow")
        table.add_column("Expiry Date", justify="center")

        for _, row in result.iterrows():
            exp_date = row['ExpiryDate']
            exp_str = exp_date.strftime('%d-%b-%Y') if pd.notna(exp_date) else "N/A"
            table.add_row(
                str(row['MedicineID']),
                str(row['Name']),
                str(row['Category']),
                str(row['Manufacturer']),
                str(row['BatchNo']),
                f"₹{row['SellingPrice']:.2f}",
                str(row['Stock']),
                exp_str
            )
        console.print(table)
        console.print()
    else:
        print(f"\n--- Search Results for '{query}' ---")
        for _, row in result.iterrows():
            print(f"[{row['MedicineID']}] {row['Name']} | {row['Category']} | Rs. {row['SellingPrice']:.2f} | Stock: {row['Stock']}")
        print()

# ==================== 3. ADD NEW MEDICINE (NEW FEATURE) ====================

def add_new_medicine():
    """Interactive intake wizard to register a new medicine in inventory."""
    df = load_medicines()

    if HAS_RICH:
        console.print(Panel(
            "[bold cyan]➕ INVENTORY REGISTRATION WIZARD[/]\n"
            "[dim]Register a new pharmaceutical product into the inventory ledger[/]",
            box=box.ROUNDED,
            border_style="cyan"
        ))
    else:
        print("\n" + "=" * 60)
        print("          ADD NEW MEDICINE TO INVENTORY")
        print("=" * 60)

    # 1. Auto-generate next Medicine ID
    if not df.empty and 'MedicineID' in df.columns:
        numeric_ids = []
        for mid in df['MedicineID'].dropna().astype(str):
            try:
                numeric_ids.append(int(mid.lstrip('M')))
            except ValueError:
                continue
        next_num = max(numeric_ids) + 1 if numeric_ids else 1
        new_id = f"M{next_num:03d}"
    else:
        new_id = "M001"

    if HAS_RICH:
        console.print(f"[bold cyan]Assigned Medicine ID:[/] [bold bright_white]{new_id}[/]\n")
    else:
        print(f"Assigned Medicine ID: {new_id}")

    # 2. Medicine Name
    while True:
        if HAS_RICH:
            name = Prompt.ask("[bold yellow]Enter Medicine Name (with strength, e.g. Combiflam 400mg)[/]").strip()
        else:
            name = input("Enter Medicine Name: ").strip()
        if name:
            break
        print("Medicine name cannot be empty!")

    # Check for duplicate
    if not df.empty and name.lower() in df['Name'].str.lower().values:
        if HAS_RICH:
            console.print("[yellow]⚠ Note: A medicine with this name already exists in the catalog.[/]")
        else:
            print("Note: Medicine with similar name already exists.")

    # 3. Therapeutic Category
    categories = [
        "Painkiller", "Antibiotic", "Antacid", "Antidiabetic",
        "Cardiac", "Vitamin", "Respiratory", "Cough-Cold",
        "Antiallergy", "Rehydration", "Custom Category"
    ]
    if HAS_RICH:
        cat_table = Table.grid(padding=(0, 2))
        cat_table.add_column(style="bold cyan")
        cat_table.add_column(style="white")
        cat_table.add_column(style="bold cyan")
        cat_table.add_column(style="white")
        
        for i in range(0, len(categories), 2):
            left_num = f"[{i+1}]"
            left_name = categories[i]
            right_num = f"[{i+2}]" if i+1 < len(categories) else ""
            right_name = categories[i+1] if i+1 < len(categories) else ""
            cat_table.add_row(left_num, left_name, right_num, right_name)
            
        console.print(Panel(cat_table, title="Therapeutic Category Selection", border_style="dim", box=box.ROUNDED))
        cat_choice = Prompt.ask("[bold yellow]Select Category (1-11)[/]", default="1").strip()
    else:
        for idx, c in enumerate(categories, 1):
            print(f"  {idx}. {c}")
        cat_choice = input("Select Category (1-11) [1]: ").strip() or "1"

    try:
        c_idx = int(cat_choice) - 1
        if 0 <= c_idx < len(categories) - 1:
            category = categories[c_idx]
        else:
            category = Prompt.ask("[bold yellow]Enter Custom Category Name[/]").strip() if HAS_RICH else input("Enter Custom Category Name: ").strip()
            if not category:
                category = "General"
    except ValueError:
        category = "General"

    # 4. Manufacturer
    if HAS_RICH:
        mfr = Prompt.ask("[bold yellow]Enter Manufacturer (e.g. Cipla, Sun Pharma, Mankind)[/]", default="Generic").strip()
    else:
        mfr = input("Enter Manufacturer [Generic]: ").strip() or "Generic"

    # 5. Batch Number
    default_batch = f"B{next_num+1000}" if 'next_num' in locals() else "B1001"
    if HAS_RICH:
        batch = Prompt.ask("[bold yellow]Enter Batch Number[/]", default=default_batch).strip()
    else:
        batch = input(f"Enter Batch Number [{default_batch}]: ").strip() or default_batch

    # 6. Mfg Date & Expiry Date
    now = datetime.now()
    default_mfg = now.strftime('%Y-%m-01')
    default_exp = (now + timedelta(days=730)).strftime('%Y-%m-01')  # 2 years later

    if HAS_RICH:
        mfg_str = Prompt.ask("[bold yellow]Manufacturing Date (YYYY-MM-DD)[/]", default=default_mfg).strip()
        exp_str = Prompt.ask("[bold yellow]Expiry Date (YYYY-MM-DD)[/]", default=default_exp).strip()
    else:
        mfg_str = input(f"Manufacturing Date (YYYY-MM-DD) [{default_mfg}]: ").strip() or default_mfg
        exp_str = input(f"Expiry Date (YYYY-MM-DD) [{default_exp}]: ").strip() or default_exp

    # Validate Dates
    try:
        mfg_dt = pd.to_datetime(mfg_str, format='mixed')
    except Exception:
        mfg_dt = now

    try:
        exp_dt = pd.to_datetime(exp_str, format='mixed')
    except Exception:
        exp_dt = now + timedelta(days=730)

    # 7. Cost Price & Selling Price
    while True:
        try:
            if HAS_RICH:
                cp = FloatPrompt.ask("[bold yellow]Enter Wholesale / Cost Price (₹)[/]")
            else:
                cp = float(input("Enter Wholesale / Cost Price (Rs): "))
            if cp >= 0:
                break
            print("Price cannot be negative!")
        except ValueError:
            print("Please enter a valid number.")

    while True:
        try:
            if HAS_RICH:
                sp = FloatPrompt.ask("[bold yellow]Enter Retail MRP / Selling Price (₹)[/]")
            else:
                sp = float(input("Enter Retail MRP / Selling Price (Rs): "))
            if sp >= 0:
                break
            print("Price cannot be negative!")
        except ValueError:
            print("Please enter a valid number.")

    if sp < cp:
        if HAS_RICH:
            console.print("[bold red]⚠ Warning:[/] Selling price is below wholesale cost! (Negative Margin)")
        else:
            print("Warning: Selling price is below cost price!")

    # 8. Initial Stock Quantity
    while True:
        try:
            if HAS_RICH:
                stock = IntPrompt.ask("[bold yellow]Enter Initial Stock Quantity (Units/Packs)[/]", default=100)
            else:
                stock_in = input("Enter Initial Stock Quantity [100]: ").strip()
                stock = int(stock_in) if stock_in else 100
            if stock >= 0:
                break
            print("Stock cannot be negative!")
        except ValueError:
            print("Please enter a valid integer.")

    # Create new row DataFrame
    new_medicine = pd.DataFrame([{
        'MedicineID': new_id,
        'Name': name,
        'Category': category,
        'Manufacturer': mfr,
        'BatchNo': batch,
        'MfgDate': mfg_dt,
        'ExpiryDate': exp_dt,
        'CostPrice': cp,
        'SellingPrice': sp,
        'Stock': stock
    }])

    # Append and persist
    df = pd.concat([df, new_medicine], ignore_index=True)
    save_medicines(df)

    # Display Intake Card
    margin_amt = sp - cp
    margin_pct = (margin_amt / sp * 100) if sp > 0 else 0

    if HAS_RICH:
        card = Table.grid(padding=(0, 2))
        card.add_column(style="bold cyan", width=18)
        card.add_column(style="bold white")
        card.add_row("Medicine ID :", f"{new_id}")
        card.add_row("Product Name :", f"{name}")
        card.add_row("Therapeutic Category :", f"{category}")
        card.add_row("Manufacturer :", f"{mfr}")
        card.add_row("Batch Number :", f"{batch}")
        card.add_row("Mfg / Expiry :", f"{mfg_dt.strftime('%d-%b-%Y')}  ➔  {exp_dt.strftime('%d-%b-%Y')}")
        card.add_row("Wholesale Cost :", f"₹{cp:.2f}")
        card.add_row("Retail MRP :", f"₹{sp:.2f}")
        card.add_row("Gross Margin :", f"₹{margin_amt:.2f} ({margin_pct:.1f}%)")
        card.add_row("Registered Stock :", f"{stock} units")

        console.print()
        console.print(Panel(
            card,
            title="✔ Medicine Registered Successfully",
            border_style="bright_green",
            box=box.ROUNDED
        ))
        console.print()
    else:
        print("\n" + "=" * 60)
        print("        MEDICINE REGISTERED SUCCESSFULLY")
        print("=" * 60)
        print(f"ID           : {new_id}")
        print(f"Name         : {name} ({category})")
        print(f"Manufacturer : {mfr} | Batch: {batch}")
        print(f"Dates        : {mfg_dt.strftime('%Y-%m-%d')} to {exp_dt.strftime('%Y-%m-%d')}")
        print(f"Cost / MRP   : Rs. {cp:.2f} / Rs. {sp:.2f} (Margin: {margin_pct:.1f}%)")
        print(f"Stock Added  : {stock} units\n")

# ==================== 4. EXPIRY ALERT ====================

def expiry_alert():
    """Surveillance function alerting on medicines expired or expiring within 90 days."""
    df = load_medicines()

    if df.empty:
        if HAS_RICH:
            console.print("[yellow]No medicines in database.[/]\n")
        return

    today = datetime.now()
    threshold = today + timedelta(days=90)

    # Separate expired vs expiring within 90 days
    expired_df = df[df['ExpiryDate'] < today].sort_values('ExpiryDate')
    expiring_soon_df = df[(df['ExpiryDate'] >= today) & (df['ExpiryDate'] <= threshold)].sort_values('ExpiryDate')

    if HAS_RICH:
        banner = Panel(
            "[bold white]PHARMACEUTICAL EXPIRY SURVEILLANCE[/]\n"
            "[dim]Threshold: 90-Day Window · Immediate quarantine protocols for expired batches[/]",
            box=box.ROUNDED,
            border_style="red"
        )
        console.print(banner)

        # 1. Expired Items Table
        if not expired_df.empty:
            exp_table = Table(
                title="🚨 EXPIRED MEDICINES (REMOVE FROM SHELVES IMMEDIATELY)",
                box=box.ROUNDED,
                header_style="bold bright_white on dark_red"
            )
            exp_table.add_column("ID", justify="center", style="bold red")
            exp_table.add_column("Medicine Name", style="bold white")
            exp_table.add_column("Batch No", justify="center")
            exp_table.add_column("Expiry Date", justify="center", style="bold red")
            exp_table.add_column("Days Expired", justify="right", style="bold red")
            exp_table.add_column("Units at Risk", justify="right", style="bold yellow")
            exp_table.add_column("Loss Value (₹)", justify="right", style="bold magenta")

            total_loss = 0
            for _, row in expired_df.iterrows():
                days_ago = (today - row['ExpiryDate']).days
                loss = row['Stock'] * row['SellingPrice']
                total_loss += loss
                exp_table.add_row(
                    str(row['MedicineID']),
                    str(row['Name']),
                    str(row['BatchNo']),
                    row['ExpiryDate'].strftime('%d-%b-%Y'),
                    f"{days_ago} days ago",
                    str(row['Stock']),
                    f"₹{loss:,.2f}"
                )
            console.print(exp_table)
            console.print(f"[bold red]Total Expired Stock Value:[/] [bold white]₹{total_loss:,.2f}[/]\n")
        else:
            console.print("[bold green]✔ Zero expired medicines in stock.[/]\n")

        # 2. Expiring Soon Table
        if not expiring_soon_df.empty:
            soon_table = Table(
                title="⚠️ EXPIRING WITHIN 90 DAYS (PRIORITIZE FIRST-EXPIRE DISPENSING)",
                box=box.ROUNDED,
                header_style="bold black on yellow"
            )
            soon_table.add_column("ID", justify="center", style="bold cyan")
            soon_table.add_column("Medicine Name", style="bold white")
            soon_table.add_column("Category", style="dim")
            soon_table.add_column("Batch No", justify="center")
            soon_table.add_column("Expiry Date", justify="center", style="bold yellow")
            soon_table.add_column("Days Remaining", justify="right", style="bold green")
            soon_table.add_column("Units in Stock", justify="right", style="bold yellow")

            for _, row in expiring_soon_df.iterrows():
                days_left = (row['ExpiryDate'] - today).days
                soon_table.add_row(
                    str(row['MedicineID']),
                    str(row['Name']),
                    str(row['Category']),
                    str(row['BatchNo']),
                    row['ExpiryDate'].strftime('%d-%b-%Y'),
                    f"{days_left} days",
                    str(row['Stock'])
                )
            console.print(soon_table)
            console.print()
        else:
            console.print("[bold green]✔ No medicines expiring in the next 90 days.[/]\n")

    else:
        print("\n" + "=" * 70)
        print("                 EXPIRY SURVEILLANCE REPORT")
        print("=" * 70)
        if not expired_df.empty:
            print("\n[!] ALREADY EXPIRED:")
            for _, row in expired_df.iterrows():
                print(f"  {row['MedicineID']} | {row['Name']} | Expired: {row['ExpiryDate'].strftime('%d-%b-%Y')} | Stock: {row['Stock']}")
        if not expiring_soon_df.empty:
            print("\n[*] EXPIRING SOON (< 90 DAYS):")
            for _, row in expiring_soon_df.iterrows():
                days = (row['ExpiryDate'] - today).days
                print(f"  {row['MedicineID']} | {row['Name']} | Due: {row['ExpiryDate'].strftime('%d-%b-%Y')} ({days}d left) | Stock: {row['Stock']}")
        print()

# ==================== 5. LOW STOCK ALERT ====================

def low_stock_alert():
    """Identify inventory items falling below safety threshold (50 units)."""
    df = load_medicines()

    if df.empty:
        if HAS_RICH:
            console.print("[yellow]No medicines in database.[/]\n")
        return

    low_stock = df[df['Stock'] < 50].sort_values('Stock')

    if low_stock.empty:
        if HAS_RICH:
            console.print("[bold green]✔ All inventory levels healthy (no medicines below 50 units).[/]\n")
        else:
            print(">> All medicines have sufficient stock (> 50 units).\n")
        return

    if HAS_RICH:
        table = Table(
            title="⚠️ LOW STOCK WATCHLIST (Below 50 Units)",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_orange"
        )
        table.add_column("ID", justify="center", style="bold cyan")
        table.add_column("Medicine Name", style="bold white")
        table.add_column("Category", style="dim")
        table.add_column("Manufacturer", style="white")
        table.add_column("Current Stock", justify="right", style="bold red")
        table.add_column("Reorder Status", justify="center")

        for _, row in low_stock.iterrows():
            stk = row['Stock']
            status = "[bold white on red] CRITICAL [/]" if stk < 30 else "[bold black on yellow] REORDER [/]"
            table.add_row(
                str(row['MedicineID']),
                str(row['Name']),
                str(row['Category']),
                str(row['Manufacturer']),
                str(stk),
                status
            )
        console.print(table)
        console.print(f"[dim]Total products needing replenishment: [bold yellow]{len(low_stock)}[/] items[/]\n")
    else:
        print("\n" + "=" * 60)
        print("              LOW STOCK WATCHLIST (< 50 UNITS)")
        print("=" * 60)
        for _, row in low_stock.iterrows():
            print(f"  {row['MedicineID']} | {row['Name']} | Stock: {row['Stock']} | Mfr: {row['Manufacturer']}")
        print()

# ==================== 6. RECORD NEW SALE (POS) ====================

def record_sale():
    """Interactive POS terminal to record sales and adjust inventory in real time."""
    med_df = load_medicines()
    sales_df = load_sales()

    if HAS_RICH:
        console.print(Panel("[bold cyan]POINT OF SALE · DISPENSING COUNTER[/]", box=box.ROUNDED, border_style="cyan"))
        med_id = Prompt.ask("[bold yellow]Enter Medicine ID (e.g. M001)[/]").strip().upper()
    else:
        print("\n" + "=" * 70)
        print("                 RECORD NEW SALE")
        print("=" * 70)
        med_id = input("Enter Medicine ID (e.g., M001): ").strip().upper()

    match = med_df[med_df['MedicineID'] == med_id]
    if match.empty:
        if HAS_RICH:
            console.print(f"[bold red]✖ Error:[/] Medicine ID '{med_id}' not found in database!\n")
        else:
            print(f">> Medicine ID '{med_id}' not found!\n")
        return

    med = match.iloc[0]

    # Display Product Card
    if HAS_RICH:
        card = Table.grid(padding=1)
        card.add_column(style="bold cyan", width=15)
        card.add_column(style="bold white")
        card.add_row("Medicine :", f"{med['Name']} ({med['Category']})")
        card.add_row("Manufacturer :", f"{med['Manufacturer']}")
        card.add_row("Retail Price :", f"₹{med['SellingPrice']:.2f} per unit")
        card.add_row("Available Stock :", f"{med['Stock']} units in storage")

        console.print(Panel(card, title="Selected Medicine Info", border_style="blue", box=box.ROUNDED))
    else:
        print(f"Medicine : {med['Name']} | Price: Rs. {med['SellingPrice']} | Stock: {med['Stock']}")

    # Ask for Quantity
    try:
        if HAS_RICH:
            qty = IntPrompt.ask("[bold green]Enter quantity sold[/]")
        else:
            qty = int(input("Enter quantity sold: "))
    except ValueError:
        if HAS_RICH:
            console.print("[bold red]✖ Invalid quantity! Please enter a valid whole number.[/]\n")
        else:
            print(">> Invalid quantity.\n")
        return

    if qty <= 0:
        if HAS_RICH:
            console.print("[bold red]✖ Quantity must be greater than zero.[/]\n")
        else:
            print(">> Quantity must be positive.\n")
        return

    if qty > med['Stock']:
        if HAS_RICH:
            console.print(f"[bold red]✖ Insufficient inventory![/] Only {med['Stock']} units currently available.\n")
        else:
            print(f">> Insufficient stock! Only {med['Stock']} available.\n")
        return

    total = qty * med['SellingPrice']

    # Generate new Sale ID cleanly
    if not sales_df.empty and 'SaleID' in sales_df.columns:
        valid_ids = sales_df['SaleID'].dropna().astype(str)
        numeric_ids = []
        for sid in valid_ids:
            try:
                numeric_ids.append(int(sid.lstrip('S')))
            except ValueError:
                continue
        last_id = max(numeric_ids) if numeric_ids else 0
        new_id = f"S{last_id + 1:03d}"
    else:
        new_id = "S001"

    now = datetime.now()
    new_date_str = now.strftime('%Y-%m-%d %H:%M:%S')

    new_sale = pd.DataFrame([{
        'SaleID': new_id,
        'Date': new_date_str,
        'MedicineID': med_id,
        'Name': med['Name'],
        'Category': med['Category'],
        'Quantity': qty,
        'SellingPrice': med['SellingPrice'],
        'TotalAmount': total
    }])

    sales_df = pd.concat([sales_df, new_sale], ignore_index=True)
    save_sales(sales_df)

    med_df.loc[med_df['MedicineID'] == med_id, 'Stock'] -= qty
    save_medicines(med_df)

    new_stock = med['Stock'] - qty

    if HAS_RICH:
        receipt = Table(box=box.DOUBLE, title="DISPENSING INVOICE RECEIPT", border_style="bright_green")
        receipt.add_column("Item", style="bold white")
        receipt.add_column("Details", style="cyan")
        receipt.add_row("Invoice Number", new_id)
        receipt.add_row("Timestamp", now.strftime('%d-%b-%Y %I:%M %p'))
        receipt.add_row("Medicine", f"{med['Name']}")
        receipt.add_row("Unit Price", f"₹{med['SellingPrice']:.2f}")
        receipt.add_row("Quantity Dispensed", f"{qty} units")
        receipt.add_row("Net Amount Payable", f"[bold green]₹{total:,.2f}[/]")
        receipt.add_row("Remaining Inventory", f"{new_stock} units")

        console.print()
        console.print(receipt)
        console.print("[bold green]✔ Transaction completed successfully and stock synchronized.[/]\n")
    else:
        print(f"\n>> Sale recorded! Invoice: {new_id} | Total: Rs. {total} | Stock Remaining: {new_stock}\n")

# ==================== 7. SALES SUMMARY REPORT ====================

def sales_summary():
    """Display comprehensive business intelligence and analytics using Pandas."""
    sales_df = load_sales()

    if sales_df.empty:
        if HAS_RICH:
            console.print("[yellow]No sales transactions recorded yet.[/]\n")
        else:
            print("No sales records available.\n")
        return

    total_revenue = sales_df['TotalAmount'].sum()
    total_txn = len(sales_df)
    avg_sale = sales_df['TotalAmount'].mean()
    total_units = sales_df['Quantity'].sum()
    max_sale_row = sales_df.loc[sales_df['TotalAmount'].idxmax()]

    if HAS_RICH:
        c1 = Panel(f"[bold green]₹{total_revenue:,.2f}[/]\n[dim]Gross Revenue[/]", title="Revenue", box=box.ROUNDED)
        c2 = Panel(f"[bold cyan]{total_txn:,}[/]\n[dim]Transactions[/]", title="Invoices", box=box.ROUNDED)
        c3 = Panel(f"[bold yellow]₹{avg_sale:,.2f}[/]\n[dim]Avg Basket Size[/]", title="Average Ticket", box=box.ROUNDED)
        c4 = Panel(f"[bold magenta]{total_units:,}[/]\n[dim]Packs Dispensed[/]", title="Units Sold", box=box.ROUNDED)

        console.print(Columns([c1, c2, c3, c4]))
        console.print(f"[dim]Peak Individual Invoice:[/] [bold white]₹{max_sale_row['TotalAmount']:,.2f}[/] ({max_sale_row['Name']} · {max_sale_row['SaleID']})\n")

        # Top 5 Best Sellers
        t5_table = Table(title="🏆 Top 5 Best-Selling Medicines by Volume", box=box.ROUNDED, header_style="bold white on dark_blue")
        t5_table.add_column("Rank", justify="center", style="bold cyan", width=6)
        t5_table.add_column("Medicine Name", style="bold white")
        t5_table.add_column("Quantity Sold", justify="right", style="bold green")
        t5_table.add_column("Gross Sales (₹)", justify="right", style="bold yellow")

        top_by_qty = sales_df.groupby('Name').agg({'Quantity': 'sum', 'TotalAmount': 'sum'}).sort_values('Quantity', ascending=False).head(5)
        for rank, (name, r) in enumerate(top_by_qty.iterrows(), 1):
            t5_table.add_row(f"#{rank}", name, f"{int(r['Quantity'])} units", f"₹{r['TotalAmount']:,.2f}")
        console.print(t5_table)
        console.print()

        # Category Revenue
        cat_table = Table(title="📊 Revenue Breakdown by Therapeutic Category", box=box.ROUNDED, header_style="bold white on purple4")
        cat_table.add_column("Category", style="bold white")
        cat_table.add_column("Revenue (₹)", justify="right", style="bold green")
        cat_table.add_column("Revenue Share", justify="right", style="bold yellow")

        cat_rev = sales_df.groupby('Category')['TotalAmount'].sum().sort_values(ascending=False)
        for cat, rev in cat_rev.items():
            pct = (rev / total_revenue) * 100
            cat_table.add_row(cat, f"₹{rev:,.2f}", f"{pct:.1f}%")
        console.print(cat_table)
        console.print()

        # Recent Daily Trend
        daily = sales_df.groupby(sales_df['Date'].dt.date)['TotalAmount'].sum().tail(7)
        d_table = Table(title="📅 Daily Revenue (Recent Activity)", box=box.ROUNDED, header_style="bold white on navy_blue")
        d_table.add_column("Date", justify="center", style="bold cyan")
        d_table.add_column("Daily Sales (₹)", justify="right", style="bold green")
        d_table.add_column("Trend Indicator", justify="center")

        avg_daily = daily.mean()
        for dt, rev in daily.items():
            dt_str = dt.strftime('%d-%b-%Y') if hasattr(dt, 'strftime') else str(dt)
            ind = "[bold green]▲ Above Avg[/]" if rev >= avg_daily else "[dim yellow]▼ Normal[/]"
            d_table.add_row(dt_str, f"₹{rev:,.2f}", ind)
        console.print(d_table)
        console.print()

    else:
        print("\n" + "=" * 70)
        print("                      SALES SUMMARY REPORT")
        print("=" * 70)
        print(f"Total Revenue                : Rs. {total_revenue:,.2f}")
        print(f"Total Transactions           : {total_txn}")
        print(f"Average Sale Value           : Rs. {avg_sale:,.2f}")
        print(f"Highest Single Sale          : Rs. {max_sale_row['TotalAmount']} ({max_sale_row['Name']})")
        print("\n--- Revenue by Category ---")
        cat_rev = sales_df.groupby('Category')['TotalAmount'].sum().sort_values(ascending=False)
        for cat, rev in cat_rev.items():
            print(f"  {cat:25s} : Rs. {rev:,.2f}")
        print()

# ==================== 8. MULTI-PERIOD TOP SELLERS (NEW FEATURE) ====================

def top_selling_analysis():
    """Multi-period top-selling intelligence: Month, Quarter, and Full Year."""
    sales_df = load_sales()

    if sales_df.empty:
        if HAS_RICH:
            console.print("[yellow]No sales transactions recorded yet.[/]\n")
        return

    # Extract date boundaries
    latest_date = sales_df['Date'].max()
    curr_year = latest_date.year
    curr_month = latest_date.month
    curr_quarter = latest_date.quarter
    month_name = latest_date.strftime('%B %Y')
    qtr_name = f"Q{curr_quarter} {curr_year}"

    # Filter by period
    month_df = sales_df[(sales_df['Date'].dt.year == curr_year) & (sales_df['Date'].dt.month == curr_month)]
    quarter_df = sales_df[(sales_df['Date'].dt.year == curr_year) & (sales_df['Date'].dt.quarter == curr_quarter)]
    year_df = sales_df[sales_df['Date'].dt.year == curr_year]

    def get_top_k(df, k=5):
        if df.empty:
            return pd.DataFrame(columns=['Name', 'Quantity', 'TotalAmount', 'Category'])
        agg = df.groupby(['Name', 'Category']).agg({
            'Quantity': 'sum',
            'TotalAmount': 'sum'
        }).reset_index().sort_values('Quantity', ascending=False).head(k)
        return agg

    top_m = get_top_k(month_df, 5)
    top_q = get_top_k(quarter_df, 5)
    top_y = get_top_k(year_df, 5)

    month_rev = month_df['TotalAmount'].sum()
    quarter_rev = quarter_df['TotalAmount'].sum()
    year_rev = year_df['TotalAmount'].sum()

    if HAS_RICH:
        # Header banner
        console.print(Panel(
            f"[bold cyan]🏆 PHARMATRACK PERIOD SALES INTELLIGENCE[/]\n"
            f"[dim]Tracking best-performing medicines across {month_name} · {qtr_name} · Full Year {curr_year}[/]",
            box=box.ROUNDED,
            border_style="bright_cyan"
        ))

        # Comparative Side-by-Side Table
        comp_table = Table(
            title="🥇 Multi-Period Top 5 Best-Selling Medicines Comparison",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_blue"
        )
        comp_table.add_column("Rank", justify="center", style="bold cyan", width=6)
        comp_table.add_column(f"This Month ({latest_date.strftime('%b %Y')})", style="bold white")
        comp_table.add_column(f"This Quarter ({qtr_name})", style="bold white")
        comp_table.add_column(f"This Year ({curr_year})", style="bold white")

        medals = ["🥇 #1", "🥈 #2", "🥉 #3", "   #4", "   #5"]

        for idx in range(5):
            # Month
            if idx < len(top_m):
                rm = top_m.iloc[idx]
                pct_m = (rm['TotalAmount'] / month_rev * 100) if month_rev > 0 else 0
                cell_m = f"[bold green]{rm['Name']}[/]\n[dim]{int(rm['Quantity'])} units · ₹{rm['TotalAmount']:,.0f} ({pct_m:.1f}%)[/]"
            else:
                cell_m = "[dim]---[/]"

            # Quarter
            if idx < len(top_q):
                rq = top_q.iloc[idx]
                pct_q = (rq['TotalAmount'] / quarter_rev * 100) if quarter_rev > 0 else 0
                cell_q = f"[bold cyan]{rq['Name']}[/]\n[dim]{int(rq['Quantity'])} units · ₹{rq['TotalAmount']:,.0f} ({pct_q:.1f}%)[/]"
            else:
                cell_q = "[dim]---[/]"

            # Year
            if idx < len(top_y):
                ry = top_y.iloc[idx]
                pct_y = (ry['TotalAmount'] / year_rev * 100) if year_rev > 0 else 0
                cell_y = f"[bold yellow]{ry['Name']}[/]\n[dim]{int(ry['Quantity'])} units · ₹{ry['TotalAmount']:,.0f} ({pct_y:.1f}%)[/]"
            else:
                cell_y = "[dim]---[/]"

            comp_table.add_row(medals[idx], cell_m, cell_q, cell_y)

        console.print(comp_table)
        console.print()

        # Period Totals Comparison Cards
        c_m = Panel(f"[bold green]₹{month_rev:,.2f}[/]\n[dim]{int(month_df['Quantity'].sum())} units sold[/]", title=f"Month ({latest_date.strftime('%b')})", box=box.ROUNDED)
        c_q = Panel(f"[bold cyan]₹{quarter_rev:,.2f}[/]\n[dim]{int(quarter_df['Quantity'].sum())} units sold[/]", title=f"Quarter ({qtr_name})", box=box.ROUNDED)
        c_y = Panel(f"[bold yellow]₹{year_rev:,.2f}[/]\n[dim]{int(year_df['Quantity'].sum())} units sold[/]", title=f"Annual ({curr_year})", box=box.ROUNDED)
        console.print(Columns([c_m, c_q, c_y]))
        console.print()

    else:
        print("\n" + "=" * 70)
        print("          MULTI-PERIOD TOP SELLING MEDICINES")
        print("=" * 70)
        print(f"THIS MONTH ({month_name}) - Revenue: Rs. {month_rev:,.2f}")
        for i, (_, r) in enumerate(top_m.iterrows(), 1):
            print(f"  #{i} {r['Name']:<22} : {int(r['Quantity'])} units | Rs. {r['TotalAmount']:,.2f}")
        print(f"\nTHIS QUARTER ({qtr_name}) - Revenue: Rs. {quarter_rev:,.2f}")
        for i, (_, r) in enumerate(top_q.iterrows(), 1):
            print(f"  #{i} {r['Name']:<22} : {int(r['Quantity'])} units | Rs. {r['TotalAmount']:,.2f}")
        print(f"\nTHIS YEAR ({curr_year}) - Revenue: Rs. {year_rev:,.2f}")
        for i, (_, r) in enumerate(top_y.iterrows(), 1):
            print(f"  #{i} {r['Name']:<22} : {int(r['Quantity'])} units | Rs. {r['TotalAmount']:,.2f}")
        print()

# ==================== 9. FINANCING & CREDIT LEDGER (NEW FEATURE) ====================

def credit_financing_menu():
    """Whole financing ledger for hospital supplies, clinic orders, and patient credit."""
    while True:
        credit_df = load_credit()
        
        # Summary calculations
        total_credit = credit_df['TotalAmount'].sum() if not credit_df.empty else 0.0
        total_paid = credit_df['PaidAmount'].sum() if not credit_df.empty else 0.0
        total_outstanding = credit_df['BalanceDue'].sum() if not credit_df.empty else 0.0
        overdue_df = credit_df[credit_df['Status'] == 'OVERDUE']
        total_overdue = overdue_df['BalanceDue'].sum() if not overdue_df.empty else 0.0

        if HAS_RICH:
            console.print(Panel(
                "[bold cyan]💳 FINANCING & CREDIT MANAGEMENT LEDGER (UDHAAR REGISTER)[/]\n"
                "[dim]B2B Hospital Dispatches · Doctor Clinic Consignments · Regular Patient Credit[/]",
                box=box.ROUNDED,
                border_style="bright_cyan"
            ))

            # Financial metric cards
            card1 = Panel(f"[bold green]₹{total_credit:,.2f}[/]\n[dim]Total Credit Dispatched[/]", title="Gross Credit", box=box.ROUNDED)
            card2 = Panel(f"[bold cyan]₹{total_paid:,.2f}[/]\n[dim]Total Cash Recovered[/]", title="Recovered", box=box.ROUNDED)
            card3 = Panel(f"[bold yellow]₹{total_outstanding:,.2f}[/]\n[dim]Active Receivables[/]", title="Outstanding Due", box=box.ROUNDED)
            card4 = Panel(f"[bold red]₹{total_overdue:,.2f}[/]\n[dim]{len(overdue_df)} Overdue Accounts[/]", title="Capital at Risk", box=box.ROUNDED)

            console.print(Columns([card1, card2, card3, card4]))
            console.print()

            # Credit Submenu
            sub_table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2), border_style="cyan")
            sub_table.add_column("Option", style="bold cyan", width=6)
            sub_table.add_column("Action", style="bold white")

            sub_table.add_row("[1]", "📋 View Complete Credit Ledger & Accounts")
            sub_table.add_row("[2]", "📦 Dispatch New Credit Shipment / B2B Order")
            sub_table.add_row("[3]", "💵 Record Payment / Settle Customer Due")
            sub_table.add_row("[4]", "🚨 Overdue Defaulters & High-Risk Accounts")
            sub_table.add_row("[0]", "🔙 Return to Main Menu")

            console.print(sub_table)
            c_choice = Prompt.ask("\n[bold cyan]Select an option[/] [dim](0-4)[/]").strip()
        else:
            print("\n" + "=" * 70)
            print("             FINANCING & CREDIT MANAGEMENT LEDGER")
            print("=" * 70)
            print(f"Total Extended: Rs. {total_credit:,.2f} | Recovered: Rs. {total_paid:,.2f} | Due: Rs. {total_outstanding:,.2f}")
            print("-" * 70)
            print("  1. View Complete Credit Ledger")
            print("  2. Dispatch New Credit Shipment")
            print("  3. Record Payment / Settle Balance")
            print("  4. Overdue Defaulters Watchlist")
            print("  0. Return to Main Menu")
            c_choice = input("Enter choice (0-4): ").strip()

        if c_choice == '1':
            view_credit_ledger(credit_df)
        elif c_choice == '2':
            record_credit_order()
        elif c_choice == '3':
            settle_credit_balance()
        elif c_choice == '4':
            view_overdue_accounts(credit_df)
        elif c_choice == '0':
            break
        else:
            print("Invalid choice!")

        if HAS_RICH:
            Prompt.ask("\n[dim italic]Press Enter to continue in financing ledger...[/]")
            console.print()
        else:
            input("\nPress Enter to continue...")

def view_credit_ledger(df):
    """Render the full credit ledger with real-time balance calculations."""
    if df.empty:
        if HAS_RICH:
            console.print("[yellow]No credit orders recorded.[/]\n")
        else:
            print("No credit accounts found.\n")
        return

    if HAS_RICH:
        table = Table(
            title="📜 Complete Credit & Financing Account Ledger",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_blue",
            show_lines=True
        )
        table.add_column("Credit ID", justify="center", style="bold cyan", width=8)
        table.add_column("Customer / Institution", style="bold white")
        table.add_column("Account Type", style="dim")
        table.add_column("Order Summary", style="dim", width=26)
        table.add_column("Total (₹)", justify="right", style="bold white")
        table.add_column("Paid (₹)", justify="right", style="bold green")
        table.add_column("Balance Due (₹)", justify="right", style="bold yellow")
        table.add_column("Due Date", justify="center")
        table.add_column("Status", justify="center")

        for _, row in df.iterrows():
            st = str(row['Status'])
            if st == 'SETTLED':
                badge = "[bold white on dark_green] SETTLED [/]"
            elif st == 'OVERDUE':
                badge = "[bold white on red] OVERDUE [/]"
            elif st == 'PARTIAL':
                badge = "[bold black on yellow] PARTIAL [/]"
            else:
                badge = "[bold cyan]PENDING[/]"

            due_str = row['DueDate'].strftime('%d-%b-%Y') if pd.notna(row['DueDate']) else "N/A"
            bal = float(row['BalanceDue'])
            bal_str = f"[bold red]₹{bal:,.2f}[/]" if bal > 0 and st == 'OVERDUE' else f"₹{bal:,.2f}"

            table.add_row(
                str(row['CreditID']),
                f"{row['CustomerName']}\n[dim]{row['Contact']}[/]",
                str(row['AccountType']),
                str(row['Description']),
                f"₹{row['TotalAmount']:,.2f}",
                f"₹{row['PaidAmount']:,.2f}",
                bal_str,
                due_str,
                badge
            )
        console.print(table)
    else:
        print("\n" + "=" * 80)
        print("                        CREDIT LEDGER")
        print("=" * 80)
        for _, row in df.iterrows():
            print(f"[{row['CreditID']}] {row['CustomerName']} ({row['AccountType']}) | Total: Rs. {row['TotalAmount']:,.2f} | Bal: Rs. {row['BalanceDue']:,.2f} | Status: {row['Status']}")
        print()

def record_credit_order():
    """Dispatch a new credit shipment or large bulk order on credit."""
    df = load_credit()

    if HAS_RICH:
        console.print(Panel(
            "[bold cyan]📦 DISPATCH NEW CREDIT SHIPMENT / B2B BULK ORDER[/]\n"
            "[dim]Register shipments for Hospitals, Clinics, or Chronic Credit Accounts[/]",
            box=box.ROUNDED,
            border_style="cyan"
        ))
    else:
        print("\n--- DISPATCH NEW CREDIT ORDER ---")

    # Generate Credit ID
    if not df.empty and 'CreditID' in df.columns:
        numeric_ids = []
        for cid in df['CreditID'].dropna().astype(str):
            try:
                numeric_ids.append(int(cid.lstrip('CR')))
            except ValueError:
                continue
        next_num = max(numeric_ids) + 1 if numeric_ids else 1
        new_id = f"CR{next_num:03d}"
    else:
        new_id = "CR001"

    if HAS_RICH:
        console.print(f"[bold cyan]Generated Credit Voucher ID:[/] [bold bright_white]{new_id}[/]\n")
    else:
        print(f"Assigned Credit ID: {new_id}")

    # Customer Name
    while True:
        prompt_txt = "Enter Customer / Hospital / Clinic Name"
        name = Prompt.ask(f"[bold yellow]{prompt_txt}[/]").strip() if HAS_RICH else input(f"{prompt_txt}: ").strip()
        if name:
            break

    # Account Type
    acc_types = ["Hospital / B2B", "Clinic / Doctor", "Patient / Retail"]
    if HAS_RICH:
        console.print("Account Type: [1] Hospital / B2B   [2] Clinic / Doctor   [3] Patient / Retail")
        t_choice = Prompt.ask("[bold yellow]Select Account Type (1-3)[/]", default="1").strip()
    else:
        t_choice = input("Account Type: 1. Hospital, 2. Clinic, 3. Patient [1]: ").strip() or "1"
    
    acc_type = acc_types[int(t_choice)-1] if t_choice in ['1', '2', '3'] else "Hospital / B2B"

    # Contact Phone
    contact = Prompt.ask("[bold yellow]Enter Contact Phone Number[/]", default="9876543210").strip() if HAS_RICH else input("Contact Number [9876543210]: ").strip() or "9876543210"

    # Order Description
    desc = Prompt.ask("[bold yellow]Order Description / Shipped Items[/]").strip() if HAS_RICH else input("Order Description / Shipped Items: ").strip()
    if not desc:
        desc = "Bulk Pharmaceutical Consignment"

    # Invoice Total Amount
    while True:
        try:
            total_amt = FloatPrompt.ask("[bold yellow]Total Invoice Amount (₹)[/]") if HAS_RICH else float(input("Total Invoice Amount (Rs): "))
            if total_amt > 0:
                break
            print("Amount must be greater than zero!")
        except ValueError:
            print("Please enter a valid amount.")

    # Upfront Advance / Down Payment
    while True:
        try:
            paid_amt = FloatPrompt.ask("[bold yellow]Upfront Advance Paid (₹)[/]", default=0.0) if HAS_RICH else float(input("Advance Paid (Rs) [0.0]: ") or "0")
            if 0 <= paid_amt <= total_amt:
                break
            print("Paid amount cannot exceed total invoice amount or be negative!")
        except ValueError:
            print("Please enter a valid amount.")

    # Payment Credit Terms (Days)
    credit_days = IntPrompt.ask("[bold yellow]Credit Payment Window (Days)[/]", default=30) if HAS_RICH else int(input("Credit Window in Days [30]: ") or "30")

    now = datetime.now()
    due_dt = now + timedelta(days=credit_days)
    bal_due = total_amt - paid_amt

    if bal_due <= 0:
        status = 'SETTLED'
    elif paid_amt > 0:
        status = 'PARTIAL'
    else:
        status = 'PENDING'

    new_row = pd.DataFrame([{
        'CreditID': new_id,
        'Date': now,
        'CustomerName': name,
        'AccountType': acc_type,
        'Contact': contact,
        'Description': desc,
        'TotalAmount': total_amt,
        'PaidAmount': paid_amt,
        'BalanceDue': bal_due,
        'DueDate': due_dt,
        'Status': status
    }])

    df = pd.concat([df, new_row], ignore_index=True)
    save_credit(df)

    if HAS_RICH:
        challan = Table(box=box.DOUBLE, title="CREDIT DISPATCH DELIVERY CHALLAN", border_style="bright_cyan")
        challan.add_column("Particulars", style="bold white")
        challan.add_column("Value / Details", style="cyan")
        challan.add_row("Challan ID", new_id)
        challan.add_row("Date & Time", now.strftime('%d-%b-%Y %I:%M %p'))
        challan.add_row("Account Name", f"{name} ({acc_type})")
        challan.add_row("Contact", contact)
        challan.add_row("Consignment", desc)
        challan.add_row("Gross Shipment Value", f"₹{total_amt:,.2f}")
        challan.add_row("Advance Received", f"₹{paid_amt:,.2f}")
        challan.add_row("Remaining Balance Due", f"[bold yellow]₹{bal_due:,.2f}[/]")
        challan.add_row("Payment Due Date", f"[bold red]{due_dt.strftime('%d-%b-%Y')} ({credit_days} days)[/]")

        console.print()
        console.print(challan)
        console.print("[bold green]✔ Credit shipment logged and added to receivables ledger.[/]\n")
    else:
        print(f"\n>> Credit Order {new_id} recorded for {name}! Balance Due: Rs. {bal_due:,.2f} due on {due_dt.strftime('%d-%b-%Y')}\n")

def settle_credit_balance():
    """Record payment collection from customer/hospital to reduce credit balance."""
    df = load_credit()

    if df.empty:
        if HAS_RICH:
            console.print("[yellow]No credit accounts available.[/]\n")
        return

    # Filter unsettled accounts
    unsettled = df[df['BalanceDue'] > 0]
    if unsettled.empty:
        if HAS_RICH:
            console.print("[bold green]✔ All credit accounts are 100% settled! No pending dues.[/]\n")
        else:
            print(">> All credit accounts are fully paid.\n")
        return

    if HAS_RICH:
        query = Prompt.ask("\n[bold cyan]Enter Customer Name or Credit ID to collect payment[/]").strip()
    else:
        query = input("\nEnter Customer Name or Credit ID: ").strip()

    matches = df[
        (df['CreditID'].str.contains(query, case=False, na=False)) |
        (df['CustomerName'].str.contains(query, case=False, na=False))
    ]

    if matches.empty:
        if HAS_RICH:
            console.print(f"[bold red]✖ No credit account matching '{query}' found.[/]\n")
        return

    if len(matches) > 1:
        if HAS_RICH:
            console.print("[yellow]Multiple accounts matched. Please enter the specific Credit ID:[/]")
            for _, r in matches.iterrows():
                console.print(f"  • [cyan]{r['CreditID']}[/]: {r['CustomerName']} (Due: ₹{r['BalanceDue']:,.2f})")
            cid = Prompt.ask("[bold cyan]Credit ID[/]").strip().upper()
        else:
            cid = input("Enter specific Credit ID: ").strip().upper()
        target = df[df['CreditID'] == cid]
    else:
        target = matches

    if target.empty:
        print("Account not found.")
        return

    idx = target.index[0]
    row = df.loc[idx]
    current_due = float(row['BalanceDue'])

    if current_due <= 0:
        if HAS_RICH:
            console.print(f"[bold green]✔ This account ({row['CreditID']} · {row['CustomerName']}) is already fully settled![/]\n")
        return

    if HAS_RICH:
        console.print(Panel(
            f"[bold white]Customer:[/] [cyan]{row['CustomerName']}[/] ({row['AccountType']})\n"
            f"[bold white]Invoice Total:[/] ₹{row['TotalAmount']:,.2f}  |  [bold white]Already Paid:[/] ₹{row['PaidAmount']:,.2f}\n"
            f"[bold yellow]Outstanding Balance Due:[/] [bold red]₹{current_due:,.2f}[/]",
            title=f"Account: {row['CreditID']}",
            box=box.ROUNDED
        ))

        pay_amt = FloatPrompt.ask(f"[bold green]Enter payment amount received (Up to ₹{current_due:,.2f})[/]")
    else:
        print(f"Customer: {row['CustomerName']} | Outstanding Due: Rs. {current_due:,.2f}")
        pay_amt = float(input("Enter payment amount received: "))

    if pay_amt <= 0:
        print("Payment amount must be greater than zero.")
        return

    if pay_amt > current_due:
        pay_amt = current_due  # Cap at full clearance

    new_paid = float(row['PaidAmount']) + pay_amt
    new_bal = float(row['TotalAmount']) - new_paid
    new_status = 'SETTLED' if new_bal <= 0 else 'PARTIAL'

    df.at[idx, 'PaidAmount'] = new_paid
    df.at[idx, 'BalanceDue'] = new_bal
    df.at[idx, 'Status'] = new_status
    save_credit(df)

    if HAS_RICH:
        receipt = Table(box=box.DOUBLE, title="PAYMENT COLLECTION RECEIPT", border_style="bright_green")
        receipt.add_column("Details", style="bold white")
        receipt.add_column("Value", style="cyan")
        receipt.add_row("Credit Account", f"{row['CreditID']} · {row['CustomerName']}")
        receipt.add_row("Payment Date", datetime.now().strftime('%d-%b-%Y %I:%M %p'))
        receipt.add_row("Amount Received", f"[bold green]₹{pay_amt:,.2f}[/]")
        receipt.add_row("Updated Total Paid", f"₹{new_paid:,.2f}")
        receipt.add_row("Remaining Balance", f"[bold yellow]₹{new_bal:,.2f}[/]")
        receipt.add_row("Account Status", f"[bold green]{new_status}[/]" if new_status == 'SETTLED' else f"[yellow]{new_status}[/]")

        console.print()
        console.print(receipt)
        console.print("[bold green]✔ Payment logged and balance updated.[/]\n")
    else:
        print(f"\n>> Payment of Rs. {pay_amt:,.2f} recorded! New balance due: Rs. {new_bal:,.2f} ({new_status})\n")

def view_overdue_accounts(df):
    """Filter and alert on overdue credit accounts requiring immediate collection."""
    if df.empty:
        if HAS_RICH:
            console.print("[yellow]No credit ledger records.[/]\n")
        return

    today = datetime.now()
    overdue = df[(df['BalanceDue'] > 0) & (df['DueDate'] < today)].copy()

    if overdue.empty:
        if HAS_RICH:
            console.print("[bold green]✔ Excellent! Zero overdue accounts. All payments are on schedule.[/]\n")
        else:
            print(">> No overdue credit accounts found.\n")
        return

    overdue['DaysOverdue'] = (today - overdue['DueDate']).dt.days

    if HAS_RICH:
        table = Table(
            title="🚨 OVERDUE DEFAULTER WATCHLIST (IMMEDIATE RECOVERY REQUIRED)",
            box=box.ROUNDED,
            header_style="bold bright_white on dark_red"
        )
        table.add_column("Credit ID", justify="center", style="bold red")
        table.add_column("Customer / Hospital", style="bold white")
        table.add_column("Contact Phone", style="bold yellow")
        table.add_column("Overdue Amount (₹)", justify="right", style="bold red")
        table.add_column("Due Date", justify="center")
        table.add_column("Days Past Due", justify="center", style="bold red")

        total_due = 0.0
        for _, r in overdue.iterrows():
            total_due += float(r['BalanceDue'])
            table.add_row(
                str(r['CreditID']),
                f"{r['CustomerName']}\n[dim]{r['AccountType']}[/]",
                str(r['Contact']),
                f"₹{r['BalanceDue']:,.2f}",
                r['DueDate'].strftime('%d-%b-%Y'),
                f"{r['DaysOverdue']} days late"
            )

        console.print(table)
        console.print(f"[bold red]Total High-Risk Overdue Capital:[/] [bold bright_white]₹{total_due:,.2f}[/]\n")
    else:
        print("\n" + "=" * 70)
        print("                 OVERDUE CREDIT WATCHLIST")
        print("=" * 70)
        for _, r in overdue.iterrows():
            print(f"  {r['CreditID']} | {r['CustomerName']} | Phone: {r['Contact']} | Overdue: Rs. {r['BalanceDue']:,.2f} ({r['DaysOverdue']} days)")
        print()

# ==================== 10. BUSINESS ANALYTICS CHARTS ====================

def business_charts_menu():
    """Interactive visual analytics menu to select or generate all charts."""
    palette = get_theme_palette()
    theme_name = palette["name"]

    while True:
        if HAS_RICH:
            console.print(Panel(
                f"[bold cyan]📊 PHARMATRACK BUSINESS VISUALIZATION SUITE[/]\n"
                f"[dim]Active Appearance Theme: [bold white]{theme_name}[/][/]",
                box=box.ROUNDED,
                border_style="bright_cyan"
            ))

            t = Table(box=box.ROUNDED, show_header=False, padding=(0, 2), border_style="cyan")
            t.add_column("No", style="bold cyan", width=6)
            t.add_column("Visualization Target", style="bold white")

            t.add_row("[1]", "📊 Bar Chart  - Top 10 Selling Medicines (Volume)")
            t.add_row("[2]", "🥧 Donut Chart - Revenue Share by Therapeutic Category")
            t.add_row("[3]", "📈 Line Chart - Daily Sales Trajectory & Revenue Trend")
            t.add_row("[4]", "📉 Histogram  - Transaction Invoice Amount Distribution")
            t.add_row("[5]", "🚀 Render & Export All 4 Charts in Sequence")
            t.add_row("[0]", "🔙 Return to Main Menu")

            console.print(t)
            ch = Prompt.ask("\n[bold cyan]Select chart to view[/] [dim](0-5)[/]").strip()
        else:
            print("\n" + "=" * 60)
            print(f"       BUSINESS VISUALIZATION SUITE [{theme_name}]")
            print("=" * 60)
            print("  1. Bar Chart  - Top 10 Selling Medicines")
            print("  2. Donut Chart - Category Revenue Share")
            print("  3. Line Chart - Daily Revenue Trend")
            print("  4. Histogram  - Sale Amount Distribution")
            print("  5. Export All Charts")
            print("  0. Back to Main Menu")
            ch = input("Enter choice (0-5): ").strip()

        if ch == '1':
            chart_top_medicines()
        elif ch == '2':
            chart_category_revenue()
        elif ch == '3':
            chart_daily_trend()
        elif ch == '4':
            chart_sale_histogram()
        elif ch == '5':
            chart_top_medicines()
            chart_category_revenue()
            chart_daily_trend()
            chart_sale_histogram()
            if HAS_RICH:
                console.print("[bold green]✔ All charts successfully rendered and saved![/]\n")
        elif ch == '0':
            break
        else:
            print("Invalid choice!")

        if HAS_RICH:
            Prompt.ask("[dim italic]Press Enter to continue in visualization suite...[/]")
            console.print()
        else:
            input("Press Enter to continue...")

# ---------- Chart 1: Bar Chart ----------
def chart_top_medicines():
    """Horizontal bar chart showing top 10 medicines by total quantity sold."""
    sales_df = load_sales()
    pal = get_theme_palette()

    top = sales_df.groupby('Name')['Quantity'].sum().sort_values(ascending=True).tail(10)

    fig, ax = plt.subplots(figsize=(10, 6), dpi=120)
    fig.patch.set_facecolor(pal['fig_bg'])
    ax.set_facecolor(pal['ax_bg'])

    bars = ax.barh(top.index, top.values, color=pal['bar'], edgecolor=pal['bar_edge'], height=0.65)

    for bar in bars:
        w = bar.get_width()
        ax.text(w + 1.2, bar.get_y() + bar.get_height()/2, f'{int(w)} units', va='center', fontsize=9, fontweight='bold', color=pal['text'])

    ax.set_xlabel('Total Quantity Dispensed', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_ylabel('Medicine', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_title('Top 10 Best-Selling Medicines · Volume Analysis', fontsize=13, fontweight='bold', pad=15, color=pal['text'])

    ax.tick_params(colors=pal['text'])
    ax.grid(True, linestyle=':', color=pal['grid'], alpha=0.6)
    for s in ax.spines.values():
        s.set_color(pal['border'])

    plt.tight_layout()
    out_file = os.path.join(BASE_DIR, "chart_top_medicines.png")
    plt.savefig(out_file, dpi=150, facecolor=fig.get_facecolor(), edgecolor='none')
    if HAS_RICH:
        console.print(f"[bold green]✔[/] Bar chart saved to [cyan]{out_file}[/]. Opening window...")
    else:
        print(f">> Chart saved to {out_file}")
    plt.show()

# ---------- Chart 2: Donut Chart ----------
def chart_category_revenue():
    """Donut chart showing revenue distribution across therapeutic categories."""
    sales_df = load_sales()
    pal = get_theme_palette()

    cat_rev = sales_df.groupby('Category')['TotalAmount'].sum().sort_values(ascending=False)
    colors = pal['donut'][:len(cat_rev)]

    fig, ax = plt.subplots(figsize=(8, 8), dpi=120)
    fig.patch.set_facecolor(pal['fig_bg'])
    ax.set_facecolor(pal['ax_bg'])

    wedges, texts, autotexts = ax.pie(
        cat_rev.values,
        labels=cat_rev.index,
        autopct='%1.1f%%',
        colors=colors,
        startangle=140,
        pctdistance=0.8,
        wedgeprops=dict(width=0.45, edgecolor=pal['fig_bg'], linewidth=2)
    )

    for t in texts:
        t.set_color(pal['text'])
        t.set_fontsize(10)
    for at in autotexts:
        at.set_color(pal['fig_bg'] if pal['fig_bg'] != '#000000' else '#000000')
        at.set_fontsize(9)
        at.set_fontweight('bold')

    ax.set_title('Revenue Share by Therapeutic Category', fontsize=13, fontweight='bold', pad=15, color=pal['text'])
    plt.tight_layout()

    out_file = os.path.join(BASE_DIR, "chart_category_revenue.png")
    plt.savefig(out_file, dpi=150, facecolor=fig.get_facecolor(), edgecolor='none')
    if HAS_RICH:
        console.print(f"[bold green]✔[/] Donut chart saved to [cyan]{out_file}[/]. Opening window...")
    else:
        print(f">> Chart saved to {out_file}")
    plt.show()

# ---------- Chart 3: Line Chart ----------
def chart_daily_trend():
    """Line chart showing chronological daily revenue trajectory with mean threshold."""
    sales_df = load_sales()
    pal = get_theme_palette()

    daily = sales_df.groupby(sales_df['Date'].dt.date)['TotalAmount'].sum()

    fig, ax = plt.subplots(figsize=(11, 5), dpi=120)
    fig.patch.set_facecolor(pal['fig_bg'])
    ax.set_facecolor(pal['ax_bg'])

    date_labels = [d.strftime('%d-%b') if hasattr(d, 'strftime') else str(d) for d in daily.index]

    ax.plot(date_labels, daily.values, marker='o', color=pal['line'], linewidth=2.5, markersize=6, markerfacecolor=pal['line_marker'], markeredgecolor=pal['text'])
    ax.fill_between(date_labels, daily.values, color=pal['line'], alpha=0.2)

    avg = daily.mean()
    ax.axhline(y=avg, color='#ff7675', linestyle='--', linewidth=1.5, label=f'Avg Daily: ₹{avg:,.0f}')

    ax.set_xlabel('Timeline', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_ylabel('Revenue (₹)', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_title('Daily Sales Revenue Trajectory', fontsize=13, fontweight='bold', pad=15, color=pal['text'])

    ax.tick_params(colors=pal['text'])
    plt.xticks(rotation=45, ha='right')
    ax.grid(True, linestyle=':', color=pal['grid'], alpha=0.6)
    for s in ax.spines.values():
        s.set_color(pal['border'])

    leg = ax.legend(frameon=True)
    leg.get_frame().set_facecolor(pal['ax_bg'])
    leg.get_frame().set_edgecolor(pal['border'])
    for text in leg.get_texts():
        text.set_color(pal['text'])

    plt.tight_layout()
    out_file = os.path.join(BASE_DIR, "chart_daily_trend.png")
    plt.savefig(out_file, dpi=150, facecolor=fig.get_facecolor(), edgecolor='none')
    if HAS_RICH:
        console.print(f"[bold green]✔[/] Trend chart saved to [cyan]{out_file}[/]. Opening window...")
    else:
        print(f">> Chart saved to {out_file}")
    plt.show()

# ---------- Chart 4: Histogram ----------
def chart_sale_histogram():
    """Histogram showing transaction value frequency distribution."""
    sales_df = load_sales()
    pal = get_theme_palette()

    fig, ax = plt.subplots(figsize=(10, 5), dpi=120)
    fig.patch.set_facecolor(pal['fig_bg'])
    ax.set_facecolor(pal['ax_bg'])

    amounts = sales_df['TotalAmount']
    n, bins, patches = ax.hist(amounts, bins=14, color=pal['hist'], edgecolor=pal['border'], alpha=0.85)

    mean_val = amounts.mean()
    median_val = amounts.median()

    ax.axvline(x=mean_val, color='#ff7675', linestyle='--', linewidth=1.8, label=f'Mean Ticket: ₹{mean_val:,.0f}')
    ax.axvline(x=median_val, color=pal['bar'], linestyle=':', linewidth=1.8, label=f'Median Ticket: ₹{median_val:,.0f}')

    ax.set_xlabel('Transaction Invoice Amount (₹)', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_ylabel('Number of Invoices', fontsize=11, fontweight='bold', color=pal['text'])
    ax.set_title('Distribution of Sale Transaction Values', fontsize=13, fontweight='bold', pad=15, color=pal['text'])

    ax.tick_params(colors=pal['text'])
    ax.grid(True, linestyle=':', color=pal['grid'], alpha=0.6)
    for s in ax.spines.values():
        s.set_color(pal['border'])

    leg = ax.legend(frameon=True)
    leg.get_frame().set_facecolor(pal['ax_bg'])
    leg.get_frame().set_edgecolor(pal['border'])
    for text in leg.get_texts():
        text.set_color(pal['text'])

    plt.tight_layout()
    out_file = os.path.join(BASE_DIR, "chart_sale_histogram.png")
    plt.savefig(out_file, dpi=150, facecolor=fig.get_facecolor(), edgecolor='none')
    if HAS_RICH:
        console.print(f"[bold green]✔[/] Histogram saved to [cyan]{out_file}[/]. Opening window...")
    else:
        print(f">> Chart saved to {out_file}")
    plt.show()

# ==================== 11. CHART THEME SETTINGS (NEW FEATURE) ====================

def manage_chart_settings():
    """Toggle chart appearance between Dark, Light, and Monochrome themes."""
    settings = load_chart_settings()
    current_theme = settings.get("theme", "dark")
    pal = get_theme_palette()

    if HAS_RICH:
        console.print(Panel(
            f"[bold cyan]🎨 MATPLOTLIB CHART APPEARANCE & THEME SETTINGS[/]\n"
            f"Currently Active: [bold bright_white]{pal['name']}[/]",
            box=box.ROUNDED,
            border_style="bright_cyan"
        ))

        t = Table(box=box.ROUNDED, show_header=False, padding=(0, 2), border_style="cyan")
        t.add_column("Key", style="bold cyan", width=6)
        t.add_column("Theme Mode", style="bold white")
        t.add_column("Palette Description", style="dim")

        t.add_row("[1]", "🌙 Dark Mode", "Deep slate background (#0f172a), neon mint & cyan accents (Default)")
        t.add_row("[2]", "☀️ Light Mode", "Clean publication white (#ffffff), emerald green & royal blue")
        t.add_row("[3]", "⚡ Monochrome", "Pure Swiss black & white (#000000), stark contrast")
        t.add_row("[0]", "🔙 Keep Current", "Return without making changes")

        console.print(t)
        choice = Prompt.ask("\n[bold cyan]Select theme mode[/] [dim](0-3)[/]").strip()
    else:
        print("\n" + "=" * 60)
        print(f"       CHART THEME SETTINGS (Current: {current_theme})")
        print("=" * 60)
        print("  1. Dark Mode (Slate & Neon)")
        print("  2. Light Mode (Publication White)")
        print("  3. Monochrome (High Contrast Black & White)")
        print("  0. Keep Current")
        choice = input("Select theme (0-3): ").strip()

    if choice == '1':
        settings['theme'] = 'dark'
        save_chart_settings(settings)
        msg = "✔ Chart theme updated to 🌙 Dark Mode (Cyber Slate)!"
    elif choice == '2':
        settings['theme'] = 'light'
        save_chart_settings(settings)
        msg = "✔ Chart theme updated to ☀️ Light Mode (Publication Clean)!"
    elif choice == '3':
        settings['theme'] = 'monochrome'
        save_chart_settings(settings)
        msg = "✔ Chart theme updated to ⚡ Monochrome Mode (Swiss Minimal)!"
    elif choice == '0':
        return
    else:
        print("Invalid choice!")
        return

    if HAS_RICH:
        console.print(f"\n[bold green]{msg}[/]\n")
    else:
        print(f"\n{msg}\n")

# ==================== MAIN CONTROLLER ====================

def main():
    """Main executive loop connecting operations, intelligence, and finance."""
    while True:
        render_banner()

        if HAS_RICH:
            menu_table = Table(
                box=box.ROUNDED,
                border_style="bright_cyan",
                show_header=False,
                pad_edge=True,
                padding=(0, 2)
            )
            menu_table.add_column("Store & Inventory Operations", style="bold white", width=38)
            menu_table.add_column("Intelligence, Finance & Analytics", style="bold white", width=38)

            menu_table.add_row(
                "[bold cyan][1][/]  📦 Display All Medicines",
                "[bold magenta][7][/]   📋 Sales Summary & KPIs"
            )
            menu_table.add_row(
                "[bold cyan][2][/]  🔍 Search Medicine by Name",
                "[bold magenta][8][/]   🏆 Top Sellers (Month/Qtr/Yr) 🆕"
            )
            menu_table.add_row(
                "[bold cyan][3][/]  ➕ Add New Medicine to Stock 🆕",
                "[bold magenta][9][/]   💳 Financing & Credit Ledger 🆕"
            )
            menu_table.add_row(
                "[bold cyan][4][/]  🚨 Expiry Surveillance (90d)",
                "[bold magenta][10][/]  📊 Business Analytics Charts"
            )
            menu_table.add_row(
                "[bold cyan][5][/]  ⚠️  Low Stock Watchlist",
                "[bold magenta][11][/]  🎨 Chart Theme & Appearance 🆕"
            )
            menu_table.add_row(
                "[bold cyan][6][/]  🧾 Record New Sale (POS)",
                "[bold red][0][/]   🚪 Exit PharmaTrack"
            )

            console.print(menu_table)
            choice = Prompt.ask("\n[bold cyan]Select an option[/] [dim](0-11)[/]").strip()
        else:
            print("  1. Display All Medicines          7. Sales Summary & KPIs")
            print("  2. Search Medicine by Name        8. Top Sellers (Month/Qtr/Yr) [NEW]")
            print("  3. Add New Medicine to Stock      9. Financing & Credit Ledger  [NEW]")
            print("  4. Expiry Surveillance (90d)     10. Business Analytics Charts")
            print("  5. Low Stock Watchlist           11. Chart Theme Settings       [NEW]")
            print("  6. Record New Sale (POS)          0. Exit PharmaTrack")
            print("-" * 72)
            choice = input("Enter choice (0-11): ").strip()

        if choice == '1':
            display_medicines()
        elif choice == '2':
            search_medicine()
        elif choice == '3':
            add_new_medicine()
        elif choice == '4':
            expiry_alert()
        elif choice == '5':
            low_stock_alert()
        elif choice == '6':
            record_sale()
        elif choice == '7':
            sales_summary()
        elif choice == '8':
            top_selling_analysis()
        elif choice == '9':
            credit_financing_menu()
        elif choice == '10':
            business_charts_menu()
        elif choice == '11':
            manage_chart_settings()
        elif choice == '0':
            if HAS_RICH:
                goodbye = Panel(
                    "[bold green]✔ Thank you for using PharmaTrack v3.0![/]\n"
                    "[dim]Inventory, sales, credit ledger, and analytics synchronized safely.[/]",
                    box=box.ROUNDED,
                    border_style="green"
                )
                console.print(goodbye)
            else:
                print("\n>> Thank you for using PharmaTrack! Database synchronized safely.\n")
            break
        else:
            if HAS_RICH:
                console.print("[bold red]✖ Invalid choice! Please select an option between 0 and 11.[/]\n")
            else:
                print(">> Invalid choice! Please enter 0-11.\n")

        # Pause prompt before re-rendering menu
        if HAS_RICH:
            Prompt.ask("[dim italic]Press Enter to return to main menu...[/]")
            console.print()
        else:
            input("Press Enter to return to main menu...")
            print()

# ==================== ENTRY POINT ====================
if __name__ == "__main__":
    main()
