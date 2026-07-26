import pygame
import sys
import math
import json
import time # Used for transaction date/sorting

# --- File Configuration ---
USERS_FILE = 'users.json'
OTP_CODE = "2526" # Hardcoded OTP for payments

# --- Data Structure and State Management ---
# Global data storage for registered users. Format:
# { "UserID": { "pin": "...", "name": "...", "accounts": [ { ... } ] } }
user_data = {}

# Current session data
current_user_id = None # Stores the current logged-in user ID
current_account = {}   # Stores the currently loaded account object

# State Definitions
STATE_SPLASH = 0
STATE_LOGIN = 1
STATE_APP = 2
STATE_REGISTER = 3

app_state = STATE_SPLASH  # Start at the splash screen
current_screen = "Home" 
footer_rects = {} 

# Screen state (for Quick Actions/More)
SCREEN_HOME = "Home"
SCREEN_TRANSFERS = "Transfers"
SCREEN_PAYMENTS = "Payments"
SCREEN_MORE = "More"
SCREEN_ACCOUNT_INFO = "Account Info" # New screen for Open Account

# Splash timer
SPLASH_DURATION = 1500 # milliseconds
splash_start_time = pygame.time.get_ticks() 

# Input Variables (Login/Register)
username_input = ""
password_input = "" # Stores PIN digits
name_input = ""     # For registration screen
active_input = "username" 
login_message = ""

# Input Variables (Payment Form)
payment_account_no = ""
payment_recipient_name = ""
payment_amount = ""
payment_otp = ""
active_payment_input = "payment_account_no"
payment_message = ""
payment_button_rect = None

# UI/Input Constants
cursor_visible = True
cursor_timer = 0
CURSOR_BLINK_RATE = 500 # milliseconds
PIN_LENGTH = 4
USER_ID_MAX_LEN = 15
NAME_MAX_LEN = 20
ACCOUNT_NO_MAX_LEN = 16
AMOUNT_MAX_LEN = 10
OTP_MAX_LEN = 4

# --- Global Rect Containers ---
login_register_links = {} 
pin_boxes_rects = []      
delete_account_rect = None # New global rect for the delete button

# --- Pygame Initialization ---
pygame.init()
WIDTH, HEIGHT = 400, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Star Bank")

# --- Colors (HBL/Star Bank Style) ---
WHITE = (255, 255, 255)
STAR_BLUE = (10, 61, 98)       
STAR_BLUE_LIGHT = (40, 91, 134) 
LIGHT_GREY = (240, 240, 240)
DARK_GREY = (50, 50, 50)
ACCENT_GREEN = (29, 209, 161) 
RED = (200, 50, 50)          
BLACK = (0, 0, 0)
YELLOW = (255, 200, 0)

# --- Fonts ---
font_large = pygame.font.SysFont(None, 30)
font_medium = pygame.font.SysFont(None, 20)
font_small = pygame.font.SysFont(None, 16)
font_mono = pygame.font.SysFont('monospace', 18, bold=True)

# --- File Persistence Functions ---

def create_default_account(user_name):
    """Creates a standardized, zero-balance account structure."""
    return {
        "accountNumber": str(int(time.time() * 100))[2:18], # Generate a unique-looking account number
        "accountName": "Primary Savings",
        "balance": 0.00, 
        "transactions": [
            # Initial transaction to mark account opening, but 0.00 amount
            {"desc": f"{user_name}'s Account Opened", "amount": 0.00, "date": time.time(), "type": "info", "recipient": ""} 
        ]
    }

def load_user_data():
    """Loads user data from the JSON file or initializes defaults."""
    global user_data
    try:
        with open(USERS_FILE, 'r') as f:
            data = json.load(f)
            # Migration/Fallback logic to ensure accounts list exists and is properly structured
            for uid, user in list(data.items()): 
                if "accounts" not in user or not user["accounts"]:
                    data[uid]['accounts'] = [create_default_account(user.get("name", uid))]
                else:
                    # Ensure existing accounts also have required fields for display
                    for account in data[uid]['accounts']:
                        # --- Safely filter out the neutral 'Account Opened' transaction ---
                        account['transactions'] = [
                            tx for tx in account.get('transactions', []) 
                            if not (tx.get('desc', '').endswith('Account Opened') and tx.get('amount') == 0.00)
                        ]
                        for tx in account.get('transactions', []):
                            # Ensure all required transaction fields are present
                            if 'type' not in tx: tx['type'] = "deposit" if tx['amount'] >= 0 else "withdrawal"
                            if 'recipient' not in tx: tx['recipient'] = "" 
                            if 'desc' not in tx: tx['desc'] = "Misc Transaction" 
            user_data = data
        print(f"Loaded {len(user_data)} users from {USERS_FILE}.")
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error loading or decoding JSON in {USERS_FILE}: {e}. Initializing with defaults.")
        
        # --- Default User Setup (Clean Dummy Data) ---
        default_user_name = "M. Ahmed Khan"
        default_account = create_default_account(default_user_name)
        default_account['balance'] = 452800.50 # Give a starting balance
        
        # Add sample transactions (no dummy data, just realistic ones)
        default_account['transactions'].append({"desc": "Sample Deposit", "amount": 15000.00, "date": time.time() - 86400 * 5, "type": "deposit", "recipient": "Self"})
        default_account['transactions'].append({"desc": "Cafe Coffee Day", "amount": -750.00, "date": time.time() - 86400 * 2, "type": "payment", "recipient": "Cafe CD"})
        default_account['transactions'].append({"desc": "Monthly Salary", "amount": 250000.00, "date": time.time() - 86400 * 30, "type": "deposit", "recipient": "Employer"})
        default_account['transactions'].append({"desc": "Online Shopping", "amount": -5500.00, "date": time.time() - 86400 * 1, "type": "withdrawal", "recipient": "Daraz PK"})

        # Sort all transactions by date after adding samples
        default_account['transactions'].sort(key=lambda x: x.get('date', 0), reverse=True)

        user_data = {
            "star": {
                "pin": "1234", "name": default_user_name,
                "accounts": [default_account]
            }
        }
        save_user_data()

def save_user_data():
    """Saves the current user_data dictionary to the JSON file."""
    global user_data
    try:
        with open(USERS_FILE, 'w') as f:
            json.dump(user_data, f, indent=4)
        # print(f"User data saved successfully to {USERS_FILE}.")
    except IOError as e:
        print(f"Error saving data to {USERS_FILE}: {e}")

# --- Core Logic Functions ---

def update_mock_data_for_user(user_id):
    """Loads the actual user data into the session state."""
    global current_account, current_user_id
    current_user_id = user_id
    
    user_info = user_data.get(user_id)
    if user_info and user_info.get('accounts', []):
        # Load the first account (the 'current' account)
        current_account = user_info['accounts'][0]
    else:
        current_account = {}

def update_user_balance(amount, description, recipient=None, tx_type="withdrawal"):
    """Updates the current account balance and adds a transaction entry."""
    global current_account
    
    # 1. Update balance
    current_account['balance'] = round(current_account.get('balance', 0.0) + amount, 2)
    
    # 2. Create transaction record
    new_tx = {
        "desc": description, 
        "amount": amount, 
        "date": time.time(),
        "recipient": recipient if recipient else "N/A", # Ensure recipient is recorded
        "type": tx_type 
    }
    
    # 3. Add to transaction list
    current_account['transactions'].insert(0, new_tx) # Add to the beginning (latest)

    # 4. Persist change to global data and file
    if current_user_id and user_data[current_user_id].get('accounts'):
        user_data[current_user_id]['accounts'][0] = current_account
    save_user_data()

def handle_logout():
    """Resets session and returns to login screen."""
    global app_state, current_screen, current_user_id, current_account, login_message
    
    app_state = STATE_LOGIN
    current_screen = SCREEN_HOME
    current_user_id = None
    current_account = {}
    reset_all_inputs(clear_message=False)
    login_message = "You have been logged out."

def handle_delete_account():
    """Deletes the current user's profile and logs out."""
    global user_data, current_user_id
    
    if current_user_id in user_data:
        del user_data[current_user_id]
        save_user_data()
        print(f"User {current_user_id} deleted.")
        
    handle_logout() # Resets state and sends to login

# --- Helper Functions for Drawing UI Components ---

def draw_text(surface, text, font, color, x, y, align="left"):
    """Renders and blits text to the surface."""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    
    if align == "center":
        text_rect.center = (x, y)
    elif align == "right":
        text_rect.right = x
    else: # left
        text_rect.topleft = (x, y)
        
    surface.blit(text_surface, text_rect)

def draw_star_logo(surface, center_x, center_y, size, color):
    """Draws a stylized Star Bank logo (a star inside a ring)."""
    # This function is unchanged
    pygame.draw.circle(surface, color, (center_x, center_y), size, int(size * 0.15))
    
    points = []
    outer_radius = size * 0.7
    inner_radius = size * 0.3
    angle_offset = -90 
    
    for i in range(10):
        radius = outer_radius if i % 2 == 0 else inner_radius
        angle = (i * 36) + angle_offset
        rad = angle * (math.pi / 180)
        
        x = center_x + radius * math.cos(rad)
        y = center_y + radius * math.sin(rad)
        points.append((x, y))

    if points:
        pygame.draw.polygon(surface, color, points)

def draw_header(surface):
    """Draws the top header bar."""
    header_rect = pygame.Rect(0, 0, WIDTH, 50)
    pygame.draw.rect(surface, STAR_BLUE, header_rect)
    
    # Title and Logo (Top Left)
    draw_star_logo(surface, 20, 25, 12, WHITE)
    draw_text(surface, "Star Bank", font_large, WHITE, 40, 15)
    
    # User Icon (Top Right)
    user_icon_x = WIDTH - 30
    user_icon_y = 25
    pygame.draw.circle(surface, WHITE, (user_icon_x, user_icon_y), 12, 2)
    
    name = user_data.get(current_user_id, {}).get("name", "G")
    initial = name[0] if name else '?'
    draw_text(surface, initial, font_medium, WHITE, user_icon_x, user_icon_y, align="center")

def draw_footer_nav(surface, mouse_pos):
    """Draws the fixed bottom navigation bar and returns rects."""
    footer_height = 60
    footer_rect = pygame.Rect(0, HEIGHT - footer_height, WIDTH, footer_height)
    pygame.draw.rect(surface, WHITE, footer_rect)
    pygame.draw.line(surface, LIGHT_GREY, (0, HEIGHT - footer_height), (WIDTH, HEIGHT - footer_height), 1)
    
    nav_items = [
        (SCREEN_HOME, "Home"), 
        (SCREEN_TRANSFERS, "Transfers"), 
        (SCREEN_PAYMENTS, "Payments"), 
        (SCREEN_MORE, "More")
    ]
    
    item_width = WIDTH // len(nav_items)
    button_rects = {} 
    
    for i, (screen_name, label) in enumerate(nav_items):
        x_center = i * item_width + item_width // 2
        
        is_active = (current_screen == screen_name)
        rect = pygame.Rect(i * item_width, HEIGHT - footer_height, item_width, footer_height)
        button_rects[screen_name] = rect
        
        if is_active:
            color = STAR_BLUE
        elif rect.collidepoint(mouse_pos): 
            color = STAR_BLUE_LIGHT
        else:
            color = DARK_GREY
        
        icon_size = 18
        icon_rect = pygame.Rect(x_center - icon_size//2, HEIGHT - footer_height + 10, icon_size, icon_size)
        
        # Simple placeholder icons (filled square)
        pygame.draw.rect(surface, color, icon_rect)
        
        draw_text(surface, label, font_small, color, x_center, HEIGHT - 20, align="center")
        
    return button_rects

# --- Drawing Functions for Input Fields ---

def draw_input_field(surface, label_text, input_text, active, y_pos, max_len, is_pin=False, x_offset=40):
    """Draws a standard text input field and returns its rect for click detection."""
    
    label_text_width = 80 
    input_field_margin_x = x_offset 
    
    # Label
    draw_text(surface, label_text, font_medium, DARK_GREY, input_field_margin_x, y_pos + 20, align="left")

    # Field Geometry
    input_x = input_field_margin_x + label_text_width + 10 
    input_width = WIDTH - input_x - x_offset 
    input_height = 40
    
    input_rect = pygame.Rect(input_x, y_pos, input_width, input_height)
    
    # Draw box
    pygame.draw.rect(surface, WHITE, input_rect, border_radius=5)
    border_color = STAR_BLUE if active else DARK_GREY
    pygame.draw.rect(surface, border_color, input_rect, 2, border_radius=5)
    
    # Determine text to display (mask PIN)
    display_text = input_text
    if is_pin:
        display_text = "*" * len(input_text)

    # Limit displayed text if it exceeds the box width
    text_width = font_medium.size(display_text)[0]
    if text_width > input_width - 20: 
        max_chars = int((input_width - 20) / (font_medium.size('W')[0]))
        display_text = display_text[-max_chars:]
        text_width = font_medium.size(display_text)[0]

    # Draw Text (Left aligned, vertically centered)
    draw_text(surface, display_text, font_medium, DARK_GREY, input_rect.left + 10, y_pos + 10, align="left")
    
    # Cursor
    global cursor_visible
    if active and cursor_visible:
        cursor_x = input_rect.left + 10 + text_width
        pygame.draw.line(surface, BLACK, (cursor_x, y_pos + 10), (cursor_x, y_pos + input_height - 10), 2)
        
    return input_rect

def draw_pin_field(surface, input_text, active, y_pos, x_offset=40):
    """Draws segmented PIN boxes (for Login/Register) and returns their individual rects."""
    
    global pin_boxes_rects # Use the global rect list
    pin_boxes_rects = []
    
    label_text_width = 80 
    input_field_margin_x = x_offset
    
    # Field Geometry
    input_x_start = input_field_margin_x + label_text_width + 10 
    input_width = WIDTH - input_x_start - input_field_margin_x 
    
    pin_box_size = 35
    pin_box_spacing = 10
    total_pin_width = (PIN_LENGTH * pin_box_size) + ((PIN_LENGTH - 1) * pin_box_spacing)
    
    pin_start_x = input_x_start + (input_width - total_pin_width) // 2 
    pin_y = y_pos
    
    for i in range(PIN_LENGTH):
        box_x = pin_start_x + i * (pin_box_size + pin_box_spacing)
        box_rect = pygame.Rect(box_x, pin_y, pin_box_size, pin_box_size)
        pin_boxes_rects.append(box_rect) 

        pygame.draw.rect(surface, WHITE, box_rect, border_radius=5)
        
        # Highlight next empty box if active
        border_color = DARK_GREY
        if active and i == len(input_text):
            border_color = STAR_BLUE 
        
        pygame.draw.rect(surface, border_color, box_rect, 2, border_radius=5)
        
        # Display masked character
        if i < len(input_text):
            draw_text(surface, "*", font_large, DARK_GREY, box_rect.centerx, box_rect.centery, align="center")
            
    return pin_boxes_rects

# --- Input Reset Handlers ---

def reset_login_register_inputs(clear_message=True):
    """Resets input variables for login/register flow."""
    global username_input, password_input, name_input, active_input, login_message
    username_input = ""
    password_input = ""
    name_input = ""
    active_input = "username"
    if clear_message:
        login_message = ""

def reset_payment_inputs(clear_message=True):
    """Resets input variables for payment form."""
    global payment_account_no, payment_recipient_name, payment_amount, payment_otp
    global active_payment_input, payment_message
    payment_account_no = ""
    payment_recipient_name = ""
    payment_amount = ""
    payment_otp = ""
    active_payment_input = "payment_account_no"
    if clear_message:
        payment_message = ""

def reset_all_inputs(clear_message=True):
    """Resets all input forms."""
    reset_login_register_inputs(clear_message)
    reset_payment_inputs(clear_message)

# --- App Screen Drawing Functions ---

def draw_account_card(surface, start_y):
    """Draws the main account balance card using current_account data."""
    card_margin_x = 20
    card_width = WIDTH - (card_margin_x * 2)
    card_height = 130
    card_rect = pygame.Rect(card_margin_x, start_y, card_width, card_height)
    
    name = user_data.get(current_user_id, {}).get("name", "User")
    balance = current_account.get('balance', 0.00)
    account_number = current_account.get('accountNumber', 'N/A')
    
    # Card background and shadow 
    pygame.draw.rect(surface, (200, 200, 200), (card_margin_x + 2, start_y + 2, card_width, card_height), border_radius=15)
    pygame.draw.rect(surface, WHITE, card_rect, border_radius=15)
    
    # Card Title and Username
    draw_text(surface, f"Welcome, {name.split()[-1]}", font_medium, DARK_GREY, card_margin_x + 15, start_y + 15)
    
    # Account Number
    # Clean up account number formatting
    display_acc_no = str(account_number).replace(" ", "").replace("-", "")
    formatted_acc_no = ' '.join(display_acc_no[i:i+4] for i in range(0, len(display_acc_no), 4))
    
    draw_text(surface, f"Savings A/C: {formatted_acc_no}", font_small, DARK_GREY, card_margin_x + 15, start_y + 40)
    
    # Balance Label
    draw_text(surface, "Available Balance (PKR)", font_small, (150, 150, 150), card_margin_x + 15, start_y + 75)

    # Balance Amount (Large and Bold)
    balance_text = "{:,.2f}".format(balance)
    draw_text(surface, balance_text, font_large, STAR_BLUE, card_margin_x + 15, start_y + 95)
    
    # View Statement Button (Placeholder)
    button_x = card_margin_x + card_width - 15
    draw_text(surface, "View >", font_small, STAR_BLUE, button_x, start_y + 20, align="right")
    
    return card_rect.bottom + 20

def draw_quick_actions(surface, start_y):
    """Draws a row of quick action buttons with more spacing."""
    
    draw_text(surface, "Quick Actions", font_medium, DARK_GREY, 20, start_y)
    
    actions_y = start_y + 30
    icon_size = 40
    
    # Increased spacing significantly (from 40 to 45)
    spacing = 45 
    
    actions_list = [
        (SCREEN_TRANSFERS, "Transfer"), # Shortened label for better fit
        (SCREEN_PAYMENTS, "Pay Bill"), # Shortened label
        (SCREEN_ACCOUNT_INFO, "Account"), # Shortened label - Links to new screen
        ("Investments", "Invest") # Shortened label
    ]
    num_actions = len(actions_list)
    
    # Recalculate start_x based on new, larger spacing
    total_width = (num_actions * icon_size) + ((num_actions - 1) * spacing)
    start_x = (WIDTH - total_width) // 2 
    
    action_rects = {}
    
    for i, (action_name, label) in enumerate(actions_list):
        x = start_x + (i * (icon_size + spacing))
        
        # Clickable Rect (encompassing icon and label)
        rect = pygame.Rect(x, actions_y, icon_size, icon_size + 20)
        action_rects[action_name] = rect
        
        # Draw Icon Circle
        pygame.draw.circle(surface, STAR_BLUE, (x + icon_size//2, actions_y + icon_size//2), icon_size//2, 0)
        
        # Draw Placeholder Icon (white square inside the blue circle)
        icon_color = WHITE
        pygame.draw.rect(surface, icon_color, (x + 10, actions_y + 10, icon_size - 20, icon_size - 20))
        
        # Draw Label
        draw_text(surface, label, font_small, DARK_GREY, x + icon_size//2, actions_y + icon_size + 10, align="center")
        
    return action_rects, actions_y + icon_size + 30

def draw_transactions(surface, start_y, is_payment_history=False):
    """
    Draws the list of recent transactions.
    Ensures clear display of amount, recipient, and date without extra formatting.
    """
    
    if not is_payment_history: 
        draw_text(surface, "Recent History", font_medium, DARK_GREY, 20, start_y)
    
    list_start_y = start_y + 30
    
    # Get sorted transactions (latest first)
    transactions = sorted(current_account.get('transactions', []), key=lambda x: x.get('date', 0), reverse=True)
    
    # Filter out the neutral 'Account Opened' transaction (amount 0.00)
    display_transactions = [
        tx for tx in transactions 
        if not (tx.get('desc', '').endswith('Account Opened') and tx.get('amount') == 0.00)
    ]
    
    for i, tx in enumerate(display_transactions):
        y = list_start_y + (i * 65)
        
        if y > HEIGHT - 60: break # Stop drawing if beyond screen boundary
        
        tx_rect = pygame.Rect(10, y, WIDTH - 20, 55)
        pygame.draw.rect(surface, LIGHT_GREY if i % 2 == 0 else WHITE, tx_rect, border_radius=8)
            
        icon_color = RED if tx['amount'] < 0 else ACCENT_GREEN
        pygame.draw.circle(surface, icon_color, (35, y + 27), 10)

        # 1. Main Description (Recipient/Source)
        recipient = tx.get('recipient', 'N/A')
        display_desc = recipient
        
        # If it's a payment or withdrawal, show who it went to/where it was used
        if tx['amount'] < 0 and recipient not in ['Self', 'N/A']:
             # Use the actual description if available, otherwise just use recipient
             display_desc = tx.get('desc', 'Payment/Withdrawal') if tx.get('desc', 'Payment/Withdrawal') != f"Payment to {recipient}" else f"Payment to {recipient}"
        elif tx['amount'] > 0:
             display_desc = f"Deposit from {recipient}"
        
        draw_text(surface, display_desc, font_medium, DARK_GREY, 55, y + 10)
        
        # 2. Date 
        date_display = time.strftime("%b %d, %Y", time.localtime(tx['date']))
        draw_text(surface, date_display, font_small, (150, 150, 150), 55, y + 35)
            
        # 3. Amount (PKR)
        amount_text = "{:,.2f}".format(abs(tx['amount']))
        sign_text = "-" if tx['amount'] < 0 else "+"
            
        amount_color = RED if tx['amount'] < 0 else STAR_BLUE # Use STAR_BLUE for deposits/info
            
        # Show amount in the top right corner
        draw_text(surface, sign_text + " PKR " + amount_text, font_mono, amount_color, WIDTH - 20, y + 20, align="right")
        
    return list_start_y + len(display_transactions) * 65

def draw_home_screen(surface):
    """Draws the main dashboard content. Returns only action_rects."""
    content_start_y = 70 
    next_y = draw_account_card(surface, content_start_y)
    action_rects, next_y = draw_quick_actions(surface, next_y) 
    draw_transactions(surface, next_y)
    return action_rects 

def draw_transfers_screen(surface):
    """Draws the transfers menu content."""
    draw_text(surface, "Send Money", font_large, STAR_BLUE, WIDTH // 2, 80, align="center")
    draw_text(surface, "Select a method for fund transfer:", font_medium, DARK_GREY, 20, 120)
    
    methods = [
        ("Own Accounts", "Move between your accounts"), 
        ("Star Bank Account", "Transfer to another SB account"), 
        ("Other Bank Account", "Inter Bank Fund Transfer")
    ]
    y = 150
    for title, subtitle in methods:
        y += 70
        pygame.draw.rect(surface, WHITE, (20, y, WIDTH - 40, 60), border_radius=10)
        pygame.draw.rect(surface, LIGHT_GREY, (20, y, WIDTH - 40, 60), 1, border_radius=10)
        
        draw_text(surface, title, font_medium, DARK_GREY, 35, y + 10)
        draw_text(surface, subtitle, font_small, (150, 150, 150), 35, y + 35)

def draw_payments_screen(surface, mouse_pos):
    """Draws the new payment bar and existing payment history."""
    global payment_button_rect
    
    # --- New Payment Bar/Form ---
    form_y = 70
    draw_text(surface, "New Bill Payment", font_large, STAR_BLUE, WIDTH // 2, form_y + 10, align="center")
    
    # Input fields
    y_input = form_y + 40
    
    # Account Number (Recipient)
    acc_rect = draw_input_field(surface, "Acc No:", payment_account_no, active_payment_input == "payment_account_no", y_input, ACCOUNT_NO_MAX_LEN)
    y_input += 50
    
    # Recipient Name
    name_rect = draw_input_field(surface, "Recipient:", payment_recipient_name, active_payment_input == "payment_recipient_name", y_input, NAME_MAX_LEN)
    y_input += 50
    
    # Amount
    amount_rect = draw_input_field(surface, "Amount:", payment_amount, active_payment_input == "payment_amount", y_input, AMOUNT_MAX_LEN)
    y_input += 50
    
    # OTP (4 digits) - Removed hardcoded OTP display
    otp_rect = draw_input_field(surface, "OTP:", payment_otp, active_payment_input == "payment_otp", y_input, OTP_MAX_LEN, is_pin=True)
    y_input += 60

    # Payment Button
    button_y = y_input
    button_width = WIDTH - 80 
    payment_button_rect = pygame.Rect(40, button_y, button_width, 40)
    
    button_color = STAR_BLUE_LIGHT if payment_button_rect.collidepoint(mouse_pos) else STAR_BLUE
    pygame.draw.rect(surface, button_color, payment_button_rect, border_radius=5)
    draw_text(surface, "PROCESS PAYMENT", font_large, WHITE, WIDTH // 2, button_y + 20, align="center")
    
    # Message Area
    color = ACCENT_GREEN if "Success" in payment_message else RED
    draw_text(surface, payment_message, font_medium, color, WIDTH // 2, button_y + 55, align="center")
    
    next_y = button_y + 80
    
    # --- Old Payments/Transaction History ---
    
    draw_text(surface, "--- Payment History ---", font_medium, DARK_GREY, WIDTH // 2, next_y, align="center")
    
    # We reuse draw_transactions function for history, but start it lower down
    draw_transactions(surface, next_y + 20, is_payment_history=True)
    
    return [acc_rect, name_rect, amount_rect, otp_rect]

def draw_account_info_screen(surface, mouse_pos):
    """
    Draws the account details screen with dynamic data, ensuring data is displayed 
    and handles the Delete Account button.
    """
    global delete_account_rect
    
    # Screen Title
    draw_text(surface, "Account Information", font_large, STAR_BLUE, WIDTH // 2, 80, align="center")
    
    # --- Data Retrieval ---
    user_info = user_data.get(current_user_id, {})
    
    # 1. User Data
    user_name = user_info.get("name", "N/A")
    user_id = current_user_id if current_user_id else "N/A"
    
    # 2. Account Data
    if current_account:
        account_name = current_account.get('accountName', 'N/A')
        account_number = current_account.get('accountNumber', 'N/A')
        balance = current_account.get('balance', 0.00)
    else:
        account_name, account_number, balance = 'N/A', 'N/A', 0.00
        
    # Formatting for display
    formatted_balance = f"PKR {balance:,.2f}"
    
    # Clean up account number formatting for display
    formatted_acc_no = str(account_number).replace(" ", "").replace("-", "")
    formatted_acc_no = ' '.join(formatted_acc_no[i:i+4] for i in range(0, len(formatted_acc_no), 4))
    
    # --- Details List ---
    details = [
        ("Full Name", user_name),
        ("User ID", user_id),
        ("Account Name", account_name),
        ("Account Number", formatted_acc_no),
        ("Current Balance", formatted_balance),
        ("Account Status", "Active"),
    ]
    
    y_start = 150
    line_spacing = 50
    margin_x = 40
    
    # Draw the details dynamically
    for label, value in details:
        y_start += line_spacing - 5 # Reduced line spacing slightly after title
        
        # 1. Draw Label (Left side, at x=40)
        draw_text(surface, f"{label}:", font_medium, DARK_GREY, margin_x, y_start, align="left")
        
        # 2. Draw Value (Right side, using x=WIDTH - 40 for right alignment)
        draw_text(surface, value, font_medium, STAR_BLUE, WIDTH - margin_x, y_start, align="right")
        
        # Separator line
        pygame.draw.line(surface, LIGHT_GREY, (20, y_start + 25), (WIDTH - 20, y_start + 25), 1)
        
    # --- Delete Account Button ---
    button_y = HEIGHT - 150
    delete_account_rect = pygame.Rect(margin_x, button_y, WIDTH - 2 * margin_x, 40)

    button_color = (255, 100, 100) if delete_account_rect.collidepoint(mouse_pos) else RED
    
    pygame.draw.rect(surface, button_color, delete_account_rect, border_radius=5)
    draw_text(surface, "DELETE ACCOUNT (CAUTION)", font_medium, WHITE, WIDTH // 2, button_y + 20, align="center")
    
    return delete_account_rect


def draw_more_screen(surface):
    """Draws the settings/more services content including Account Info and Delete Account."""
    draw_text(surface, "More Services", font_large, STAR_BLUE, WIDTH // 2, 80, align="center")
    
    options = [
        {"label": "Account Info", "action": SCREEN_ACCOUNT_INFO, "color": STAR_BLUE}, # Links to new screen
        {"label": "Settings & Security", "action": "settings"}, 
        {"label": "FAQs & Help", "action": "help"}, 
        {"label": "Locate Us (ATM/Branch)", "action": "location"}, 
        {"label": "Delete Account", "action": "delete", "color": RED}, # Dangerous action
        {"label": "Log Out", "action": "logout", "color": RED}
    ]
    
    menu_rects = {}
    y = 120
    
    for option in options:
        y += 40
        
        rect = pygame.Rect(20, y - 5, WIDTH - 40, 30)
        menu_rects[option['action']] = rect

        color = option.get('color', DARK_GREY)
        draw_text(surface, option['label'], font_medium, color, 40, y)
        
        # Add confirmation text for Delete
        if option['action'] == 'delete':
            draw_text(surface, "(Click to Confirm)", font_small, RED, WIDTH - 40, y, align="right")
            
        pygame.draw.line(surface, LIGHT_GREY, (20, y + 25), (WIDTH - 20, y + 25), 1)
        
    return menu_rects

# --- Payment Handler ---

def handle_new_payment():
    """Validates payment form and processes transaction."""
    global payment_message, payment_amount, payment_otp
    global payment_account_no, payment_recipient_name

    amount_f = 0.0
    
    # 1. Validation
    if not (payment_account_no and payment_recipient_name and payment_amount and payment_otp):
        payment_message = "All fields are required."
        return
        
    try:
        amount_f = float(payment_amount)
        if amount_f <= 0:
            payment_message = "Amount must be greater than zero."
            return
    except ValueError:
        payment_message = "Invalid amount format."
        return

    if payment_otp != OTP_CODE:
        payment_message = "OTP Invalid. Try again."
        payment_otp = "" # Clear OTP field
        return

    if current_account.get('balance', 0.0) < amount_f:
        payment_message = "Insufficient funds."
        return

    # 2. Success: Process Transaction
    payment_desc = f"Payment to {payment_recipient_name}"
    
    # Amount is negative for debit
    update_user_balance(-amount_f, payment_desc, recipient=payment_recipient_name, tx_type="payment")
    
    payment_message = f"Success! PKR {amount_f:,.2f} sent to {payment_recipient_name}."
    
    # 3. Clear fields
    reset_payment_inputs(clear_message=False)


# --- Key and Click Handlers (Login/Register) ---

def handle_login_click(pos):
    """Handles clicks on Login buttons/fields."""
    global active_input, app_state, login_button_rect, login_register_links
    global pin_boxes_rects

    # Access the rects stored in the global dictionary
    if 'login' not in login_register_links:
        # print("Error: login_register_links['login'] not initialized.")
        return

    user_id_rect, register_link_rect = login_register_links['login']

    if user_id_rect.collidepoint(pos):
        active_input = "username"
    elif login_button_rect and login_button_rect.collidepoint(pos):
        handle_login_attempt()
    elif register_link_rect.collidepoint(pos):
        app_state = STATE_REGISTER
        reset_all_inputs()
    else: # Check PIN boxes
        clicked_pin = False
        for rect in pin_boxes_rects:
            if rect.collidepoint(pos):
                active_input = "password"
                clicked_pin = True
                break
        if not clicked_pin: active_input = None

def handle_register_click(pos):
    """Handles clicks on Register buttons/fields."""
    global active_input, app_state, register_button_rect, login_register_links
    global pin_boxes_rects

    if 'register' not in login_register_links:
        # print("Error: login_register_links['register'] not initialized.")
        return

    user_id_rect, name_rect, login_link_rect = login_register_links['register']

    if user_id_rect.collidepoint(pos):
        active_input = "username"
    elif name_rect.collidepoint(pos):
        active_input = "name"
    elif register_button_rect and register_button_rect.collidepoint(pos):
        handle_register_attempt()
    elif login_link_rect.collidepoint(pos):
        app_state = STATE_LOGIN
        reset_all_inputs()
    else: # Check PIN boxes
        clicked_pin = False
        for rect in pin_boxes_rects:
            if rect.collidepoint(pos):
                active_input = "password"
                clicked_pin = True
                break
        if not clicked_pin: active_input = None

def handle_key_input(event):
    """Handles keyboard input based on the current active state and screen."""
    global username_input, password_input, name_input, active_input
    global payment_account_no, payment_recipient_name, payment_amount, payment_otp
    global active_payment_input 
    
    current_input_ref = None
    max_len = 0
    is_numeric = False
    is_pin_input = False
    
    # 1. Determine active field and properties
    if app_state == STATE_LOGIN or app_state == STATE_REGISTER:
        if active_input == "username":
            current_input_ref = "username_input"
            max_len = USER_ID_MAX_LEN
        elif active_input == "password":
            current_input_ref = "password_input"
            max_len = PIN_LENGTH
            is_numeric = True
            is_pin_input = True
        elif active_input == "name":
            current_input_ref = "name_input"
            max_len = NAME_MAX_LEN
            
    elif app_state == STATE_APP and current_screen == SCREEN_PAYMENTS:
        if active_payment_input == "payment_account_no":
            current_input_ref = "payment_account_no"
            max_len = ACCOUNT_NO_MAX_LEN
            is_numeric = True
        elif active_payment_input == "payment_recipient_name":
            current_input_ref = "payment_recipient_name"
            max_len = NAME_MAX_LEN
        elif active_payment_input == "payment_recipient_name":
            current_input_ref = "payment_recipient_name"
            max_len = NAME_MAX_LEN
        elif active_payment_input == "payment_amount":
            current_input_ref = "payment_amount"
            max_len = AMOUNT_MAX_LEN
            is_numeric = True
        elif active_payment_input == "payment_otp":
            current_input_ref = "payment_otp"
            max_len = OTP_MAX_LEN
            is_numeric = True
            is_pin_input = True

    if not current_input_ref: return # No active field

    current_input = globals()[current_input_ref]
    
    # 2. BACKSPACE Logic
    if event.key == pygame.K_BACKSPACE:
        globals()[current_input_ref] = current_input[:-1]
        return

    # 3. ENTER/RETURN Logic (for sequential input/submission)
    if event.key == pygame.K_RETURN:
        if app_state == STATE_LOGIN:
            if active_input == "username": active_input = "password"
            elif active_input == "password": handle_login_attempt()
        elif app_state == STATE_REGISTER:
            if active_input == "username": active_input = "name"
            elif active_input == "name": active_input = "password"
            elif active_input == "password": handle_register_attempt()
        elif app_state == STATE_APP and current_screen == SCREEN_PAYMENTS:
            if active_payment_input == "payment_account_no": active_payment_input = "payment_recipient_name"
            elif active_payment_input == "payment_recipient_name": active_payment_input = "payment_amount"
            elif active_payment_input == "payment_amount": active_payment_input = "payment_otp"
            elif active_payment_input == "payment_otp": handle_new_payment()
        return

    # 4. Regular Character Input
    if event.unicode and len(current_input) < max_len:
        
        char = event.unicode
        
        # Numeric check (applies to PIN, Account No, Amount)
        if is_numeric:
            if is_pin_input and not char.isdigit():
                return
            if not is_pin_input and not (char.isdigit() or (char == '.' and '.' not in current_input)): 
                return
            if current_input_ref == "payment_amount" and char == '.':
                 if '.' in current_input:
                     return # Already has a decimal point
            
        # Append the character
        globals()[current_input_ref] += char


def handle_login_attempt():
    """Performs the login validation and state transition."""
    global app_state, login_message, username_input, password_input
    
    if username_input in user_data and user_data[username_input]['pin'] == password_input:
        update_mock_data_for_user(username_input) # Load real user data
        app_state = STATE_APP  # SUCCESS
        reset_all_inputs()
    else:
        login_message = "Invalid User ID or PIN."
        password_input = "" 
        active_input = "password" 

def handle_register_attempt():
    """Stores new user with a zero balance and saves data to file."""
    global app_state, login_message, user_data
    global username_input, password_input, name_input
    
    if not username_input or not password_input or not name_input:
        login_message = "All fields are required."
        return
        
    if len(password_input) != PIN_LENGTH:
        login_message = "PIN must be exactly {} digits.".format(PIN_LENGTH)
        return
        
    if username_input in user_data:
        login_message = "User ID already exists."
        return
        
    # NEW LOGIC: Use the standardized account creator function
    new_account = create_default_account(name_input)
    
    user_data[username_input] = {
        "pin": password_input, 
        "name": name_input,
        "accounts": [new_account]
    }
    save_user_data()
    
    reset_all_inputs(clear_message=False)
    login_message = "Registration successful! Please log in."
    app_state = STATE_LOGIN

# --- Main Application Loop ---
def main_loop():
    global current_screen, footer_rects, app_state, splash_start_time, active_input, active_payment_input
    global cursor_visible, cursor_timer, pin_boxes_rects, login_register_links, delete_account_rect
    
    load_user_data()
    
    clock = pygame.time.Clock()
    running = True
    
    # Stores rects for click detection
    quick_action_rects = {}
    more_menu_rects = {}
    payment_input_rects = []
    
    while running:
        current_time = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos() 
        
        # Cursor blink logic
        if app_state != STATE_APP or current_screen == SCREEN_PAYMENTS:
            if current_time - cursor_timer > CURSOR_BLINK_RATE:
                cursor_visible = not cursor_visible
                cursor_timer = current_time

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                
                if app_state == STATE_LOGIN:
                    handle_login_click(pos)
                
                elif app_state == STATE_REGISTER:
                    handle_register_click(pos)
                
                elif app_state == STATE_APP:
                    
                    # 1. Footer Navigation
                    for label, rect in footer_rects.items():
                        if rect.collidepoint(pos):
                            current_screen = label
                            reset_payment_inputs() # Clear payment form if switching screen
                            break

                    # 2. Home Screen Quick Actions (only works if we're on Home)
                    if current_screen == SCREEN_HOME:
                        for action, rect in quick_action_rects.items():
                            if rect.collidepoint(pos):
                                if action in [SCREEN_TRANSFERS, SCREEN_PAYMENTS, SCREEN_ACCOUNT_INFO]:
                                    current_screen = action
                                else:
                                    print(f"Clicked {action} (Not implemented)")
                                break

                    # 3. Payments Screen Form Clicks
                    elif current_screen == SCREEN_PAYMENTS:
                        # Check payment submission button
                        if payment_button_rect and payment_button_rect.collidepoint(pos):
                            handle_new_payment()
                        
                        # Check input field activation
                        for i, rect in enumerate(payment_input_rects):
                            if rect.collidepoint(pos):
                                # List of payment inputs in order
                                active_payment_input = ["payment_account_no", "payment_recipient_name", "payment_amount", "payment_otp"][i]
                                break
                        else:
                            active_payment_input = None


                    # 4. More Screen Menu Clicks
                    elif current_screen == SCREEN_MORE:
                        for action, rect in more_menu_rects.items():
                            if rect.collidepoint(pos):
                                if action == SCREEN_ACCOUNT_INFO:
                                    current_screen = SCREEN_ACCOUNT_INFO
                                elif action == "logout":
                                    handle_logout()
                                elif action == "delete":
                                    # Simple, instant confirmation (since we cannot use alert/confirm)
                                    handle_delete_account()
                                    
                                break
                                
                    # 5. Account Info Screen Clicks (for Delete Button)
                    elif current_screen == SCREEN_ACCOUNT_INFO:
                        if delete_account_rect and delete_account_rect.collidepoint(pos):
                            handle_delete_account() # Deletes user and logs out
                            break


                cursor_timer = current_time 
                cursor_visible = True

            if event.type == pygame.KEYDOWN:
                handle_key_input(event)
                cursor_timer = current_time
                cursor_visible = True

        # 1. Fill the background
        screen.fill(LIGHT_GREY)
        
        # --- Drawing based on App State ---
        if app_state == STATE_SPLASH:
            time_elapsed = pygame.time.get_ticks() - splash_start_time
            draw_splash(screen, time_elapsed)
            
            if time_elapsed > SPLASH_DURATION:
                app_state = STATE_LOGIN
                reset_all_inputs() 

        elif app_state == STATE_LOGIN:
            user_rect, register_link_rect = draw_login(screen, mouse_pos) 
            login_register_links['login'] = (user_rect, register_link_rect) # Update global rects

        elif app_state == STATE_REGISTER:
            user_rect, name_rect, login_link_rect = draw_register(screen, mouse_pos)
            login_register_links['register'] = (user_rect, name_rect, login_link_rect) # Update global rects
            
        elif app_state == STATE_APP:
            draw_header(screen)
            
            # --- Draw Main Content ---
            if current_screen == SCREEN_HOME:
                quick_action_rects = draw_home_screen(screen) 
            elif current_screen == SCREEN_TRANSFERS:
                draw_transfers_screen(screen)
            elif current_screen == SCREEN_PAYMENTS:
                payment_input_rects = draw_payments_screen(screen, mouse_pos) # Update payment input rects
            elif current_screen == SCREEN_ACCOUNT_INFO:
                # Capture the delete button rect for event handling
                delete_account_rect = draw_account_info_screen(screen, mouse_pos)
            elif current_screen == SCREEN_MORE:
                more_menu_rects = draw_more_screen(screen) # Update menu rects

            # --- Draw Footer ---
            footer_rects = draw_footer_nav(screen, mouse_pos)

        # 5. Update the display
        pygame.display.flip()
        
        clock.tick(60)

    save_user_data() 
    pygame.quit()
    sys.exit()

# --- Login/Register Drawing Functions (Needed for main_loop to work) ---

def draw_login(surface, mouse_pos):
    """Draws the login screen."""
    global login_button_rect, pin_boxes_rects
    surface.fill(LIGHT_GREY)

    draw_star_logo(surface, WIDTH // 2, 100, 50, STAR_BLUE)
    draw_text(surface, "Star Bank", font_large, STAR_BLUE, WIDTH // 2, 170, align="center")
    draw_text(surface, "Secure Mobile Login", font_medium, DARK_GREY, WIDTH // 2, 210, align="center")

    user_rect = draw_input_field(surface, "User ID:", username_input, active_input == "username", 300, USER_ID_MAX_LEN)
    draw_text(surface, "Password:", font_medium, DARK_GREY, 40, 380 + 20, align="left")
    pin_boxes_rects = draw_pin_field(surface, password_input, active_input == "password", 380)

    button_y = 480
    login_button_rect = pygame.Rect(40, button_y, WIDTH - 80, 40)
    button_color = STAR_BLUE_LIGHT if login_button_rect.collidepoint(mouse_pos) else STAR_BLUE
    
    pygame.draw.rect(surface, button_color, login_button_rect, border_radius=5)
    draw_text(surface, "LOG IN", font_large, WHITE, WIDTH // 2, button_y + 20, align="center")
    
    draw_text(surface, login_message, font_medium, RED, WIDTH // 2, 530, align="center")
    
    register_link_y = 570
    draw_text(surface, "New User? Register Now", font_medium, STAR_BLUE_LIGHT, WIDTH // 2, register_link_y, align="center")
    register_link_rect = pygame.Rect(WIDTH // 2 - 80, register_link_y - 10, 160, 20)
    
    return user_rect, register_link_rect

def draw_register(surface, mouse_pos):
    """Draws the user registration screen."""
    global register_button_rect, pin_boxes_rects
    surface.fill(LIGHT_GREY)

    draw_star_logo(surface, WIDTH // 2, 80, 40, STAR_BLUE)
    draw_text(surface, "Create New Account", font_large, STAR_BLUE, WIDTH // 2, 150, align="center")

    user_rect = draw_input_field(surface, "User ID:", username_input, active_input == "username", 200, USER_ID_MAX_LEN)
    name_rect = draw_input_field(surface, "Full Name:", name_input, active_input == "name", 280, NAME_MAX_LEN)
    draw_text(surface, "Set PIN:", font_medium, DARK_GREY, 40, 360 + 20, align="left")
    pin_boxes_rects = draw_pin_field(surface, password_input, active_input == "password", 360)


    button_y = 460
    register_button_rect = pygame.Rect(40, button_y, WIDTH - 80, 40)
    button_color = ACCENT_GREEN if register_button_rect.collidepoint(mouse_pos) else STAR_BLUE
    
    pygame.draw.rect(surface, button_color, register_button_rect, border_radius=5)
    draw_text(surface, "REGISTER", font_large, WHITE, WIDTH // 2, button_y + 20, align="center")
    
    draw_text(surface, login_message, font_medium, RED, WIDTH // 2, 510, align="center")
    
    login_link_y = 550
    draw_text(surface, "Back to Login", font_medium, STAR_BLUE_LIGHT, WIDTH // 2, login_link_y, align="center")
    login_link_rect = pygame.Rect(WIDTH // 2 - 60, login_link_y - 10, 120, 20)
    
    return user_rect, name_rect, login_link_rect

def draw_splash(surface, time_elapsed):
    """Draws the animated splash screen."""
    surface.fill(STAR_BLUE)
    max_logo_size = 100
    if time_elapsed < SPLASH_DURATION / 2:
        size_progress = time_elapsed / (SPLASH_DURATION / 2)
        logo_size = max_logo_size * size_progress
    else:
        logo_size = max_logo_size
        
    draw_star_logo(surface, WIDTH // 2, HEIGHT // 2 - 40, int(logo_size), WHITE)
    
    if time_elapsed > 500:
        draw_text(surface, "Star Bank", font_large, WHITE, WIDTH // 2, HEIGHT // 2 + 70, align="center")
        draw_text(surface, "Banking Secured", font_medium, LIGHT_GREY, WIDTH // 2, HEIGHT // 2 + 100, align="center")

if __name__ == '__main__':
    main_loop()