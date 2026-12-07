"""
Generate a 20+ page Word report for PharmaTrack CBSE IP project.
Uses python-docx to create a properly formatted .docx file with
all personal details, flowcharts, terminal screenshots, and charts.
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, "PharmaTrack_Project_Report_Updated_v4.docx")

doc = Document()

# ============================================================
# GLOBAL STYLES
# ============================================================
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5

def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run_left = p.add_run("PharmaTrack — Class XII Informatics Practices (065)   |   Page ")
    run_left.font.name = 'Times New Roman'
    run_left.font.size = Pt(9.5)
    run_left.font.color.rgb = RGBColor(100, 100, 100)

    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')

    r_page = p.add_run()
    r_page.font.name = 'Times New Roman'
    r_page.font.size = Pt(9.5)
    r_page.font.color.rgb = RGBColor(100, 100, 100)
    r_page._r.append(fldChar1)
    r_page._r.append(instrText)
    r_page._r.append(fldChar2)
    r_page._r.append(fldChar3)

for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)
    add_page_number_footer(section)


def add_heading_styled(text, level=1):
    h = doc.add_heading(text, level=level)
    h.paragraph_format.keep_with_next = True
    for run in h.runs:
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(0, 0, 0)
    return h


def add_para(text, bold=False, italic=False, align=None, size=12, spacing_after=6):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if align == 'center':
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == 'right':
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == 'justify':
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(spacing_after)
    return p


def add_bullet(text, bold_prefix=""):
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        run_b = p.add_run(bold_prefix)
        run_b.bold = True
        run_b.font.name = 'Times New Roman'
        run_b.font.size = Pt(12)
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    return p


def add_code_block(code_text):
    p = doc.add_paragraph()
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(10)
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    return p


def add_table_simple(headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for para in cell.paragraphs:
            for run in para.runs:
                run.bold = True
                run.font.name = 'Times New Roman'
                run.font.size = Pt(11)
    for r_idx, row_data in enumerate(rows):
        for c_idx, val in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = str(val)
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = 'Times New Roman'
                    run.font.size = Pt(11)
    doc.add_paragraph()
    return table


def try_add_image(filename, width=Inches(5.5), caption=""):
    path = os.path.join(BASE_DIR, filename)
    if os.path.exists(path):
        doc.add_picture(path, width=width)
        last_para = doc.paragraphs[-1]
        last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if caption:
            add_para(caption, italic=True, align='center', size=10, spacing_after=10)
        else:
            doc.add_paragraph()
    else:
        add_para(f"[Image not found: {filename}]", italic=True, align='center')


# ============================================================
# PAGE 1: COVER PAGE
# ============================================================
for _ in range(3):
    doc.add_paragraph()

add_para("INFORMATICS PRACTICES (065)", bold=True, align='center', size=16)
add_para("PROJECT REPORT", bold=True, align='center', size=18, spacing_after=12)
doc.add_paragraph()
add_para("PharmaTrack", bold=True, align='center', size=26, spacing_after=4)
add_para("Chemist Inventory & Expiry Analytics System", bold=True, align='center', size=14, spacing_after=20)

doc.add_paragraph()
add_para("A menu-driven Python application to manage medicine inventory,", align='center', size=12)
add_para("record daily sales, generate alerts, and visualize data", align='center', size=12)
add_para("for a local chemist shop using CSV, Pandas, and Matplotlib.", align='center', size=12)

for _ in range(3):
    doc.add_paragraph()

add_para("Submitted By:", bold=True, align='center', size=13)
add_para("Arya Khanna (Roll No: 16)", align='center', size=13)
add_para("Abeer Verma (Roll No: 4)", align='center', size=13)
doc.add_paragraph()
add_para("Under the Guidance of:", bold=True, align='center', size=13)
add_para("Ms. Mahima Chopra (Subject Teacher)", align='center', size=13)
doc.add_paragraph()
add_para("The Khaitan School", bold=True, align='center', size=14)
add_para("Academic Year: 2026 – 2027", bold=True, align='center', size=13)

doc.add_page_break()


# ============================================================
# PAGE 2: CERTIFICATE
# ============================================================
for _ in range(2):
    doc.add_paragraph()
add_para("CERTIFICATE", bold=True, align='center', size=18, spacing_after=20)

doc.add_paragraph()
add_para(
    "This is to certify that the project entitled \"PharmaTrack — Chemist Inventory & Expiry "
    "Analytics System\" has been successfully completed by the following students of Class XII "
    "of The Khaitan School as a part of their Informatics Practices (Code 065) curriculum for "
    "the academic year 2026–2027.",
    align='justify', size=13, spacing_after=16
)
doc.add_paragraph()
add_para("Student 1: Arya Khanna              Roll No: 16", size=13)
add_para("Student 2: Abeer Verma              Roll No: 4", size=13)

doc.add_paragraph()
add_para(
    "The project was carried out under my supervision and guidance. The students have put in "
    "sincere effort and the work presented in this report is original and has not been submitted elsewhere.",
    align='justify', size=13, spacing_after=16
)

for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
run1 = p.add_run("Internal Examiner                                            External Examiner")
run1.font.name = 'Times New Roman'
run1.font.size = Pt(13)

doc.add_paragraph()
doc.add_paragraph()
add_para("Subject Teacher: Mahima Chopra", size=13)
add_para("Principal: Sajeev Philip", size=13)
add_para("School Name: The Khaitan School", size=13)
add_para("School Seal:", size=13)

doc.add_page_break()


# ============================================================
# PAGE 3: ACKNOWLEDGEMENT
# ============================================================
for _ in range(2):
    doc.add_paragraph()
add_para("ACKNOWLEDGEMENT", bold=True, align='center', size=18, spacing_after=20)

doc.add_paragraph()
add_para(
    "We would like to express our sincere gratitude to everyone who helped us complete this project.",
    align='justify', size=13, spacing_after=10
)
add_para(
    "First and foremost, we thank our Informatics Practices teacher, Mahima Chopra, "
    "for guiding us throughout this project. From helping us pick a practical topic to explaining "
    "how Pandas and Matplotlib work, her support made the entire process smooth and easy to follow.",
    align='justify', size=13, spacing_after=10
)
add_para(
    "We are also grateful to our school principal, Sajeev Philip, and The Khaitan School, for "
    "providing us with the computer lab facilities and the time needed to work on this project "
    "during school hours.",
    align='justify', size=13, spacing_after=10
)
add_para(
    "A special thanks to the local chemist shop owner in our neighbourhood who allowed us to observe "
    "how medicines are stored, sold, and tracked manually. Seeing the real problems they face — like "
    "expired medicines going unnoticed and running out of common drugs — gave us the idea and the "
    "motivation to build PharmaTrack.",
    align='justify', size=13, spacing_after=10
)
add_para(
    "We also thank our parents for their encouragement and support, and our classmates who gave us "
    "honest feedback while we were testing the program.",
    align='justify', size=13, spacing_after=10
)
add_para(
    "Finally, we thank the developers of Python, Pandas, and Matplotlib for creating such powerful "
    "and free tools that made this project possible.",
    align='justify', size=13, spacing_after=10
)

doc.add_paragraph()
add_para("Arya Khanna (Roll No: 16) & Abeer Verma", bold=True, align='right', size=12)

doc.add_page_break()


# ============================================================
# PAGE 4: TABLE OF CONTENTS
# ============================================================
add_para("TABLE OF CONTENTS", bold=True, align='center', size=18, spacing_after=16)

toc_items = [
    ("1.", "Introduction"),
    ("2.", "Real-World Problem We Are Solving"),
    ("3.", "Objectives of the Project"),
    ("4.", "Software and Hardware Requirements"),
    ("5.", "How to Install Python and the Required Libraries"),
    ("6.", "What is CSV and Why We Used It"),
    ("7.", "About the Tools and Libraries We Used"),
    ("8.", "Our Data — What the CSV Files Contain"),
    ("9.", "How Data Moves & System Flowcharts"),
    ("10.", "How the Program Works — Feature by Feature"),
    ("11.", "The Source Code (with Simple Explanations)"),
    ("12.", "Program Screenshots — What You See on Screen"),
    ("13.", "Charts and Graphs — Visual Analysis"),
    ("14.", "Important Pandas Commands We Used (Explained)"),
    ("15.", "Important Matplotlib Commands We Used (Explained)"),
    ("16.", "Limitations of Our Project"),
    ("17.", "PharmaTrack Software Demo and New Features"),
    ("18.", "Common Viva Questions & Answers"),
    ("19.", "Conclusion"),
    ("20.", "Bibliography"),
    ("21.", "Checkout Barcode Scanner"),
]

add_table_simple(["S.No.", "Topic"], toc_items)

doc.add_page_break()


# ============================================================
# CHAPTER 1: INTRODUCTION
# ============================================================
add_heading_styled("1. Introduction", level=1)

add_para(
    "PharmaTrack is a simple but useful computer program that we built using the Python "
    "programming language. It helps a local chemist or medical store owner manage their day-to-day "
    "work more easily. Instead of writing everything in a register by hand, the shopkeeper can use "
    "this program on their computer to keep track of all the medicines they have, record every sale "
    "they make, and get automatic warnings when medicines are about to expire or when stock is "
    "running low.",
    align='justify'
)
add_para(
    "The program stores all the data in CSV files. CSV stands for Comma Separated Values — it is a "
    "simple text file where each line is one record and the values are separated by commas. You can "
    "even open these files in Microsoft Excel or Google Sheets to see the data in a neat table format.",
    align='justify'
)
add_para(
    "For analysing the data, we used a Python library called Pandas. Think of Pandas as a super-powered "
    "version of an Excel spreadsheet that runs inside your Python program. It can sort data, filter it, "
    "group it, calculate totals and averages — all with just a few lines of code.",
    align='justify'
)
add_para(
    "For creating charts and graphs, we used another library called Matplotlib. It can draw bar charts, "
    "pie charts, line graphs, histograms, and many other types of visualisations. These charts make it "
    "very easy to understand patterns in the data at a single glance — something that rows of numbers "
    "alone cannot do.",
    align='justify'
)
add_para(
    "The whole program runs in the terminal (Command Prompt or PowerShell on Windows). There is no "
    "complicated installation or MySQL server needed. You just open Command Prompt, run the Python "
    "file, a menu appears with 10 options, and you type a number to pick what you want to do. It is "
    "designed to be simple, practical, and easy to demonstrate during the CBSE board viva. An "
    "accompanying website prototype presents the same project data in an interactive pharmacy workspace.",
    align='justify'
)


# ============================================================
# CHAPTER 2: REAL-WORLD PROBLEM
# ============================================================
add_heading_styled("2. Real-World Problem We Are Solving", level=1)

add_para(
    "India has lakhs of small neighbourhood medical stores. Most of them are run by one or two people "
    "who handle everything manually — writing sales in a notebook, checking expiry dates by looking at "
    "each medicine strip one by one, and guessing which medicines to reorder based on memory.",
    align='justify'
)
add_para("This manual approach creates three big problems:", align='justify')

add_bullet("Expired Medicines: ", "Problem 1 — ")
add_para(
    "When a chemist has hundreds of different medicines on the shelf, it is very hard to remember which "
    "batch is expiring soon. If expired medicines are not removed in time, they can harm patients. The "
    "chemist also loses money because expired stock has to be thrown away.",
    align='justify'
)
add_bullet("Running Out of Stock: ", "Problem 2 — ")
add_para(
    "Common medicines like Paracetamol, Dolo, and Cetirizine sell every day. If the shopkeeper does not "
    "notice that stock is running low, customers have to go somewhere else. This means lost sales and "
    "unhappy customers, especially if it is a life-saving drug like Insulin.",
    align='justify'
)
add_bullet("No Idea What is Selling Well: ", "Problem 3 — ")
add_para(
    "Without proper records, the chemist cannot tell which medicines sell the most, which category "
    "brings in the most revenue, or whether sales are going up or down over time. This makes it "
    "impossible to plan purchases smartly.",
    align='justify'
)
add_para(
    "PharmaTrack solves all three problems. It keeps a digital record of every medicine and every sale. "
    "It automatically checks expiry dates and stock levels and shows warnings. And it creates charts "
    "that show sales trends clearly, so the shopkeeper can make better business decisions.",
    align='justify'
)


# ============================================================
# CHAPTER 3: OBJECTIVES
# ============================================================
add_heading_styled("3. Objectives of the Project", level=1)

add_para("The main objectives of building PharmaTrack are:", align='justify')

objectives = [
    ("To replace manual register-keeping: ",
     "Instead of writing medicine names, quantities, and prices in a paper register, all data is "
     "stored in CSV files on the computer. This makes it easier to search, update, and maintain records."),
    ("To generate automatic expiry alerts: ",
     "The program checks today's date against the expiry date of every medicine and shows a warning "
     "for any medicine that is going to expire within the next 90 days. It also highlights medicines "
     "that have already expired so they can be removed immediately."),
    ("To show low stock warnings: ",
     "Any medicine with less than 50 units in stock is flagged as \"low stock\". This helps the chemist "
     "place reorders before the medicine runs out completely."),
    ("To calculate important business numbers: ",
     "Using Pandas, the program calculates total revenue, average sale value, the highest single sale, "
     "top-selling medicines, and revenue broken down by medicine category."),
    ("To visualise data with charts: ",
     "Using Matplotlib, the program creates four types of charts — a bar chart for top-selling medicines, "
     "a pie chart for category-wise revenue, a line chart for daily revenue trends, and a histogram "
     "showing how sale amounts are distributed."),
    ("To make everything menu-driven and easy to use: ",
     "The user does not need to know Python or programming to use PharmaTrack. They just run the program "
     "and pick an option from the menu by typing a number."),
]
for bold_part, rest in objectives:
    add_bullet(rest, bold_part)




# ============================================================
# CHAPTER 4: SYSTEM REQUIREMENTS
# ============================================================
add_heading_styled("4. Software and Hardware Requirements", level=1)

add_heading_styled("4.1 Software Required", level=2)
add_table_simple(
    ["Software", "Version", "What It Does"],
    [
        ["Python", "3.8 or above", "The programming language our project is written in"],
        ["Pandas library", "Latest", "Used for reading CSV files and analysing data"],
        ["Matplotlib library", "Latest", "Used for drawing charts and graphs"],
        ["Operating System", "Windows 10/11", "The OS where the program runs"],
        ["Text Editor / IDE", "IDLE, VS Code, or Thonny", "Where you write and edit the code"],
        ["Command Prompt / PowerShell", "Built into Windows", "Where you run the program"],
    ]
)

add_heading_styled("4.2 Hardware Required", level=2)
add_table_simple(
    ["Component", "Minimum Requirement"],
    [
        ["Processor", "Intel Core i3 or equivalent (any modern computer will work)"],
        ["RAM", "4 GB (even 2 GB is fine for this project)"],
        ["Hard Disk", "100 MB free space (Python + libraries)"],
        ["Monitor", "Any display that shows text clearly"],
        ["Keyboard", "Standard keyboard for typing commands"],
    ]
)
add_para(
    "In simple words, any computer or laptop that your school has in the computer lab is more than "
    "enough to run this project. It does not need any special hardware or internet connection once "
    "Python and the libraries are installed.",
    align='justify'
)


# ============================================================
# CHAPTER 5: INSTALLATION
# ============================================================
add_heading_styled("5. How to Install Python and the Required Libraries", level=1)

add_para(
    "Before you can run PharmaTrack, you need to have Python installed on your computer, along with "
    "two extra libraries — Pandas and Matplotlib. Here is a simple step-by-step guide:",
    align='justify'
)

add_heading_styled("Step 1: Download Python", level=2)
add_para("Go to the official Python website: https://www.python.org/downloads/", align='justify')
add_para(
    "Click on the big yellow button that says \"Download Python 3.x.x\" (the latest version). "
    "The file will start downloading. It is about 25-30 MB in size.",
    align='justify'
)

add_heading_styled("Step 2: Install Python", level=2)
add_para(
    "Open the downloaded file. On the very first screen, you will see a checkbox at the bottom "
    "that says \"Add Python to PATH\". This is very important — make sure you tick this checkbox. "
    "If you miss this, Python will not work from the Command Prompt.",
    align='justify'
)
add_para(
    "After ticking the checkbox, click \"Install Now\" and wait for it to finish. It usually takes "
    "1-2 minutes. Once done, click \"Close\".",
    align='justify'
)

add_heading_styled("Step 3: Check if Python is Installed", level=2)
add_para(
    "Open Command Prompt (press Windows key, type \"cmd\", and press Enter). Then type the following "
    "command and press Enter:",
    align='justify'
)
add_code_block("python --version")
add_para(
    "If Python is installed correctly, you will see something like \"Python 3.12.4\" (the version "
    "number may differ). If you get an error, it means the PATH was not set properly — try "
    "reinstalling Python and make sure to tick the \"Add to PATH\" box.",
    align='justify'
)

add_heading_styled("Step 4: Install Pandas", level=2)
add_para("In the same Command Prompt window, type:", align='justify')
add_code_block("pip install pandas")
add_para(
    "pip is Python's package installer. It automatically downloads and installs the Pandas library "
    "from the internet. Wait until it says \"Successfully installed pandas\".",
    align='justify'
)
add_para("What does each word in this command mean?", bold=True)
add_bullet("pip — Python's built-in tool for installing extra libraries (packages).")
add_bullet("install — tells pip to download and set up the library.")
add_bullet("pandas — the name of the library we want.")

add_heading_styled("Step 5: Install Matplotlib", level=2)
add_para("Similarly, type:", align='justify')
add_code_block("pip install matplotlib")
add_para(
    "This installs the Matplotlib library which we use for drawing charts. Again, wait until you "
    "see \"Successfully installed matplotlib\".",
    align='justify'
)

add_heading_styled("Step 6: Run PharmaTrack", level=2)
add_para(
    "Now move into the folder where the project files are saved. For example, if you saved the "
    "files in a folder called \"PharmaTrack\" on the Desktop, type:",
    align='justify'
)
add_code_block("cd Desktop\\PharmaTrack")
add_para("Then run the main program by typing:", align='justify')
add_code_block("python pharmatrack.py")

add_para("What does the cd command mean?", bold=True)
add_bullet("cd stands for \"change directory\". It tells Command Prompt to open a specific folder.")
add_bullet("After this command, you are \"inside\" the PharmaTrack folder, so Python can find your CSV files.")

add_para("Here is what the complete installation and startup process looks like in Command Prompt:", align='justify')
try_add_image(os.path.join("images", "ss_install.png"), Inches(5.8),
              "Figure 5.1: Checking Python, installing Pandas & Matplotlib, and launching PharmaTrack in CMD")




# ============================================================
# CHAPTER 6: WHAT IS CSV
# ============================================================
add_heading_styled("6. What is CSV and Why We Used It", level=1)

add_para(
    "CSV stands for Comma Separated Values. It is one of the simplest ways to store table data "
    "(data that fits in rows and columns, like a spreadsheet) in a plain text file.",
    align='justify'
)
add_para("Here is what a CSV file looks like inside:", align='justify')
add_code_block("MedicineID,Name,Category,SellingPrice,Stock\nM001,Paracetamol 500mg,Painkiller,25,350\nM002,Amoxicillin 250mg,Antibiotic,65,120")
add_para(
    "The first line contains the column names (headers), and each line after that is one row of data. "
    "The values are separated by commas — that is where the name \"Comma Separated Values\" comes from.",
    align='justify'
)

add_heading_styled("Why CSV instead of MySQL?", level=2)
add_para("We chose CSV for several practical reasons:", align='justify')
add_bullet("No extra software needed — you do not have to install MySQL Server, which can be tricky on school computers.")
add_bullet("Easy to open and check — you can open a CSV file in Notepad, Excel, or Google Sheets to see the data.")
add_bullet("Perfect for small datasets — our project has 30 medicines and 90 sales records. CSV handles this easily.")
add_bullet("Pandas reads CSV directly — the pd.read_csv() command loads a CSV file into a DataFrame in one line.")
add_bullet("Easy to share — you can copy the folder to a pen drive and run it on any computer with Python.")

add_para(
    "For a small pharmacy with a few hundred medicines, CSV is more than enough. For bigger pharmacy "
    "chains with thousands of daily bills across many counters, MySQL would be better — and that can "
    "easily be added in the future.",
    align='justify'
)


# ============================================================
# CHAPTER 7: ABOUT TOOLS
# ============================================================
add_heading_styled("7. About the Tools and Libraries We Used", level=1)

add_heading_styled("7.1 Python", level=2)
add_para(
    "Python is a popular programming language that is easy to learn and read. It was created by "
    "Guido van Rossum in 1991. Python code looks almost like plain English, which makes it great "
    "for students. For our project, we used Python to write the main logic — reading files, "
    "processing data, handling user input, and calling the chart-drawing functions.",
    align='justify'
)

add_heading_styled("7.2 Pandas", level=2)
add_para(
    "Pandas is a free Python library built specifically for working with tables of data. The name "
    "comes from \"Panel Data\". The main object in Pandas is a DataFrame — think of it as an Excel "
    "table inside Python. You can filter rows, sort columns, calculate totals and averages, and "
    "group data by categories using simple one-line commands.",
    align='justify'
)

add_heading_styled("7.3 Matplotlib", level=2)
add_para(
    "Matplotlib is a free Python library used for making graphs and charts. The part of Matplotlib "
    "we used is called pyplot (shortened to plt). It draws bar charts, pie charts, line graphs, "
    "and histograms, displays them on screen, and saves them as PNG images.",
    align='justify'
)

add_heading_styled("7.4 datetime and os (Built-in Modules)", level=2)
add_para(
    "Both datetime and os come built into Python — you do not need to install them with pip. "
    "datetime helps us get today's date and check how many days are left before a medicine expires. "
    "os helps Python find our CSV files safely no matter where the folder is saved.",
    align='justify'
)




# ============================================================
# CHAPTER 8: CSV DATA STRUCTURE
# ============================================================
add_heading_styled("8. Our Data — What the CSV Files Contain", level=1)

add_heading_styled("8.1 medicines.csv — The Medicine Inventory File", level=2)
add_para(
    "This file is like the master register of the chemist shop. It contains one row for every "
    "medicine the shop sells. We created 30 sample medicines covering 10 different categories.",
    align='justify'
)

med_cols = [
    ["MedicineID", "A unique code for each medicine (M001, M002, etc.)."],
    ["Name", "The name of the medicine along with its dosage (e.g. Paracetamol 500mg)."],
    ["Category", "Type of medicine — Painkiller, Antibiotic, Vitamin, Cardiac, Antidiabetic, etc."],
    ["Manufacturer", "Which company made the medicine — Cipla, Sun Pharma, Mankind, Abbott, etc."],
    ["BatchNo", "Batch number printed on the medicine strip for tracking."],
    ["MfgDate", "Manufacturing date (YYYY-MM-DD)."],
    ["ExpiryDate", "Expiry date — after this date, the medicine must not be sold."],
    ["CostPrice", "Purchase price paid to the wholesaler (in Rs. per unit)."],
    ["SellingPrice", "Price charged to the customer (in Rs. per unit)."],
    ["Stock", "How many units are currently available on the shelf."],
]
add_table_simple(["Column Name", "What It Stores"], med_cols)

add_heading_styled("8.2 sales.csv — The Daily Sales Record File", level=2)
add_para(
    "Every time a medicine is sold, a new row is added to this file. We created 90 sample sales "
    "records spread across November 2026 (about 3 sales per day).",
    align='justify'
)

sales_cols = [
    ["SaleID", "A unique number for each sale transaction (S001, S002, etc.)."],
    ["Date", "The date when the sale happened (YYYY-MM-DD)."],
    ["MedicineID", "Which medicine was sold — connects back to medicines.csv."],
    ["Name", "Name of the medicine sold."],
    ["Category", "Category of the medicine — used for category-wise grouping."],
    ["Quantity", "How many units the customer bought."],
    ["SellingPrice", "Price per unit at the time of sale."],
    ["TotalAmount", "Quantity multiplied by SellingPrice — the total bill for this item."],
]
add_table_simple(["Column Name", "What It Stores"], sales_cols)

add_para(
    "Below is a preview of what both CSV files actually look like inside when viewed as raw text "
    "using the Windows 'type' command:",
    align='justify'
)
try_add_image(os.path.join("images", "ss_csv_preview.png"), Inches(5.8),
              "Figure 8.1: Inside medicines.csv and sales.csv — MedicineID links both files")




# ============================================================
# CHAPTER 9: DATA FLOW & SYSTEM FLOWCHARTS
# ============================================================
add_heading_styled("9. How Data Moves & System Flowcharts", level=1)

add_para(
    "Before looking at the code, it helps to see a picture of how data travels inside PharmaTrack. "
    "Where does the data start? Where does it go when you run a report or record a sale? And how "
    "does it get saved back? The diagrams below show the complete working step by step.",
    align='justify'
)

add_heading_styled("9.1 Data Flow Diagram (CSV -> Pandas -> Outputs -> CSV)", level=2)
add_para(
    "Follow the arrows in the diagram below from left to right:",
    align='justify'
)
add_bullet("Step 1 (Left — Hard Disk): ", "All permanent data lives in two CSV files: medicines.csv and sales.csv.")
add_bullet("Step 2 (Middle — Memory): ", "When you choose any option, Pandas runs pd.read_csv() to load those CSV files into DataFrames (tables inside Python memory). Your menu choice and inputs guide what Pandas does — searching, filtering, grouping, or adding a row.")
add_bullet("Step 3 (Right — Outputs): ", "Depending on your choice, the program produces either Matplotlib charts (.png), terminal summary tables, safety alerts (expiry/low stock), or updated DataFrames.")
add_bullet("Step 4 (Bottom Dashed Arrow — Saving Back): ", "Whenever you record a new sale (Option 5), the program runs df.to_csv() to permanently write the new sale row back to sales.csv and the reduced stock count back to medicines.csv. Even if you close the computer, your changes stay saved!")

try_add_image(os.path.join("images", "flowchart_dataflow.png"), Inches(6.2),
              "Figure 9.1: Complete Data Flow — from CSV files to Pandas, to outputs, and saved back to CSV")

add_heading_styled("9.2 Main Program Flowchart (Menu Loop)", level=2)
add_para(
    "This flowchart shows how the whole program runs from start to finish. It loads the CSV files, "
    "displays the 10-option menu, asks the user for a number, runs the chosen function, shows the "
    "result, and loops right back to the menu until the user enters 0 to exit.",
    align='justify'
)
try_add_image(os.path.join("images", "flowchart_main.png"), Inches(3.8),
              "Figure 9.2: Main Program Flowchart showing the menu loop and all 10 options")



add_heading_styled("9.3 Flowchart: Expiry Alert System (Option 3)", level=2)
add_para(
    "This flowchart explains how Option 3 decides which medicines are expired, which ones are expiring "
    "within the next 90 days, and which ones are safe:",
    align='justify'
)
try_add_image(os.path.join("images", "flowchart_expiry.png"), Inches(4.4),
              "Figure 9.3: Decision flowchart for checking expired and soon-to-expire medicines")

add_heading_styled("9.4 Flowchart: Recording a New Sale (Option 5)", level=2)
add_para(
    "This flowchart shows every check the program makes when you sell a medicine — making sure the "
    "Medicine ID exists and there is enough stock before updating both CSV files:",
    align='justify'
)
try_add_image(os.path.join("images", "flowchart_sale.png"), Inches(4.0),
              "Figure 9.4: Step-by-step flowchart for recording a sale and updating stock")




# ============================================================
# CHAPTER 10: HOW THE PROGRAM WORKS (FEATURE BY FEATURE)
# ============================================================
add_heading_styled("10. How the Program Works — Feature by Feature", level=1)

add_para(
    "When you run the program, a menu appears with 10 options (plus Exit). Here is what each option "
    "does and how it helps the chemist:",
    align='justify'
)

features = [
    ("Option 1: Display All Medicines",
     "Shows the complete list of all 30 medicines in a neat table on the screen. The chemist can scan "
     "prices, stock levels, and expiry dates all at once. Internally, it reads medicines.csv using "
     "pd.read_csv(), picks the key columns, and prints them cleanly with to_string(index=False)."),

    ("Option 2: Search Medicine by Name",
     "Lets the chemist type any part of a medicine name (like 'para' or 'vitamin') and shows all "
     "matching rows. It is case-insensitive, so capitals or small letters both work. Internally, it "
     "uses df['Name'].str.contains(query, case=False)."),

    ("Option 3: Expiry Alert (Medicines Expiring in 90 Days)",
     "Checks every medicine's ExpiryDate against today's date. Already expired medicines are flagged "
     "with 'Remove from shelf!', while medicines expiring in the next 90 days are listed with the "
     "exact number of DaysLeft so the shopkeeper can sell or return them first."),

    ("Option 4: Low Stock Alert",
     "Lists every medicine with fewer than 50 units remaining in stock, sorted from lowest to highest. "
     "This tells the shopkeeper exactly what needs to be reordered immediately."),

    ("Option 5: Record a New Sale",
     "Takes a Medicine ID and quantity sold. It checks that the ID is valid and enough stock is "
     "available, calculates TotalAmount = Quantity x SellingPrice, adds a new row to sales.csv using "
     "pd.concat(), and subtracts the sold quantity from medicines.csv using .loc[]."),

    ("Option 6: Sales Summary Report",
     "Prints all key business numbers on one screen: Total Revenue, Total Transactions, Average Sale "
     "Value, Highest Single Sale, Top 5 Best-Selling Medicines, Revenue by Category, and Daily Revenue "
     "for the last 7 days."),

    ("Option 7: Bar Chart — Top 10 Selling Medicines",
     "Draws a horizontal bar chart showing the 10 medicines that sold the most units, with numbers "
     "printed beside each bar and saved as chart_top_medicines.png."),

    ("Option 8: Pie Chart — Revenue by Category",
     "Draws a pie chart showing what percentage of total revenue came from each category (Painkiller, "
     "Antidiabetic, Antibiotic, Vitamin, etc.) and saves it as chart_category_revenue.png."),

    ("Option 9: Line Chart — Daily Revenue Trend",
     "Plots daily sales across November 2026 as a connected line with a red dashed horizontal line "
     "marking the average daily revenue, saved as chart_daily_trend.png."),

    ("Option 10: Histogram — Sale Amount Distribution",
     "Groups all 90 transactions into price ranges (bins) to show whether most bills are small, "
     "medium, or large, with a dashed vertical line for the mean sale value."),
]

for title, desc in features:
    add_heading_styled(title, level=2)
    add_para(desc, align='justify')




# ============================================================
# CHAPTER 11: SOURCE CODE WALKTHROUGH
# ============================================================
add_heading_styled("11. The Source Code (with Simple Explanations)", level=1)

add_para(
    "The full program is saved in a single file called pharmatrack.py (around 280 lines). Below are "
    "all the key sections of the code explained in simple words so you can easily explain them in "
    "your CBSE viva.",
    align='justify'
)

add_heading_styled("11.1 Importing Libraries", level=2)
add_code_block("import pandas as pd\nimport matplotlib.pyplot as plt\nfrom datetime import datetime, timedelta\nimport os")
add_para(
    "These four lines load the tools we need. 'pd' is our short nickname for Pandas and 'plt' is our "
    "short nickname for matplotlib.pyplot. datetime lets us work with dates, and os helps build "
    "folder paths safely.",
    align='justify'
)

add_heading_styled("11.2 Setting Up File Paths", level=2)
add_code_block("BASE_DIR = os.path.dirname(os.path.abspath(__file__))\nMEDICINES_FILE = os.path.join(BASE_DIR, 'medicines.csv')\nSALES_FILE = os.path.join(BASE_DIR, 'sales.csv')")
add_para(
    "These lines find the exact folder where pharmatrack.py is stored and join the CSV filenames to "
    "it. That way, even if someone runs the script from another folder, Python still finds the CSV files.",
    align='justify'
)

add_heading_styled("11.3 Loading & Saving CSV Data", level=2)
add_code_block(
    "def load_medicines():\n"
    "    df = pd.read_csv(MEDICINES_FILE)\n"
    "    df['MfgDate'] = pd.to_datetime(df['MfgDate'])\n"
    "    df['ExpiryDate'] = pd.to_datetime(df['ExpiryDate'])\n"
    "    return df\n\n"
    "def save_medicines(df):\n"
    "    df.to_csv(MEDICINES_FILE, index=False)"
)
add_para(
    "pd.read_csv() loads the CSV into a DataFrame. pd.to_datetime() converts text dates like "
    "'2026-12-01' into real date values so Python can compare them. When saving back, index=False "
    "stops Pandas from adding an extra 0, 1, 2... column.",
    align='justify'
)

add_heading_styled("11.4 Searching Medicines", level=2)
add_code_block("result = df[df['Name'].str.contains(query, case=False, na=False)]")
add_para(
    "str.contains() checks every medicine name for the word the user typed. case=False ignores "
    "uppercase vs lowercase differences, and na=False prevents errors if any cell is empty.",
    align='justify'
)

add_heading_styled("11.5 Checking Expiry Dates", level=2)
add_code_block(
    "today = datetime.now()\n"
    "alert_date = today + timedelta(days=90)\n"
    "expiring = df[(df['ExpiryDate'] >= today) & (df['ExpiryDate'] <= alert_date)]\n"
    "expired = df[df['ExpiryDate'] < today]"
)
add_para(
    "datetime.now() gets today's date. timedelta(days=90) adds 90 days. Using & (AND), we filter "
    "medicines between today and 90 days ahead. Anything before today is already expired.",
    align='justify'
)

add_heading_styled("11.6 Recording a Sale & Updating Stock", level=2)
add_code_block(
    "sales_df = pd.concat([sales_df, new_sale], ignore_index=True)\n"
    "save_sales(sales_df)\n"
    "med_df.loc[med_df['MedicineID'] == med_id, 'Stock'] -= qty\n"
    "save_medicines(med_df)"
)
add_para(
    "pd.concat() attaches the new sale row to the bottom of sales_df. Then .loc[] locates the "
    "sold medicine by its ID and subtracts qty from its Stock column. Both files are saved right away.",
    align='justify'
)

add_heading_styled("11.7 Grouping & Summarising Sales", level=2)
add_code_block(
    "top5 = sales_df.groupby('Name')['Quantity'].sum().sort_values(ascending=False).head(5)\n"
    "cat_rev = sales_df.groupby('Category')['TotalAmount'].sum().sort_values(ascending=False)"
)
add_para(
    "groupby() puts all rows with the same medicine name (or category) into one group and .sum() "
    "adds up their quantities or amounts. sort_values(ascending=False) puts the biggest number at the top.",
    align='justify'
)

add_heading_styled("11.8 Drawing & Saving Charts", level=2)
add_code_block(
    "plt.figure(figsize=(10, 6))\n"
    "plt.barh(top.index, top.values, color='mediumseagreen', edgecolor='darkgreen')\n"
    "plt.xlabel('Total Quantity Sold')\n"
    "plt.title('Top 10 Best-Selling Medicines (Nov 2026)')\n"
    "plt.tight_layout()\n"
    "plt.savefig(os.path.join(BASE_DIR, 'chart_top_medicines.png'), dpi=150)\n"
    "plt.show()"
)
add_para(
    "plt.figure() opens a blank chart canvas. plt.barh() draws horizontal bars, plt.tight_layout() "
    "keeps labels from getting cut off, plt.savefig() saves the PNG file, and plt.show() displays it.",
    align='justify'
)

add_heading_styled("11.9 The Main Menu Loop", level=2)
add_code_block(
    "while True:\n"
    "    choice = input('Enter your choice (0-10): ').strip()\n"
    "    if choice == '1': display_medicines()\n"
    "    ...\n"
    "    elif choice == '0': break"
)
add_para(
    "while True: keeps showing the menu after every action until the user types '0', which triggers "
    "break to stop the loop and exit cleanly.",
    align='justify'
)




# ============================================================
# CHAPTER 12: PROGRAM SCREENSHOTS
# ============================================================
add_heading_styled("12. Program Screenshots — What You See on Screen", level=1)

add_para(
    "Below are screenshots of every screen you see when running PharmaTrack in Command Prompt:",
    align='justify'
)

add_heading_styled("12.1 Main Menu Screen", level=2)
add_para("This is the very first screen that appears when you run 'python pharmatrack.py'.", align='justify')
try_add_image(os.path.join("images", "ss_menu.png"), Inches(5.8),
              "Figure 12.1: PharmaTrack Main Menu in Command Prompt")

add_heading_styled("12.2 Option 1 — Display All Medicines", level=2)
add_para("Typing 1 prints the full inventory table with prices, stock counts, and expiry dates.", align='justify')
try_add_image(os.path.join("images", "ss_display.png"), Inches(5.8),
              "Figure 12.2: Output of Option 1 showing medicine inventory")

add_heading_styled("12.3 Option 2 — Search Medicine by Name", level=2)
add_para("Typing 2 and searching 'vitamin' instantly filters and displays matching medicines.", align='justify')
try_add_image(os.path.join("images", "ss_search.png"), Inches(5.8),
              "Figure 12.3: Searching for 'vitamin' using Option 2")

add_heading_styled("12.4 Option 3 — Expiry Alerts", level=2)
add_para("Typing 3 lists all already-expired medicines (to remove) and medicines expiring within 90 days.", align='justify')
try_add_image(os.path.join("images", "ss_expiry.png"), Inches(5.8),
              "Figure 12.4: Output of Option 3 showing expired and soon-to-expire medicines")



add_heading_styled("12.5 Option 4 — Low Stock Alert", level=2)
add_para("Typing 4 highlights medicines whose stock has fallen below 50 units, sorted lowest first.", align='justify')
try_add_image(os.path.join("images", "ss_lowstock.png"), Inches(5.8),
              "Figure 12.5: Output of Option 4 showing medicines needing reorder")

add_heading_styled("12.6 Option 5 — Record a New Sale", level=2)
add_para("Typing 5 lets the chemist enter a Medicine ID and quantity, calculates the bill, and saves both CSVs.", align='justify')
try_add_image(os.path.join("images", "ss_sale.png"), Inches(5.8),
              "Figure 12.6: Recording a new sale of 10 units of Dolo 650mg")

add_heading_styled("12.7 Option 6 — Sales Summary Report", level=2)
add_para("Typing 6 prints total revenue, transaction count, top 5 medicines, category totals, and daily revenue.", align='justify')
try_add_image(os.path.join("images", "ss_summary.png"), Inches(5.6),
              "Figure 12.7: Complete Sales Summary Report generated by Pandas")

add_heading_styled("12.8 Option 0 — Exit", level=2)
add_para("Typing 0 exits the program cleanly and returns you to the Command Prompt.", align='justify')
try_add_image(os.path.join("images", "ss_exit.png"), Inches(5.6),
              "Figure 12.8: Clean exit from PharmaTrack")




# ============================================================
# CHAPTER 13: CHARTS
# ============================================================
add_heading_styled("13. Charts and Graphs — Visual Analysis", level=1)

add_para(
    "Tables are useful for checking exact numbers, but charts make big patterns jump right off the "
    "screen. Here are all four charts that PharmaTrack generates using Matplotlib:",
    align='justify'
)

add_heading_styled("13.1 Bar Chart — Top 10 Best-Selling Medicines (Option 7)", level=2)
add_para(
    "Paracetamol 500mg (118 units), Dolo 650mg (114 units), and Metformin 500mg (105 units) are clearly "
    "the top three sellers. The chemist must never let these run out of stock.",
    align='justify'
)
try_add_image("chart_top_medicines.png", Inches(5.2),
              "Figure 13.1: Horizontal Bar Chart of Top 10 Selling Medicines")

add_heading_styled("13.2 Pie Chart — Revenue Distribution by Category (Option 8)", level=2)
add_para(
    "Painkillers (19.5%) and Antidiabetic medicines (18.9%) bring in the largest shares of monthly "
    "revenue, followed by Antibiotics (15.6%).",
    align='justify'
)
try_add_image("chart_category_revenue.png", Inches(4.5),
              "Figure 13.2: Pie Chart showing Revenue Share by Medicine Category")



add_heading_styled("13.3 Line Chart — Daily Revenue Trend (Option 9)", level=2)
add_para(
    "Each orange dot shows one day's total sales, and the red dashed line marks the daily average. "
    "Spikes like November 29 occur when high-value items such as Insulin Glargine are purchased.",
    align='justify'
)
try_add_image("chart_daily_trend.png", Inches(5.4),
              "Figure 13.3: Line Chart of Daily Revenue across November 2026")

add_heading_styled("13.4 Histogram — Sale Amount Distribution (Option 10)", level=2)
add_para(
    "Most customer bills fall between Rs. 200 and Rs. 600, while a few high-value bills (around Rs. 1300) "
    "appear on the right for specialty items like Insulin.",
    align='justify'
)
try_add_image("chart_sale_histogram.png", Inches(5.2),
              "Figure 13.4: Histogram of Sale Amounts across 90 transactions")




# ============================================================
# CHAPTER 14: PANDAS COMMANDS EXPLAINED
# ============================================================
add_heading_styled("14. Important Pandas Commands We Used (Explained)", level=1)

add_para(
    "Here is a simple reference table of every important Pandas command used in our project:",
    align='justify'
)

pandas_cmds = [
    ["pd.read_csv('file.csv')", "Reads a CSV file and loads all rows and columns into a DataFrame."],
    ["df.to_csv('file.csv', index=False)", "Saves the DataFrame back to a CSV file without adding row numbers."],
    ["pd.to_datetime(df['col'])", "Converts text dates like '2026-11-30' into proper date objects for comparison."],
    ["df['col'].sum()", "Adds up all numbers in a column (used for total revenue)."],
    ["df['col'].mean()", "Finds the average value in a column (used for average sale value)."],
    ["df['col'].idxmax()", "Finds the row index of the highest value (used for highest single sale)."],
    ["df.groupby('col')", "Splits rows into groups based on matching values in a column."],
    ["df.groupby('A')['B'].sum()", "Groups by column A and totals column B for each group."],
    ["df.sort_values('col')", "Sorts rows by a column. ascending=False puts highest values first."],
    ["df.head(n) / df.tail(n)", "Picks only the first n rows or the last n rows."],
    ["df[df['Stock'] < 50]", "Filters rows to keep only medicines with stock under 50."],
    ["df['Name'].str.contains()", "Searches text inside a column (used for Search Medicine)."],
    ["pd.concat([df1, df2])", "Joins two DataFrames vertically (used to append a new sale row)."],
    ["df.loc[condition, 'col']", "Finds matching rows and updates a specific column (used to reduce stock)."],
    ["df.to_string(index=False)", "Formats the DataFrame cleanly as text without row numbers."],
    ["(df['Date2'] - df['Date1']).dt.days", "Calculates the exact number of days between two dates."],
]
add_table_simple(["Command", "What It Does in Simple Words"], pandas_cmds)


# ============================================================
# CHAPTER 15: MATPLOTLIB COMMANDS EXPLAINED
# ============================================================
add_heading_styled("15. Important Matplotlib Commands We Used (Explained)", level=1)

add_para("Here is a simple reference table of every Matplotlib command used in our project:", align='justify')

mpl_cmds = [
    ["plt.figure(figsize=(w, h))", "Creates a blank chart canvas of width w and height h (in inches)."],
    ["plt.barh(labels, values)", "Draws a horizontal bar chart."],
    ["plt.pie(values, labels=...)", "Draws a pie chart with slices proportional to each value."],
    ["autopct='%1.1f%%'", "Prints the percentage (to 1 decimal place) inside each pie slice."],
    ["plt.plot(x, y, marker='o')", "Draws a line chart with dots at each data point."],
    ["plt.hist(data, bins=15)", "Draws a histogram dividing values into 15 equal ranges (bins)."],
    ["plt.xlabel() / plt.ylabel()", "Adds text labels to the horizontal and vertical axes."],
    ["plt.title('text')", "Adds the heading at the top of the chart."],
    ["plt.axhline() / plt.axvline()", "Draws a horizontal or vertical reference line (used for averages)."],
    ["plt.legend()", "Shows a small key box explaining lines on the chart."],
    ["plt.grid(axis='y')", "Adds faint horizontal guide lines for easier reading."],
    ["plt.xticks(rotation=45)", "Tilts x-axis labels by 45 degrees so dates do not overlap."],
    ["plt.tight_layout()", "Adjusts margins automatically so labels do not get cut off."],
    ["plt.savefig('name.png', dpi=150)", "Saves the chart as a crisp PNG image file."],
    ["plt.show()", "Opens the chart in a pop-up window on screen."],
]
add_table_simple(["Command", "What It Does in Simple Words"], mpl_cmds)




# ============================================================
# CHAPTER 16: LIMITATIONS
# ============================================================
add_heading_styled("16. Limitations of Our Project", level=1)

add_para("While PharmaTrack solves many everyday problems, it has a few honest limitations:", align='justify')

limitations = [
    ("The website is a demo: ",
     "Its sample records are saved in the current browser only. It is not yet a shared production database."),
    ("No login or password: ",
     "Anyone with access to the computer can open the program or edit the CSV files directly."),
    ("CSV files are not a shared database: ",
     "The current Python program uses CSV files. A deployed version needs a database with safe backups and "
     "transaction support for multiple counters."),
    ("Text-based interface: ",
     "The program runs in Command Prompt rather than having buttons and windows."),
    ("No real printer or payment connection: ",
     "The website demonstrates checkout and payment recording but does not connect to a printer, bank, "
     "tax system, or messaging service."),
]
for bold_part, rest in limitations:
    add_bullet(rest, bold_part)


# ============================================================
# CHAPTER 17: SOFTWARE DEMO AND NEW FEATURES
# ============================================================
add_heading_styled("17. PharmaTrack Software Demo and New Features", level=1)

add_para(
    "The PharmaTrack website demo gives the terminal project a visual workspace that can be explored "
    "in a browser. Its sample data comes from the project's medicine, sales, and credit CSV files. "
    "Changes made in the demo are saved in that browser and can be exported as CSV; they do not change "
    "the original project files.", align='justify'
)
add_para("The demo introduces practical features that connect the shop's daily tasks:", align='justify')

future = [
    ("Batch-level stock and expiry view: ",
     "Keep each batch number, quantity, and expiry date together. The demo offers earlier-expiring usable "
     "stock first and blocks batches that have expired."),
    ("Multi-item checkout: ",
     "Add several medicines to one basket and complete the sale together, reducing each batch's stock."),
    ("Editable project workbook: ",
     "Open a separate CSV Records area with spreadsheet row numbers, column letters, selectable cells, a formula bar, keyboard movement, sorting, new rows, search, and CSV import or export."),
    ("Interactive Visual Insights: ",
     "Switch between revenue, completed sale count, units by category, top medicines, and average sale charts. Hover over a bar to see its exact value, and apply the same time range to every chart."),
    ("Daily sales workspace: ",
     "Review completed receipts, item lines, daily revenue, units, and average sale with date-range filtering and CSV export."),
    ("Pharmacy calendar and reminders: ",
     "View daily completed sale counts on a month calendar, add red urgent, blue important, and yellow flexible tasks, and record planned bulk-order shipment dates with supplier details. Important reminders stay visible on Overview; flexible reminders can be dismissed."),
    ("Interactive dashboard chart: ",
     "Change the time window and switch the Overview graph between daily revenue, completed sales, and units sold. Hover for a precise date and value."),
    ("Recorded stock adjustments: ",
     "Log deliveries and corrections with a reason so a stock change has context."),
    ("Payment tracking: ",
     "Record a partial or full payment against a credit account and update its remaining balance."),
    ("Expiry review planner: ",
     "Show batches needing attention, units involved, and their cost value so the shop can decide whether "
     "to return, quarantine, or prioritize a batch."),
    ("Reliable production data: ",
     "Before real shops use the product, move records to a database such as SQLite for one computer. "
     "Save each sale and its stock changes as one transaction, keep a dated movement history, validate "
     "entries, and make regular backups. A hosted database can be added later for multiple counters."),
    ("Counter hardware and printed receipts: ",
     "Connect barcode scanners and receipt printers after the inventory and billing workflow is tested."),
]
for bold_part, rest in future:
    add_bullet(rest, bold_part)


# ============================================================
# CHAPTER 18: VIVA QUESTIONS & ANSWERS
# ============================================================
add_heading_styled("18. Common Viva Questions & Answers", level=1)

add_para(
    "During the CBSE practical exam, the external examiner asks questions about your project. "
    "Here are common questions and simple answers to help prepare:",
    align='justify'
)

viva_qa = [
    ("Q1. Why did you choose this project?",
     "We visited a local chemist in our neighbourhood and noticed they track medicine stock and "
     "expiry dates manually in registers, which leads to expired stock losses and stockouts. "
     "PharmaTrack automates that using Python, CSV, Pandas, and Matplotlib."),
    ("Q2. What is the difference between a Series and a DataFrame in Pandas?",
     "A Series is a single column (1-dimensional), whereas a DataFrame is a complete table with "
     "rows and columns (2-dimensional), like an Excel sheet."),
    ("Q3. Why did you write index=False in to_csv()?",
     "By default, Pandas saves its automatic row numbers (0, 1, 2...) as an extra column in the CSV. "
     "Setting index=False stops that extra column from being written."),
    ("Q4. What does groupby() do in your Sales Summary?",
     "groupby('Category')['TotalAmount'].sum() groups all sales rows that share the same category "
     "together and adds up their TotalAmount so we get revenue per category."),
    ("Q5. Why did you use pd.to_datetime() on ExpiryDate?",
     "In a CSV file, dates are just plain text strings. Converting them with pd.to_datetime() lets "
     "us compare dates using < and >= and subtract dates to calculate DaysLeft."),
    ("Q6. What is the difference between a Bar Chart and a Histogram?",
     "A Bar Chart compares separate categories (like different medicines), so there are gaps between "
     "bars. A Histogram shows how continuous numbers (like sale amounts) fall into ranges (bins), "
     "so the bars touch each other."),
]
for q, a in viva_qa:
    add_para(q, bold=True, spacing_after=2)
    add_para(a, align='justify', spacing_after=8)




# ============================================================
# CHAPTER 19: CONCLUSION
# ============================================================
add_heading_styled("19. Conclusion", level=1)

add_para(
    "PharmaTrack shows how Python, Pandas, and Matplotlib can be combined to solve a genuine "
    "day-to-day problem faced by local chemist shops. The project covers all the key topics of "
    "the Class XII Informatics Practices syllabus — reading and writing CSV files, manipulating "
    "DataFrames, filtering data, grouping and summarising, and plotting four different chart types.",
    align='justify'
)
add_para(
    "The original Command Prompt program provides practical value by flagging expired medicines, "
    "warning when stock is low, updating inventory after a sale, and turning records into charts. "
    "The website prototype demonstrates a more visual workflow with batch-aware checkout, an editable "
    "data workbook, stock adjustments, and credit payment recording.",
    align='justify'
)
add_para(
    "The website is a demonstration, not a shared production system: its edits stay in the browser. "
    "A real deployment should move records into a database, save sales and stock changes together, "
    "keep a dated history, validate entries, and create backups. Building this project also taught us practical skills outside the textbook — installing "
    "packages with pip, handling dates and file paths, checking user input for mistakes (like "
    "selling more units than are in stock), and organising a larger program cleanly into functions.",
    align='justify'
)


# ============================================================
# CHAPTER 20: BIBLIOGRAPHY
# ============================================================
add_heading_styled("20. Bibliography", level=1)

bib_items = [
    "Sumita Arora, \"Informatics Practices with Python\", Class XII, Dhanpat Rai & Co., 2026–27 Edition.",
    "NCERT Textbook — Informatics Practices, Class XII.",
    "Python Official Documentation — https://docs.python.org/3/",
    "Pandas Official Documentation — https://pandas.pydata.org/docs/",
    "Matplotlib Official Documentation — https://matplotlib.org/stable/",
    "CBSE Curriculum 2026–27 Guidelines for Informatics Practices (Code 065).",
    "Field visit and observation at a local neighbourhood medical store.",
]
for i, item in enumerate(bib_items, 1):
    add_para(f"{i}. {item}", align='justify')


# ============================================================
# CHAPTER 21: CHECKOUT BARCODE SCANNER
# ============================================================
add_heading_styled("21. Checkout Barcode Scanner", level=1)
add_para(
    "The PharmaTrack demo includes a barcode scanner in Checkout for finding a medicine quickly. "
    "A phone or computer camera can read supported product barcodes in a secure browser. A handheld "
    "scanner that types its result like a keyboard, or manual code entry, remains available as a fallback.",
    align='justify'
)
add_heading_styled("How the scanner works", level=2)
add_bullet("Open Checkout and choose Scan barcode. The browser asks for camera access only after this action.")
add_bullet("Center the barcode in the camera frame, or type or scan a code into the entry field.")
add_bullet("PharmaTrack looks for an exact match in the medicine Barcode, SKU, Medicine ID, or batch number fields.")
add_bullet("A matching in-date medicine is added to the current basket. The operator still reviews the basket and completes the sale separately.")
add_bullet("Closing the scanner stops the camera. The demo does not save or upload camera frames.")
add_heading_styled("Setting up medicine codes", level=2)
add_para(
    "The original sample CSV records do not include real retail barcodes. To try a packaged medicine, "
    "open CSV Records, enter its actual barcode in the medicine's Barcode column, and save the demo. "
    "The code is stored with that browser's demo record and can be exported with the medicines CSV. "
    "A scanner can decode a barcode, but it cannot identify a product until that code is linked to a medicine record.",
    align='justify'
)
add_heading_styled("Availability and limits", level=2)
add_para(
    "Camera reading depends on browser support for barcode detection and camera permission. Hosted use "
    "requires HTTPS. If camera scanning is unavailable or permission is declined, use a keyboard-wedge "
    "scanner or enter a code manually. The demo matches product records; it does not verify prescriptions, "
    "recommend doses, or replace the operator's checks. A production system should validate codes against "
    "a trusted product catalogue and record scan and sale events in its database.",
    align='justify'
)


# ============================================================
# SAVE THE DOCUMENT
# ============================================================
doc.save(OUTPUT_FILE)
print(f"\nReport saved to: {OUTPUT_FILE}")
print("Done!")
