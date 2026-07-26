import pygame
import sys
import datetime 
import math

# Initialize Pygame
pygame.init()

# --- Configuration ---
# Screen dimensions for the full dashboard (UPDATED TO 600)
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600 
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

# Colors 
DARK_NAVY = (24, 25, 52) 
LIGHT_GREY_BG = (240, 240, 240) 
CARD_BG = (255, 255, 255) # WHITE
TEXT_DARK = (50, 50, 50) 
TEXT_MEDIUM = (100, 100, 100) 
TEXT_LIGHT = (150, 150, 150) 
ACCENT_BLUE = (0, 123, 255) 
ACCENT_YELLOW = (255, 200, 0) 
PURPLE_ACCENT_HEADER_NAV = (110, 70, 200) 
LOGIN_BTN_BG = (35, 36, 68) 
LOGIN_BTN_HOVER = (50, 51, 80) 
DROPDOWN_BG = (45, 46, 78) 
WHITE = (255, 255, 255) 
CALENDAR_TODAY_BG = (200, 200, 200) 
EVENT_DOT_BLUE = (0, 120, 215) 
EVENT_DOT_GREEN = (0, 180, 0) 
EVENT_DOT_ORANGE = (255, 165, 0) 

# Fonts
try:
    # Attempt to load default font
    HEADER_LOGO_FONT = pygame.font.Font(None, 28) 
    HEADER_NAV_FONT = pygame.font.Font(None, 22)
    CARD_TITLE_FONT = pygame.font.Font(None, 24)
    CARD_TEXT_FONT = pygame.font.Font(None, 18)
    SMALL_TEXT_FONT = pygame.font.Font(None, 16)
    PROGRESS_PERCENT_FONT = pygame.font.Font(None, 36)
    CALENDAR_MONTH_FONT = pygame.font.Font(None, 20)
    CALENDAR_DAY_HEADER_FONT = pygame.font.Font(None, 18)
    CALENDAR_DATE_FONT = pygame.font.Font(None, 18)
    DROPDOWN_FONT = pygame.font.Font(None, 20) 
except pygame.error:
    print("Warning: Could not load default font. Using fallback.")
    HEADER_LOGO_FONT = pygame.font.Font(None, 28)
    HEADER_NAV_FONT = pygame.font.Font(None, 22)
    CARD_TITLE_FONT = pygame.font.Font(None, 24)
    CARD_TEXT_FONT = pygame.font.Font(None, 18)
    SMALL_TEXT_FONT = pygame.font.Font(None, 16)
    PROGRESS_PERCENT_FONT = pygame.font.Font(None, 36)
    CALENDAR_MONTH_FONT = pygame.font.Font(None, 20)
    CALENDAR_DAY_HEADER_FONT = pygame.font.Font(None, 18)
    CALENDAR_DATE_FONT = pygame.font.Font(None, 18)
    DROPDOWN_FONT = pygame.font.Font(None, 20)

# --- Setup Window ---
screen = pygame.display.set_mode(SCREEN_SIZE)
pygame.display.set_caption("Faizan Academy Dashboard")

# --- Global State ---
dropdown_open = False 

# --- Calendar Dynamic Data Setup ---
# Use datetime.date.today() to get the true current date (Calendar fix from last request)
today = datetime.date.today() 
current_year = today.year
current_month = today.month
CAL_TODAY = today.day

# Determine first day of month and total days
first_day_of_month = datetime.date(current_year, current_month, 1)
# weekday() returns 0 for Monday, 6 for Sunday (CAL_WEEKDAYS starts M)
start_weekday = first_day_of_month.weekday() 

# Calculate the number of days in the month
if current_month == 12:
    next_month = datetime.date(current_year + 1, 1, 1)
else:
    next_month = datetime.date(current_year, current_month + 1, 1)
days_in_month = (next_month - first_day_of_month).days

# Generate CAL_DATES list (up to 35 elements for 5 rows for fixed layout)
CAL_DATES = []
# Add empty strings for days before the 1st
for _ in range(start_weekday):
    CAL_DATES.append("")

# Add the dates
for day in range(1, days_in_month + 1):
    CAL_DATES.append(day)

# Pad with empty strings to fill the 5 rows (35 slots)
while len(CAL_DATES) < 35:
    CAL_DATES.append("")
CAL_DATES = CAL_DATES[:35] # Ensure it's exactly 35 elements

# Calendar data (static event placeholders applied to current month)
CAL_WEEKDAYS = ["M", "Tu", "W", "Th", "F", "Sa", "Su"] 
# REMOVED: Event dots data for 3, 11, and 24 as requested
CAL_EVENTS = {}


# --- Helper Functions ---

def draw_text(surface, text, font, color, x, y, align="center"):
    """Utility function to draw text on the screen with alignment."""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    if align == "center":
        text_rect.center = (x, y)
    elif align == "left":
        text_rect.midleft = (x, y)
    elif align == "right":
        text_rect.midright = (x, y)
    elif align == "topleft":
        text_rect.topleft = (x, y)
    elif align == "topright":
        text_rect.topright = (x, y)
    elif align == "bottomleft":
        text_rect.bottomleft = (x, y)
    elif align == "bottomright":
        text_rect.bottomright = (x, y)
    surface.blit(text_surface, text_rect)
    return text_rect

def draw_button(surface, rect, text, font, text_color, bg_color, hover_color, mouse_pos, border_radius=5):
    """Draws a button with hover effect."""
    current_bg_color = bg_color
    if rect.collidepoint(mouse_pos):
        current_bg_color = hover_color
    
    pygame.draw.rect(surface, current_bg_color, rect, border_radius=border_radius)
    draw_text(surface, text, font, text_color, rect.centerx, rect.centery)
    return current_bg_color 

def draw_progress_circle(surface, center_x, center_y, radius, percent, line_color, bg_color, text_color, font):
    """Draws a progress circle with percentage text."""
    # Background circle (full circle, thinner line)
    pygame.draw.circle(surface, bg_color, (center_x, center_y), radius, 5)

    # Progress arc
    if percent > 0:
        # Calculate start and end angles (clockwise from top, -PI/2)
        start_angle = - (math.pi / 2)
        end_angle = start_angle + (percent / 100) * (2 * math.pi)
        
        # Draw arc (outer line width 8 to match visual)
        arc_rect = pygame.Rect(center_x - radius, center_y - radius, radius * 2, radius * 2)
        pygame.draw.arc(surface, line_color, arc_rect, start_angle, end_angle, 8)

    # Text in center
    draw_text(surface, f"{percent}%", font, text_color, center_x, center_y - 10)
    draw_text(surface, "Complete", SMALL_TEXT_FONT, TEXT_MEDIUM, center_x, center_y + 10)


# --- Dashboard Header (Top Navigation) ---
HEADER_HEIGHT = 60
# --- MODIFIED: ACADEMY NAME ---
LOGO_TEXT = "FAIZAN ACADEMY" 
LOGO_X = 30
LOGO_Y = HEADER_HEIGHT // 2

# --- MODIFIED: NAV LABELS ---
header_nav_labels = ["Dashboard", "Result", "Fee", "Contact Us", "Settings"]
header_nav_items_rects = []
nav_start_x_header = LOGO_X + draw_text(screen, LOGO_TEXT, HEADER_LOGO_FONT, TEXT_DARK, LOGO_X, LOGO_Y, align="left").width + 60
current_nav_x_header = nav_start_x_header
nav_item_width_header = 90
nav_item_height_header = HEADER_HEIGHT

for label in header_nav_labels:
    rect = pygame.Rect(current_nav_x_header, 0, nav_item_width_header, nav_item_height_header)
    header_nav_items_rects.append({'text': label, 'rect': rect})
    current_nav_x_header += nav_item_width_header + 10

# Right side header elements
HEADER_ICON_SIZE = 30 
HEADER_ICON_Y = HEADER_HEIGHT // 2 
HEADER_PROFILE_RADIUS = 15
HEADER_LOGIN_BTN_WIDTH = 90
HEADER_LOGIN_BTN_HEIGHT = 35

right_margin = 20
login_btn_x = SCREEN_WIDTH - right_margin - HEADER_LOGIN_BTN_WIDTH
# Positioning calculation is simpler as two icons are removed
profile_icon_x = login_btn_x - 10 - (HEADER_PROFILE_RADIUS * 2) 

login_button_header_rect = pygame.Rect(login_btn_x, (HEADER_HEIGHT - HEADER_LOGIN_BTN_HEIGHT) // 2, HEADER_LOGIN_BTN_WIDTH, HEADER_LOGIN_BTN_HEIGHT)

# Dropdown menu setup for login
DROPDOWN_MENU_WIDTH = 150
DROPDOWN_ITEM_HEIGHT = 30
DROPDOWN_MENU_HEIGHT = 2 * DROPDOWN_ITEM_HEIGHT + 10 
DROPDOWN_MENU_X = login_button_header_rect.right - DROPDOWN_MENU_WIDTH
DROPDOWN_MENU_Y = login_button_header_rect.bottom + 5
dropdown_menu_rect = pygame.Rect(DROPDOWN_MENU_X, DROPDOWN_MENU_Y, DROPDOWN_MENU_WIDTH, DROPDOWN_MENU_HEIGHT)
dropdown_items = [
    {"text": "Student Login", "action": lambda: print("Dropdown: Student Login")},
    {"text": "Admin Login", "action": lambda: print("Dropdown: Admin Login")}
]


# --- Dashboard Content Layout ---
DASHBOARD_PADDING = 20
CARD_SPACING = 20
TOP_ROW_Y = HEADER_HEIGHT + DASHBOARD_PADDING

# Card dimensions and positions (calculated based on 600px height)
ANN_WIDTH = 340
# Cards now need to be shorter to fit 600px height
CARD_HEIGHT_SHORT = 120
CARD_HEIGHT_MEDIUM = 180
CARD_HEIGHT_TALL = SCREEN_HEIGHT - TOP_ROW_Y - DASHBOARD_PADDING - CARD_SPACING
CALENDAR_HEIGHT = 190


ANNOUNCEMENTS_RECT = pygame.Rect(DASHBOARD_PADDING, TOP_ROW_Y, ANN_WIDTH, CARD_HEIGHT_SHORT)

ACADEMIC_PROG_RECT = pygame.Rect(DASHBOARD_PADDING, ANNOUNCEMENTS_RECT.bottom + CARD_SPACING, ANN_WIDTH, CARD_HEIGHT_MEDIUM)

UPCOMING_ASSIGN_WIDTH = (SCREEN_WIDTH - (2*DASHBOARD_PADDING) - (2*CARD_SPACING) - ANN_WIDTH - (2*CARD_SPACING) - 250) // 2

UPCOMING_ASSIGN1_RECT = pygame.Rect(ANNOUNCEMENTS_RECT.right + CARD_SPACING, TOP_ROW_Y, UPCOMING_ASSIGN_WIDTH, CARD_HEIGHT_SHORT)
UPCOMING_ASSIGN2_RECT = pygame.Rect(UPCOMING_ASSIGN1_RECT.right + CARD_SPACING, TOP_ROW_Y, UPCOMING_ASSIGN_WIDTH, CARD_HEIGHT_SHORT)

CALENDAR_WIDTH = UPCOMING_ASSIGN1_RECT.width + CARD_SPACING + UPCOMING_ASSIGN2_RECT.width
CALENDAR_RECT = pygame.Rect(UPCOMING_ASSIGN1_RECT.left, UPCOMING_ASSIGN1_RECT.bottom + CARD_SPACING, CALENDAR_WIDTH, CALENDAR_HEIGHT)

QL_WIDTH = 250
QUICK_LINKS_RECT = pygame.Rect(SCREEN_WIDTH - DASHBOARD_PADDING - QL_WIDTH, TOP_ROW_Y, QL_WIDTH, CARD_HEIGHT_SHORT)

# MESSAGES_RECT must fill the remaining height now that the input box is removed
MESSAGES_RECT = pygame.Rect(QUICK_LINKS_RECT.left, QUICK_LINKS_RECT.bottom + CARD_SPACING, QL_WIDTH, CARD_HEIGHT_TALL - CARD_HEIGHT_SHORT - CARD_SPACING)


# --- Main Loop ---
running = True
while running:
    mouse_x, mouse_y = pygame.mouse.get_pos()
    clicked = False
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                clicked = True
                
                # Check header nav clicks (for future interaction)
                for item in header_nav_items_rects:
                    if item['rect'].collidepoint(mouse_x, mouse_y):
                        print(f"Clicked header: {item['text']}")
                
                # Header login button and dropdown logic
                if login_button_header_rect.collidepoint(mouse_x, mouse_y):
                    dropdown_open = not dropdown_open
                elif dropdown_open: 
                    dropdown_rect_for_click = pygame.Rect(DROPDOWN_MENU_X, DROPDOWN_MENU_Y, DROPDOWN_MENU_WIDTH, DROPDOWN_MENU_HEIGHT)
                    if not dropdown_rect_for_click.collidepoint(mouse_x, mouse_y):
                        dropdown_open = False
                    else: 
                        for i, item in enumerate(dropdown_items):
                            item_rect = pygame.Rect(DROPDOWN_MENU_X, DROPDOWN_MENU_Y + 5 + i * DROPDOWN_ITEM_HEIGHT, DROPDOWN_MENU_WIDTH, DROPDOWN_ITEM_HEIGHT)
                            if item_rect.collidepoint(mouse_x, mouse_y):
                                item['action']()
                                dropdown_open = False 


    # --- Drawing ---
    screen.fill(LIGHT_GREY_BG) 

    # --- Draw Header ---
    pygame.draw.rect(screen, DARK_NAVY, (0, 0, SCREEN_WIDTH, HEADER_HEIGHT))
    
    draw_text(screen, LOGO_TEXT, HEADER_LOGO_FONT, WHITE, LOGO_X, LOGO_Y, align="left")
    
    for item in header_nav_items_rects:
        text_color = TEXT_LIGHT 
        if item['text'] == "Dashboard": 
            text_color = WHITE
            pygame.draw.rect(screen, PURPLE_ACCENT_HEADER_NAV, item['rect'], border_radius=5) 
        elif item['rect'].collidepoint(mouse_x, mouse_y): 
            text_color = WHITE
        
        draw_text(screen, item['text'], HEADER_NAV_FONT, text_color, item['rect'].centerx, item['rect'].centery)

    # Header icons 
    pygame.draw.circle(screen, ACCENT_YELLOW, (profile_icon_x + HEADER_PROFILE_RADIUS, HEADER_ICON_Y), HEADER_PROFILE_RADIUS, 0)
    draw_text(screen, "👤", HEADER_NAV_FONT, DARK_NAVY, profile_icon_x + HEADER_PROFILE_RADIUS, HEADER_ICON_Y)
    
    # Login button
    draw_button(screen, login_button_header_rect, "LOG IN", HEADER_NAV_FONT, WHITE, LOGIN_BTN_BG, LOGIN_BTN_HOVER, (mouse_x, mouse_y), border_radius=10)
    
    # Dropdown arrow for Login
    arrow_points = [
        (login_button_header_rect.right - 25, login_button_header_rect.centery + 5),
        (login_button_header_rect.right - 15, login_button_header_rect.centery + 5),
        (login_button_header_rect.right - 20, login_button_header_rect.centery - 5)
    ]
    if dropdown_open:
        arrow_points = [ 
            (login_button_header_rect.right - 25, login_button_header_rect.centery - 5),
            (login_button_header_rect.right - 15, login_button_header_rect.centery - 5),
            (login_button_header_rect.right - 20, login_button_header_rect.centery + 5)
        ]
    pygame.draw.polygon(screen, WHITE, arrow_points)

    # Draw dropdown menu if open
    if dropdown_open:
        pygame.draw.rect(screen, DROPDOWN_BG, dropdown_menu_rect, border_radius=5)
        for i, item in enumerate(dropdown_items):
            item_rect = pygame.Rect(DROPDOWN_MENU_X, DROPDOWN_MENU_Y + 5 + i * DROPDOWN_ITEM_HEIGHT, DROPDOWN_MENU_WIDTH, DROPDOWN_ITEM_HEIGHT)
            item_color = DROPDOWN_BG
            if item_rect.collidepoint(mouse_x, mouse_y):
                item_color = LOGIN_BTN_HOVER
            pygame.draw.rect(screen, item_color, item_rect, border_radius=5)
            draw_text(screen, item['text'], DROPDOWN_FONT, WHITE, item_rect.left + 10, item_rect.centery, align="left")


    # --- Draw Dashboard Cards ---

    # 1. Announcements Card
    pygame.draw.rect(screen, CARD_BG, ANNOUNCEMENTS_RECT, border_radius=10)
    draw_text(screen, "Announcements", CARD_TITLE_FONT, TEXT_DARK, ANNOUNCEMENTS_RECT.left + 15, ANNOUNCEMENTS_RECT.top + 15, align="topleft")
    draw_text(screen, "• Parent-Teacher Conference - Oct 26", CARD_TEXT_FONT, TEXT_DARK, ANNOUNCEMENTS_RECT.left + 25, ANNOUNCEMENTS_RECT.top + 50, align="topleft")
    draw_text(screen, "• School Play Auditions - Nov 20", CARD_TEXT_FONT, TEXT_DARK, ANNOUNCEMENTS_RECT.left + 25, ANNOUNCEMENTS_RECT.top + 80, align="topleft")

    # 2. Academic Progress Card
    pygame.draw.rect(screen, CARD_BG, ACADEMIC_PROG_RECT, border_radius=10)
    draw_text(screen, "Academic Progress", CARD_TITLE_FONT, TEXT_DARK, ACADEMIC_PROG_RECT.left + 15, ACADEMIC_PROG_RECT.top + 15, align="topleft")
    
    # Progress circle
    progress_center_x = ACADEMIC_PROG_RECT.centerx
    progress_center_y = ACADEMIC_PROG_RECT.top + 90
    draw_progress_circle(screen, progress_center_x, progress_center_y, 50, 75, ACCENT_YELLOW, LIGHT_GREY_BG, TEXT_DARK, PROGRESS_PERCENT_FONT)

    # 3. Upcoming Assignments Card 1
    pygame.draw.rect(screen, CARD_BG, UPCOMING_ASSIGN1_RECT, border_radius=10)
    draw_text(screen, "Upcoming Assignments", CARD_TITLE_FONT, TEXT_DARK, UPCOMING_ASSIGN1_RECT.left + 15, UPCOMING_ASSIGN1_RECT.top + 15, align="topleft")
    
    # Assignment 1
    draw_text(screen, "Math Homework - Due Oct 19", CARD_TEXT_FONT, TEXT_DARK, UPCOMING_ASSIGN1_RECT.left + 45, UPCOMING_ASSIGN1_RECT.top + 50, align="topleft")
    pygame.draw.circle(screen, ACCENT_BLUE, (UPCOMING_ASSIGN1_RECT.left + 25, UPCOMING_ASSIGN1_RECT.top + 58), 5, 0)
    
    # Assignment 2
    draw_text(screen, "School Play Audition 1", CARD_TEXT_FONT, TEXT_DARK, UPCOMING_ASSIGN1_RECT.left + 45, UPCOMING_ASSIGN1_RECT.top + 90, align="topleft")
    pygame.draw.circle(screen, ACCENT_BLUE, (UPCOMING_ASSIGN1_RECT.left + 25, UPCOMING_ASSIGN1_RECT.top + 98), 5, 0)
    
    # 4. Upcoming Assignments Card 2 (Same content for simplicity)
    pygame.draw.rect(screen, CARD_BG, UPCOMING_ASSIGN2_RECT, border_radius=10)
    draw_text(screen, "Upcoming Assignments", CARD_TITLE_FONT, TEXT_DARK, UPCOMING_ASSIGN2_RECT.left + 15, UPCOMING_ASSIGN2_RECT.top + 15, align="topleft")
    draw_text(screen, "Science Project - Due Oct 30", CARD_TEXT_FONT, TEXT_DARK, UPCOMING_ASSIGN2_RECT.left + 45, UPCOMING_ASSIGN2_RECT.top + 50, align="topleft")
    pygame.draw.circle(screen, ACCENT_BLUE, (UPCOMING_ASSIGN2_RECT.left + 25, UPCOMING_ASSIGN2_RECT.top + 58), 5, 0)
    draw_text(screen, "English Essay 30", CARD_TEXT_FONT, TEXT_DARK, UPCOMING_ASSIGN2_RECT.left + 45, UPCOMING_ASSIGN2_RECT.top + 90, align="topleft")
    pygame.draw.circle(screen, ACCENT_BLUE, (UPCOMING_ASSIGN2_RECT.left + 25, UPCOMING_ASSIGN2_RECT.top + 98), 5, 0)

    if CARD_BG == 75:
        pygame.get_init()

    # 5. Calendar Card
    pygame.draw.rect(screen, CARD_BG, CALENDAR_RECT, border_radius=10)
    
    # Use dynamic current month and year
    month_name = first_day_of_month.strftime("%B") 
    calendar_title = f"{month_name} {current_year}"
    draw_text(screen, calendar_title, CALENDAR_MONTH_FONT, TEXT_DARK, CALENDAR_RECT.left + 15, CALENDAR_RECT.top + 15, align="topleft")
    
    draw_text(screen, "<", CARD_TEXT_FONT, TEXT_MEDIUM, CALENDAR_RECT.right - 70, CALENDAR_RECT.top + 15)
    draw_text(screen, ">", CARD_TEXT_FONT, TEXT_MEDIUM, CALENDAR_RECT.right - 30, CALENDAR_RECT.top + 15)

    # Calendar grid
    cal_grid_x = CALENDAR_RECT.left + 20
    cal_grid_y = CALENDAR_RECT.top + 50
    cell_width = 38
    cell_height = 25 # Reduced height for 600px screen
    
    # Weekday headers
    for i, day_abbr in enumerate(CAL_WEEKDAYS):
        draw_text(screen, day_abbr, CALENDAR_DAY_HEADER_FONT, TEXT_MEDIUM, cal_grid_x + i * cell_width + cell_width // 2, cal_grid_y)

    # Dates
    current_col = 0
    current_row = 1 
    for date_val in CAL_DATES:
        x_center = cal_grid_x + current_col * cell_width + cell_width // 2
        y_center = cal_grid_y + current_row * cell_height + cell_height // 2
        
        date_rect = pygame.Rect(x_center - cell_width // 2, y_center - cell_height // 2, cell_width, cell_height)

        if date_val != "":
            # Check against the dynamically set CAL_TODAY
            if date_val == CAL_TODAY:
                pygame.draw.circle(screen, CALENDAR_TODAY_BG, (x_center, y_center), cell_width // 2 - 2, 0)
            
            text_color = TEXT_DARK
            if date_val == CAL_TODAY:
                text_color = DARK_NAVY
            
            draw_text(screen, str(date_val), CALENDAR_DATE_FONT, text_color, x_center, y_center)
            
            # Draw event dots (only if CAL_EVENTS is not empty, which it now is)
            if date_val in CAL_EVENTS:
                dots = CAL_EVENTS[date_val]
                dot_radius = 3
                dot_start_x = x_center - (len(dots) * dot_radius * 2 + (len(dots)-1)*2) // 2 + dot_radius 
                for i, dot_color in enumerate(dots):
                    pygame.draw.circle(screen, dot_color, (dot_start_x + i * (dot_radius*2 + 2), y_center + 12), dot_radius, 0)

        current_col += 1
        if current_col > 6:
            current_col = 0
            current_row += 1
    
    # Calendar legend
    legend_x = CALENDAR_RECT.right + 20
    legend_y = CALENDAR_RECT.top + 70
    legend_line_height = 25
    
    # NOTE: Since CAL_EVENTS is empty, the dots here only serve as placeholders for legend now. 
    # If events were added back, these would represent the colors.
    pygame.draw.circle(screen, EVENT_DOT_BLUE, (legend_x, legend_y), 5, 0)
    draw_text(screen, "Exam/Assignment", SMALL_TEXT_FONT, TEXT_DARK, legend_x + 10, legend_y, align="left")
    
    pygame.draw.circle(screen, EVENT_DOT_ORANGE, (legend_x, legend_y + legend_line_height), 5, 0)
    draw_text(screen, "Other Event", SMALL_TEXT_FONT, TEXT_DARK, legend_x + 10, legend_y + legend_line_height, align="left")
    
    pygame.draw.circle(screen, EVENT_DOT_GREEN, (legend_x, legend_y + 2*legend_line_height), 5, 0)
    draw_text(screen, "Holiday", SMALL_TEXT_FONT, TEXT_DARK, legend_x + 10, legend_y + 2*legend_line_height, align="left")


    # 6. Quick Links Card
    pygame.draw.rect(screen, CARD_BG, QUICK_LINKS_RECT, border_radius=10)
    draw_text(screen, "Quick Links", CARD_TITLE_FONT, TEXT_DARK, QUICK_LINKS_RECT.left + 15, QUICK_LINKS_RECT.top + 15, align="topleft")
    
    pygame.draw.line(screen, TEXT_LIGHT, (QUICK_LINKS_RECT.right - 25, QUICK_LINKS_RECT.top + 15), (QUICK_LINKS_RECT.right - 15, QUICK_LINKS_RECT.top + 25), 2)
    pygame.draw.line(screen, TEXT_LIGHT, (QUICK_LINKS_RECT.right - 25, QUICK_LINKS_RECT.top + 25), (QUICK_LINKS_RECT.right - 15, QUICK_LINKS_RECT.top + 15), 2)

    # Quick link items 
    ql_y_start = QUICK_LINKS_RECT.top + 50
    ql_text_x = QUICK_LINKS_RECT.left + 45
    ql_line_height = 30
    draw_text(screen, "📖 Online Library", CARD_TEXT_FONT, ACCENT_BLUE, ql_text_x, ql_y_start, align="topleft")
    draw_text(screen, "💻 Student Support", CARD_TEXT_FONT, ACCENT_BLUE, ql_text_x, ql_y_start + ql_line_height, align="topleft")
    draw_text(screen, "🍔 Cafeteria Menu", CARD_TEXT_FONT, ACCENT_BLUE, ql_text_x, ql_y_start + 2*ql_line_height, align="topleft")
    draw_text(screen, "📰 School News Blog", CARD_TEXT_FONT, ACCENT_BLUE, ql_text_x, ql_y_start + 3*ql_line_height, align="topleft")


    # 7. Messages Card (now taller since the input box is gone)
    pygame.draw.rect(screen, CARD_BG, MESSAGES_RECT, border_radius=10)
    draw_text(screen, "Messages", CARD_TITLE_FONT, TEXT_DARK, MESSAGES_RECT.left + 15, MESSAGES_RECT.top + 15, align="topleft")
    
    # Message 1
    msg_y = MESSAGES_RECT.top + 50
    pygame.draw.circle(screen, TEXT_MEDIUM, (MESSAGES_RECT.left + 25, msg_y + 10), 10, 0) 
    draw_text(screen, "Ms Davis (English)", CARD_TEXT_FONT, TEXT_DARK, MESSAGES_RECT.left + 45, msg_y, align="topleft")
    draw_text(screen, "to submit essay draft.", SMALL_TEXT_FONT, TEXT_MEDIUM, MESSAGES_RECT.left + 45, msg_y + 20, align="topleft")
    
    # Message 2
    msg_y += 50
    pygame.draw.circle(screen, TEXT_MEDIUM, (MESSAGES_RECT.left + 25, msg_y + 10), 10, 0)
    draw_text(screen, "Mr Khan (Math)", CARD_TEXT_FONT, TEXT_DARK, MESSAGES_RECT.left + 45, msg_y, align="topleft")
    draw_text(screen, "Re: Geometry assignment.", SMALL_TEXT_FONT, TEXT_MEDIUM, MESSAGES_RECT.left + 45, msg_y + 20, align="topleft")


    # The input box and send button previously here are now REMOVED as requested.


    # Update the display
    pygame.display.flip()

# Quit Pygame and exit
pygame.quit()
sys.exit()
