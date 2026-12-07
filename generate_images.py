"""
Generate all flowcharts, data flow diagrams, and terminal screenshots
for the PharmaTrack project report.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)


# ============================================================
# HELPER: Draw a box with text
# ============================================================
def draw_box(ax, x, y, w, h, text, color='#E3F2FD', edge='#1565C0',
             fontsize=10, shape='rect', bold=False):
    if shape == 'diamond':
        diamond = plt.Polygon(
            [(x, y + h/2), (x + w/2, y + h), (x + w, y + h/2), (x + w/2, y)],
            facecolor='#FFF9C4', edgecolor='#F57F17', linewidth=2
        )
        ax.add_patch(diamond)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fontsize - 1, fontweight='bold' if bold else 'normal')
    elif shape == 'rounded':
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.12",
                             facecolor=color, edgecolor=edge, linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fontsize, fontweight='bold' if bold else 'normal')
    elif shape == 'oval':
        ellipse = mpatches.Ellipse((x + w/2, y + h/2), w, h,
                                    facecolor=color, edgecolor=edge, linewidth=2.5)
        ax.add_patch(ellipse)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fontsize, fontweight='bold' if bold else 'normal')
    elif shape == 'parallelogram':
        skew = 0.3
        para = plt.Polygon(
            [(x + skew, y), (x + w, y), (x + w - skew, y + h), (x, y + h)],
            facecolor=color, edgecolor=edge, linewidth=2
        )
        ax.add_patch(para)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fontsize, fontweight='bold' if bold else 'normal')
    else:
        box = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0.1",
                             facecolor=color, edgecolor=edge, linewidth=2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center',
                fontsize=fontsize, fontweight='bold' if bold else 'normal')


def draw_arrow(ax, x1, y1, x2, y2, label=''):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color='#333333',
                                lw=2, connectionstyle='arc3,rad=0'))
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx + 0.15, my, label, fontsize=8, color='#333', fontstyle='italic')


# ============================================================
# FLOWCHART 1: MAIN PROGRAM FLOW
# ============================================================
def create_main_flowchart():
    fig, ax = plt.subplots(1, 1, figsize=(10, 16))
    ax.set_xlim(-1, 11.2)
    ax.set_ylim(-0.5, 22)
    ax.axis('off')
    ax.set_aspect('equal')

    cx = 3.5
    w, h = 4, 1.0
    ow, oh = 4.2, 1.1

    ax.text(5.1, 21.4, 'PHARMATRACK — Main Program Flowchart',
            fontsize=14, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#263238', edgecolor='none'),
            color='white')

    # START
    draw_box(ax, cx - 0.1, 19.9, ow, oh, 'START', '#C8E6C9', '#2E7D32',
             fontsize=12, shape='oval', bold=True)
    draw_arrow(ax, cx + w/2, 19.9, cx + w/2, 19.4)

    # Load CSV
    draw_box(ax, cx, 18.3, w, h, 'Load medicines.csv\n& sales.csv',
             '#E3F2FD', '#1565C0', shape='rounded')
    draw_arrow(ax, cx + w/2, 18.2, cx + w/2, 17.7)

    # Display Menu
    draw_box(ax, cx, 16.6, w, h, 'Display Main Menu\n(10 Options + Exit)',
             '#E8F5E9', '#388E3C', shape='rounded')
    draw_arrow(ax, cx + w/2, 16.5, cx + w/2, 16.0)

    # User Input
    draw_box(ax, cx + 0.3, 14.9, w - 0.6, h, 'User enters\nchoice (0-10)',
             '#FFF9C4', '#F57F17', shape='parallelogram')
    draw_arrow(ax, cx + w/2, 14.9, cx + w/2, 14.25)

    # Decision
    draw_box(ax, cx + 0.5, 13.0, w - 1, 1.2, 'Choice\n= 0 ?', shape='diamond')

    # YES -> EXIT
    ax.annotate('', xy=(8.45, 13.6), xytext=(cx + w - 0.5, 13.6),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.text(7.7, 13.85, 'Yes', fontsize=9, color='red', fontweight='bold')
    draw_box(ax, 8.5, 13.05, 2.1, oh, 'EXIT', '#FFCDD2', '#C62828',
             fontsize=12, shape='oval', bold=True)

    # NO -> down
    draw_arrow(ax, cx + w/2, 13.0, cx + w/2, 12.35)
    ax.text(cx + w/2 + 0.2, 12.55, 'No', fontsize=9, color='green', fontweight='bold')

    # Execute function
    draw_box(ax, cx - 0.4, 11.0, w + 0.8, 1.2, 'Execute chosen function\n(see options below)',
             '#E1BEE7', '#6A1B9A', shape='rounded', bold=True)
    draw_arrow(ax, cx + w/2, 10.9, cx + w/2, 10.4)

    # Show results
    draw_box(ax, cx, 9.3, w, h, 'Display results\non screen',
             '#B2EBF2', '#00838F', shape='rounded')

    # Loop back arrow
    ax.annotate('', xy=(cx - 0.15, 17.1), xytext=(cx - 0.15, 9.8),
                arrowprops=dict(arrowstyle='->', color='#1565C0', lw=2.5,
                                connectionstyle='arc3,rad=-0.55',
                                linestyle='dashed'))
    ax.text(0.4, 13.8, 'Loop\nback to\nmenu', fontsize=9, color='#1565C0',
            fontweight='bold', ha='center')

    # Options breakdown
    ax.text(5.1, 8.2, 'Function Details by Choice Number',
            fontsize=12, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#FFF3E0', edgecolor='#E65100'))

    options_left = [
        (0.3, 6.5, '1. Display\nAll Medicines', '#E3F2FD'),
        (0.3, 5.0, '2. Search\nMedicine', '#E8EAF6'),
        (0.3, 3.5, '3. Expiry\nAlert', '#FCE4EC'),
        (0.3, 2.0, '4. Low Stock\nAlert', '#FFF3E0'),
        (0.3, 0.5, '5. Record\nNew Sale', '#E8F5E9'),
    ]
    options_right = [
        (5.7, 6.5, '6. Sales\nSummary', '#F3E5F5'),
        (5.7, 5.0, '7. Bar Chart\n(Top 10)', '#E0F7FA'),
        (5.7, 3.5, '8. Pie Chart\n(Category)', '#FFF9C4'),
        (5.7, 2.0, '9. Line Chart\n(Daily Trend)', '#E0F2F1'),
        (5.7, 0.5, '10. Histogram\n(Distribution)', '#FFEBEE'),
    ]

    for x, y, text, color in options_left + options_right:
        draw_box(ax, x, y, 4.0, 1.1, text, color, '#555', fontsize=9.5, shape='rounded')

    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, 'flowchart_main.png'), dpi=150,
                bbox_inches='tight', facecolor='white')
    plt.close()
    print("  Created: flowchart_main.png")


# ============================================================
# FLOWCHART 2: DATA FLOW DIAGRAM (CSV -> Pandas -> Output -> CSV)
# ============================================================
def create_data_flow():
    fig, ax = plt.subplots(1, 1, figsize=(14, 9))
    ax.set_xlim(-0.5, 14.5)
    ax.set_ylim(-0.8, 9.0)
    ax.axis('off')

    ax.text(7.0, 8.5, 'PharmaTrack — How Data Moves (CSV -> Python/Pandas -> Outputs -> CSV)',
            fontsize=13, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#263238', edgecolor='none'),
            color='white')

    # Column headers
    ax.text(1.5, 7.6, 'STEP 1: Stored Data\n(Hard Disk)', fontsize=10,
            fontweight='bold', ha='center', color='#1565C0')
    ax.text(6.0, 7.6, 'STEP 2: Processing\n(Python Memory)', fontsize=10,
            fontweight='bold', ha='center', color='#6A1B9A')
    ax.text(11.3, 7.6, 'STEP 3: Output & Saving\n(Screen & Disk)', fontsize=10,
            fontweight='bold', ha='center', color='#2E7D32')

    # Layer 1: CSV Files
    draw_box(ax, 0.0, 5.6, 3.0, 1.3, '[CSV FILE]\nmedicines.csv\n(30 medicines)',
             '#BBDEFB', '#1565C0', fontsize=10, shape='rounded', bold=True)
    draw_box(ax, 0.0, 3.6, 3.0, 1.3, '[CSV FILE]\nsales.csv\n(90 transactions)',
             '#C8E6C9', '#2E7D32', fontsize=10, shape='rounded', bold=True)

    # Arrows CSV -> Pandas
    ax.annotate('', xy=(4.35, 5.75), xytext=(3.12, 6.25),
                arrowprops=dict(arrowstyle='->', color='#1565C0', lw=2.2))
    ax.text(3.75, 6.3, 'pd.read_csv()', fontsize=8.5, color='#1565C0',
            fontweight='bold', ha='center')

    ax.annotate('', xy=(4.35, 4.75), xytext=(3.12, 4.25),
                arrowprops=dict(arrowstyle='->', color='#2E7D32', lw=2.2))
    ax.text(3.75, 4.05, 'pd.read_csv()', fontsize=8.5, color='#2E7D32',
            fontweight='bold', ha='center')

    # Layer 2: Pandas DataFrame
    draw_box(ax, 4.45, 3.9, 3.2, 2.5,
             'PANDAS DataFrames\n(med_df & sales_df)\n\n• Filter & Search\n• groupby() & sum()\n• sort_values()\n• concat() & loc[]',
             '#E1BEE7', '#6A1B9A', fontsize=9.5, shape='rounded')

    # User Input Box below Pandas
    draw_box(ax, 4.75, 1.4, 2.6, 1.2,
             'USER INPUT\nMenu choice (0-10)\nMedicine ID & Qty',
             '#FFE0B2', '#E65100', fontsize=9.5, shape='rounded', bold=True)
    ax.annotate('', xy=(6.05, 3.78), xytext=(6.05, 2.72),
                arrowprops=dict(arrowstyle='->', color='#E65100', lw=2.2))
    ax.text(6.9, 3.25, 'guides action', fontsize=8.5, color='#E65100', fontstyle='italic')

    # Arrows Pandas -> Outputs
    ax.annotate('', xy=(9.0, 6.65), xytext=(7.77, 5.85),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.annotate('', xy=(9.0, 5.25), xytext=(7.77, 5.25),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.annotate('', xy=(9.0, 3.85), xytext=(7.77, 4.65),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.annotate('', xy=(9.0, 2.45), xytext=(7.77, 4.15),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))

    # Layer 3: Outputs
    draw_box(ax, 9.1, 6.1, 4.6, 1.05, '[CHARTS] Matplotlib Graphs\nBar | Pie | Line | Histogram (.png)',
             '#FFF9C4', '#F57F17', fontsize=9.5, shape='rounded')
    draw_box(ax, 9.1, 4.7, 4.6, 1.05, '[REPORTS] Terminal Tables\nInventory | Search | Sales Summary',
             '#B2EBF2', '#00838F', fontsize=9.5, shape='rounded')
    draw_box(ax, 9.1, 3.3, 4.6, 1.05, '[ALERTS] Safety Warnings\nExpired | Expiring Soon | Low Stock',
             '#FFCDD2', '#C62828', fontsize=9.5, shape='rounded')
    draw_box(ax, 9.1, 1.9, 4.6, 1.05, '[SAVE] Updated Data\nNew Sale Row | Reduced Stock Count',
             '#DCEDC8', '#33691E', fontsize=9.5, shape='rounded')

    # Clean route for to_csv() along the bottom (no overlap!)
    ax.plot([11.4, 11.4, 1.5, 1.5], [1.78, 0.35, 0.35, 3.45],
            color='#33691E', lw=2.2, linestyle='dashed')
    ax.annotate('', xy=(1.5, 3.48), xytext=(1.5, 3.1),
                arrowprops=dict(arrowstyle='->', color='#33691E', lw=2.2))
    ax.text(6.3, 0.55, 'df.to_csv()  —  Saves updated stock & new sales permanently back to CSV files',
            fontsize=9.5, color='#33691E', fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#F1F8E9', edgecolor='#33691E'))

    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, 'flowchart_dataflow.png'), dpi=150,
                bbox_inches='tight', facecolor='white')
    plt.close()
    print("  Created: flowchart_dataflow.png")


# ============================================================
# FLOWCHART 3: SALE RECORDING PROCESS
# ============================================================
def create_sale_flowchart():
    fig, ax = plt.subplots(1, 1, figsize=(10.5, 14.5))
    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.6, 18.2)
    ax.axis('off')

    cx = 3.2
    w, h = 4.0, 0.9

    ax.text(5.5, 17.6, 'Flowchart: Recording a New Sale (Option 5)',
            fontsize=13, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#263238', edgecolor='none'),
            color='white')

    draw_box(ax, cx + 0.25, 16.3, 3.5, 0.9, 'START', '#C8E6C9', '#2E7D32',
             fontsize=11, shape='oval', bold=True)
    draw_arrow(ax, cx + w/2, 16.3, cx + w/2, 15.65)

    draw_box(ax, cx + 0.5, 14.7, w - 1, h, 'User enters\nMedicine ID',
             '#FFF9C4', '#F57F17', shape='parallelogram')
    draw_arrow(ax, cx + w/2, 14.7, cx + w/2, 14.0)

    draw_box(ax, cx + 0.5, 12.8, w - 1, 1.15, 'Medicine\nfound?', shape='diamond')

    # NO -> right (stops cleanly at box edge)
    ax.annotate('', xy=(8.38, 13.38), xytext=(cx + w - 0.5, 13.38),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.text(7.55, 13.62, 'No', fontsize=9.5, color='red', fontweight='bold')
    draw_box(ax, 8.5, 12.93, 2.4, 0.9, 'Show "Not\nFound" error', '#FFCDD2', '#C62828',
             fontsize=9.5, shape='rounded')

    # YES -> down
    draw_arrow(ax, cx + w/2, 12.8, cx + w/2, 12.25)
    ax.text(cx + w/2 + 0.2, 12.42, 'Yes', fontsize=9.5, color='green', fontweight='bold')

    draw_box(ax, cx, 11.2, w, h, 'Show medicine details\n(Name, Price, Stock)',
             '#E3F2FD', '#1565C0', shape='rounded')
    draw_arrow(ax, cx + w/2, 11.08, cx + w/2, 10.55)

    draw_box(ax, cx + 0.5, 9.6, w - 1, h, 'User enters\nquantity',
             '#FFF9C4', '#F57F17', shape='parallelogram')
    draw_arrow(ax, cx + w/2, 9.6, cx + w/2, 8.9)

    draw_box(ax, cx + 0.5, 7.7, w - 1, 1.15, 'Qty <=\nStock?', shape='diamond')

    # NO -> right
    ax.annotate('', xy=(8.38, 8.28), xytext=(cx + w - 0.5, 8.28),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.text(7.55, 8.52, 'No', fontsize=9.5, color='red', fontweight='bold')
    draw_box(ax, 8.5, 7.83, 2.4, 0.9, 'Insufficient\nstock error', '#FFCDD2', '#C62828',
             fontsize=9.5, shape='rounded')

    # YES -> down
    draw_arrow(ax, cx + w/2, 7.7, cx + w/2, 7.15)
    ax.text(cx + w/2 + 0.2, 7.32, 'Yes', fontsize=9.5, color='green', fontweight='bold')

    draw_box(ax, cx, 6.1, w, h, 'Calculate total\n= Qty x Price',
             '#E8F5E9', '#388E3C', shape='rounded')
    draw_arrow(ax, cx + w/2, 5.98, cx + w/2, 5.52)

    draw_box(ax, cx, 4.5, w, h, 'Add new row to\nsales.csv (pd.concat)',
             '#E1BEE7', '#6A1B9A', shape='rounded')
    draw_arrow(ax, cx + w/2, 4.38, cx + w/2, 3.92)

    draw_box(ax, cx, 2.9, w, h, 'Reduce Stock in\nmedicines.csv (loc[])',
             '#B2EBF2', '#00838F', shape='rounded')
    draw_arrow(ax, cx + w/2, 2.78, cx + w/2, 2.32)

    draw_box(ax, cx, 1.3, w, h, 'Show confirmation\n& bill summary',
             '#DCEDC8', '#33691E', shape='rounded')
    draw_arrow(ax, cx + w/2, 1.18, cx + w/2, 0.65)

    draw_box(ax, cx + 0.25, -0.3, 3.5, 0.9, 'END', '#FFCDD2', '#C62828',
             fontsize=11, shape='oval', bold=True)

    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, 'flowchart_sale.png'), dpi=150,
                bbox_inches='tight', facecolor='white')
    plt.close()
    print("  Created: flowchart_sale.png")


# ============================================================
# FLOWCHART 4: EXPIRY CHECK PROCESS
# ============================================================
def create_expiry_flowchart():
    fig, ax = plt.subplots(1, 1, figsize=(10.5, 12.5))
    ax.set_xlim(-0.5, 11.5)
    ax.set_ylim(-0.6, 15.2)
    ax.axis('off')

    cx = 3.0
    w, h = 4.0, 0.9

    ax.text(5.5, 14.6, 'Flowchart: Expiry Alert System (Option 3)',
            fontsize=13, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.35', facecolor='#263238', edgecolor='none'),
            color='white')

    draw_box(ax, cx + 0.25, 13.3, 3.5, 0.9, 'START', '#C8E6C9', '#2E7D32',
             fontsize=11, shape='oval', bold=True)
    draw_arrow(ax, cx + w/2, 13.3, cx + w/2, 12.72)

    draw_box(ax, cx, 11.7, w, h, 'Load medicines.csv\ninto DataFrame',
             '#E3F2FD', '#1565C0', shape='rounded')
    draw_arrow(ax, cx + w/2, 11.58, cx + w/2, 11.12)

    draw_box(ax, cx, 10.1, w, h, "Get today's date\nusing datetime.now()",
             '#E8F5E9', '#388E3C', shape='rounded')
    draw_arrow(ax, cx + w/2, 9.98, cx + w/2, 9.55)

    draw_box(ax, cx, 8.5, w, h + 0.05, 'Calculate alert date\n= today + 90 days',
             '#FFF3E0', '#E65100', shape='rounded')
    draw_arrow(ax, cx + w/2, 8.38, cx + w/2, 7.8)

    # Decision 1
    draw_box(ax, cx + 0.3, 6.6, w - 0.6, 1.15, 'ExpiryDate\n< today?', shape='diamond')

    # YES -> right (expired)
    ax.annotate('', xy=(8.18, 7.18), xytext=(cx + w - 0.3, 7.18),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.text(7.35, 7.42, 'Yes', fontsize=9.5, color='red', fontweight='bold')
    draw_box(ax, 8.3, 6.68, 2.7, 1.0, 'EXPIRED!\nRemove from\nshelf now!',
             '#FFCDD2', '#C62828', fontsize=9.5, shape='rounded', bold=True)

    # NO -> down
    draw_arrow(ax, cx + w/2, 6.6, cx + w/2, 5.9)
    ax.text(cx + w/2 + 0.2, 6.12, 'No', fontsize=9.5, color='green', fontweight='bold')

    # Decision 2
    draw_box(ax, cx + 0.3, 4.7, w - 0.6, 1.15, 'ExpiryDate\n<= 90 days?', shape='diamond')

    # YES -> right (expiring soon)
    ax.annotate('', xy=(8.18, 5.28), xytext=(cx + w - 0.3, 5.28),
                arrowprops=dict(arrowstyle='->', color='#333', lw=2))
    ax.text(7.35, 5.52, 'Yes', fontsize=9.5, color='#E65100', fontweight='bold')
    draw_box(ax, 8.3, 4.78, 2.7, 1.0, 'EXPIRING SOON!\nSell soon &\nshow DaysLeft',
             '#FFF9C4', '#F57F17', fontsize=9.5, shape='rounded', bold=True)

    # NO -> down
    draw_arrow(ax, cx + w/2, 4.7, cx + w/2, 4.12)
    ax.text(cx + w/2 + 0.2, 4.28, 'No', fontsize=9.5, color='green', fontweight='bold')

    draw_box(ax, cx, 3.1, w, h, 'SAFE: Medicine OK\n(no alert needed)',
             '#C8E6C9', '#2E7D32', fontsize=10, shape='rounded')
    draw_arrow(ax, cx + w/2, 2.98, cx + w/2, 2.52)

    draw_box(ax, cx, 1.5, w, h, 'Print all alert tables\non screen',
             '#E1BEE7', '#6A1B9A', shape='rounded')
    draw_arrow(ax, cx + w/2, 1.38, cx + w/2, 0.85)

    draw_box(ax, cx + 0.25, -0.1, 3.5, 0.9, 'END', '#FFCDD2', '#C62828',
             fontsize=11, shape='oval', bold=True)

    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, 'flowchart_expiry.png'), dpi=150,
                bbox_inches='tight', facecolor='white')
    plt.close()
    print("  Created: flowchart_expiry.png")


# ============================================================
# TERMINAL SCREENSHOT HELPER
# ============================================================
def create_terminal_screenshot(title, text_lines, filename, figheight=None):
    """Create a clean CMD/PowerShell-style terminal screenshot."""
    n_lines = len(text_lines)
    if figheight is None:
        figheight = max(3.2, 0.30 * n_lines + 1.6)

    fig, ax = plt.subplots(1, 1, figsize=(11.5, figheight))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#f0f0f0')

    terminal_bg = FancyBboxPatch((1, 2), 98, 93, boxstyle="round,pad=0.5",
                                  facecolor='#1e1e1e', edgecolor='#555555', linewidth=2)
    ax.add_patch(terminal_bg)

    title_bar = FancyBboxPatch((1, 89), 98, 7, boxstyle="round,pad=0.3",
                                facecolor='#333333', edgecolor='#555555', linewidth=1.5)
    ax.add_patch(title_bar)

    for i, color in enumerate(['#ff5f57', '#febc2e', '#28c840']):
        circle = plt.Circle((4 + i * 2.5, 92.5), 0.8, color=color)
        ax.add_patch(circle)

    ax.text(50, 92.5, title, ha='center', va='center',
            fontsize=10, color='white', fontweight='bold', fontfamily='Consolas')

    line_height = 82 / max(n_lines, 1)
    line_height = min(line_height, 3.6)
    start_y = 86

    for i, line in enumerate(text_lines):
        y = start_y - i * line_height
        if y < 4:
            break
        color = '#d4d4d4'
        fw = 'normal'
        if line.startswith('>>>') or line.startswith('C:\\') or line.startswith('PS '):
            color = '#4fc3f7'
        elif line.startswith('='):
            color = '#81c784'
        elif '***' in line or 'ALERT' in line.upper() or 'EXPIRED' in line.upper():
            color = '#ef5350'
            fw = 'bold'
        elif line.startswith('>>') or 'Successfully' in line:
            color = '#ffd54f'
        elif line.startswith('  ') and '.' in line[:6]:
            color = '#ce93d8'
        elif 'Rs.' in line or 'Total' in line or 'Revenue' in line:
            color = '#80cbc4'

        ax.text(3, y, line, fontsize=8.5, color=color, fontfamily='Consolas',
                fontweight=fw, va='top')

    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, filename), dpi=150,
                bbox_inches='tight', facecolor='#f0f0f0')
    plt.close()
    print(f"  Created: {filename}")


# ============================================================
# GENERATE ALL TERMINAL SCREENSHOTS
# ============================================================
def create_all_screenshots():
    # SS0: Installation & Running in CMD
    create_terminal_screenshot(
        "Command Prompt — Installing Libraries & Starting PharmaTrack",
        [
            "Microsoft Windows [Version 10.0.22631]",
            "(c) Microsoft Corporation. All rights reserved.",
            "",
            "C:\\Users\\Arya> python --version",
            "Python 3.12.4",
            "",
            "C:\\Users\\Arya> pip install pandas",
            "Collecting pandas ...",
            "Successfully installed pandas-2.2.3 numpy-2.1.3",
            "",
            "C:\\Users\\Arya> pip install matplotlib",
            "Collecting matplotlib ...",
            "Successfully installed matplotlib-3.9.2",
            "",
            "C:\\Users\\Arya> cd Desktop\\PharmaTrack",
            "",
            "C:\\Users\\Arya\\Desktop\\PharmaTrack> python pharmatrack.py",
            ">> Starting PharmaTrack...",
        ],
        "ss_install.png",
        figheight=6.2
    )

    # SS_CSV: What CSV Files Look Like Inside
    create_terminal_screenshot(
        "Inside CSV Files — medicines.csv & sales.csv (Raw Text View)",
        [
            "C:\\Users\\Arya\\Desktop\\PharmaTrack> type medicines.csv",
            "MedicineID,Name,Category,Manufacturer,BatchNo,MfgDate,ExpiryDate,CostPrice,SellingPrice,Stock",
            "M001,Paracetamol 500mg,Painkiller,Cipla,B1001,2025-06-15,2027-06-15,18,25,350",
            "M002,Amoxicillin 250mg,Antibiotic,Sun Pharma,B1002,2025-03-10,2026-09-10,45,65,120",
            "M003,Cetirizine 10mg,Antiallergy,Dr Reddy,B1003,2025-07-20,2027-07-20,12,20,500",
            "...",
            "",
            "C:\\Users\\Arya\\Desktop\\PharmaTrack> type sales.csv",
            "SaleID,Date,MedicineID,Name,Category,Quantity,SellingPrice,TotalAmount",
            "S001,2026-11-01,M001,Paracetamol 500mg,Painkiller,10,25,250",
            "S002,2026-11-01,M003,Cetirizine 10mg,Antiallergy,5,20,100",
            "S003,2026-11-01,M008,Vitamin D3 60K,Vitamin,3,90,270",
            "...",
            "",
            ">> Notice how 'MedicineID' (M001, M003) connects both files together!",
        ],
        "ss_csv_preview.png",
        figheight=5.5
    )

    # SS1: Main Menu
    create_terminal_screenshot(
        "Command Prompt — PharmaTrack Main Menu",
        [
            "C:\\Users\\Arya\\Desktop\\PharmaTrack> python pharmatrack.py",
            "",
            "=================================================================",
            "     PHARMATRACK - Chemist Inventory & Analytics",
            "          Local Medical Store Management",
            "=================================================================",
            "  1. Display All Medicines",
            "  2. Search Medicine by Name",
            "  3. Expiry Alert (Expiring in 90 days)",
            "  4. Low Stock Alert",
            "  5. Record a New Sale",
            "  6. Sales Summary Report",
            "  ------- Charts & Visualization -------",
            "  7. Bar Chart  - Top 10 Selling Medicines",
            "  8. Pie Chart  - Revenue by Category",
            "  9. Line Chart - Daily Revenue Trend",
            " 10. Histogram  - Sale Amount Distribution",
            "  0. Exit",
            "=================================================================",
            "Enter your choice (0-10): _",
        ],
        "ss_menu.png"
    )

    # SS2: Display All Medicines
    create_terminal_screenshot(
        "PharmaTrack — Option 1: Display All Medicines",
        [
            "Enter your choice (0-10): 1",
            "",
            "=================================================================",
            "           COMPLETE MEDICINE INVENTORY",
            "=================================================================",
            " MedicineID  Name                 Category      SellingPrice  Stock  ExpiryDate",
            " M001        Paracetamol 500mg    Painkiller              25    350  2027-06-15",
            " M002        Amoxicillin 250mg    Antibiotic              65    120  2026-09-10",
            " M003        Cetirizine 10mg      Antiallergy             20    500  2027-07-20",
            " M004        Azithromycin 500mg   Antibiotic             130     80  2026-07-05",
            " M005        Pantoprazole 40mg    Antacid                 55    200  2027-08-12",
            " M006        Metformin 500mg      Antidiabetic            38    450  2027-04-18",
            " M007        Amlodipine 5mg       Cardiac                 45    300  2027-05-25",
            " M008        Vitamin D3 60K       Vitamin                 90    180  2027-09-01",
            " M009        Cough Syrup 100ml    Cough-Cold              95    150  2026-10-10",
            " M010        ORS Sachets          Rehydration             15    600  2027-11-05",
            " ...         (showing first 10 of 30 medicines)",
            "=================================================================",
            "Total unique medicines in stock: 30",
        ],
        "ss_display.png"
    )

    # SS3: Search
    create_terminal_screenshot(
        "PharmaTrack — Option 2: Search Medicine by Name",
        [
            "Enter your choice (0-10): 2",
            "",
            "Enter medicine name to search: vitamin",
            "",
            "=================================================================",
            "  Search Results for 'vitamin'",
            "=================================================================",
            " MedicineID  Name               Category  Manufacturer  SellingPrice  Stock",
            " M008        Vitamin D3 60K     Vitamin   Mankind                 90    180",
            " M017        Multivitamin Tabs  Vitamin   Abbott                 120    160",
            "",
            ">> Case-insensitive search: typing 'vitamin' or 'VITAMIN' both work!",
        ],
        "ss_search.png",
        figheight=4.8
    )

    # SS4: Expiry Alert (matches actual pharmatrack.py output on 2026-11-30)
    create_terminal_screenshot(
        "PharmaTrack — Option 3: Expiry Alerts",
        [
            "Enter your choice (0-10): 3",
            "",
            "=================================================================",
            "        MEDICINE EXPIRY ALERTS",
            "=================================================================",
            "",
            "*** EXPIRED MEDICINES (Remove from shelf!) ***",
            " MedicineID  Name                 ExpiryDate   Stock",
            " M002        Amoxicillin 250mg    2026-09-10     120",
            " M004        Azithromycin 500mg   2026-07-05      80",
            " M009        Cough Syrup 100ml    2026-10-10     150",
            " M011        Ibuprofen 400mg      2026-08-14      90",
            " M013        Augmentin 625mg      2026-04-20      45",
            " M020        Insulin Glargine     2026-10-20      25",
            " M022        Aspirin 75mg         2026-05-20     380",
            " M026        Ciprofloxacin 500mg  2026-08-28      70",
            " M027        Salbutamol Inhaler   2026-04-10      35",
            "",
            "*** EXPIRING WITHIN 90 DAYS (Sell soon!) ***",
            " MedicineID  Name                 ExpiryDate   DaysLeft  Stock",
            " M019        Ranitidine 150mg     2026-12-01          0    320",
        ],
        "ss_expiry.png",
        figheight=7.2
    )

    # SS5: Low Stock Alert
    create_terminal_screenshot(
        "PharmaTrack — Option 4: Low Stock Alert",
        [
            "Enter your choice (0-10): 4",
            "",
            "=================================================================",
            "    LOW STOCK ALERT (Below 50 units)",
            "=================================================================",
            " MedicineID  Name                 Category      Stock  Manufacturer",
            " M020        Insulin Glargine     Antidiabetic     25  Sanofi",
            " M027        Salbutamol Inhaler   Respiratory      35  Cipla",
            " M013        Augmentin 625mg      Antibiotic       45  GSK",
            "",
            "Total medicines with low stock: 3",
            "",
            ">> These medicines need to be reordered from the wholesaler!",
        ],
        "ss_lowstock.png",
        figheight=4.8
    )

    # SS6: Record Sale
    create_terminal_screenshot(
        "PharmaTrack — Option 5: Record a New Sale",
        [
            "Enter your choice (0-10): 5",
            "",
            "=================================================================",
            "           RECORD NEW SALE",
            "=================================================================",
            "Enter Medicine ID (e.g., M001): M012",
            "Medicine : Dolo 650mg",
            "Category : Painkiller",
            "Price    : Rs. 28 per unit",
            "In Stock : 420 units",
            "Enter quantity sold: 10",
            ">> Sales data saved successfully.",
            ">> Medicines data saved successfully.",
            "",
            ">> Sale recorded! S091: 10 x Dolo 650mg = Rs. 280",
        ],
        "ss_sale.png",
        figheight=5.2
    )

    # SS7: Sales Summary
    create_terminal_screenshot(
        "PharmaTrack — Option 6: Sales Summary Report",
        [
            "Enter your choice (0-10): 6",
            "",
            "=================================================================",
            "          SALES SUMMARY REPORT",
            "=================================================================",
            "Total Revenue (Nov 2026)     : Rs. 38,360.00",
            "Total Transactions           : 90",
            "Average Sale Value           : Rs. 426.22",
            "Highest Single Sale          : Rs. 1300 (Insulin Glargine)",
            "",
            "--- Top 5 Best-Selling Medicines (by Quantity) ---",
            "  1. Paracetamol 500mg              - 118 units",
            "  2. Dolo 650mg                     - 114 units",
            "  3. Metformin 500mg                - 105 units",
            "  4. ORS Sachets                    -  63 units",
            "  5. Cetirizine 10mg                -  34 units",
            "",
            "--- Revenue by Category ---",
            "  Painkiller           : Rs. 7,490.00",
            "  Antidiabetic         : Rs. 7,240.00",
            "  Antibiotic           : Rs. 5,995.00",
            "  Vitamin              : Rs. 4,670.00",
            "  Cardiac              : Rs. 4,017.00",
            "  Antacid              : Rs. 3,333.00",
            "  Cough-Cold           : Rs. 2,090.00",
            "  Antiallergy          : Rs. 1,700.00",
            "  Rehydration          : Rs.   945.00",
            "  Thyroid              : Rs.   880.00",
            "",
            "--- Daily Revenue (Last 7 days) ---",
            "  24-Nov-2026   : Rs. 1,050.00",
            "  25-Nov-2026   : Rs. 1,050.00",
            "  26-Nov-2026   : Rs. 1,417.00",
            "  27-Nov-2026   : Rs.   900.00",
            "  28-Nov-2026   : Rs. 1,230.00",
            "  29-Nov-2026   : Rs. 2,832.00",
            "  30-Nov-2026   : Rs. 1,000.00",
        ],
        "ss_summary.png",
        figheight=10.2
    )

    # SS8: Exit
    create_terminal_screenshot(
        "PharmaTrack — Option 0: Exit",
        [
            "Enter your choice (0-10): 0",
            "",
            "=================================================================",
            "  Thank you for using PharmaTrack!",
            "  Stay Healthy, Stay Stocked!",
            "=================================================================",
            "",
            "C:\\Users\\Arya\\Desktop\\PharmaTrack> _",
        ],
        "ss_exit.png",
        figheight=3.2
    )


# ============================================================
# RUN ALL
# ============================================================
print("Generating flowcharts...")
create_main_flowchart()
create_data_flow()
create_sale_flowchart()
create_expiry_flowchart()

print("\nGenerating terminal screenshots...")
create_all_screenshots()

print(f"\nAll images saved to: {IMG_DIR}")
print("Done!")
