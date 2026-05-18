"""
Golf Card Game GUI

AUTHORS: Hunter Heffernan, Julia Masica
COURSE:  CISC 440
DATE:    04/12/2025

this file provides a graphical user interface for the Golf Card Game
it handles all visual elements, user interactions, and game state presentation

# to run the complete game with GUI you'll need to install pygame (also ensure photos are in directory):
# pip install pygame
"""

import pygame
import os
from backend import GolfGame, SUSTAINABILITY_MAP, AIPlayer, Player, GAME_RULES

class GolfGameGUI:
    """
    graphical user interface for the Golf Card Game
    
    this class handles:

    - game screens (mode selection, difficulty selection, gameplay)
    - card visualization and interactions
    - user input processing
    - game state visualization
    - AI opponent integration (display AI moves)
    """
    def __init__(self):
        pygame.init()

        # set fixed window size
        self.screen_width = 1280
        self.screen_height = 720
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Golf Card Game - Sustainability Edition")
        
        # core colors
        self.BACKGROUND = (144, 238, 144)  #lLight Green
        self.CARD_BG = (255, 255, 255)   # white
        self.CARD_BORDER = (50, 50, 50)   # dark Gray
        self.TEXT_COLOR = (50, 50, 50)    # dark Gray
        self.BUTTON_COLOR = (245, 245, 220)  # bone color
        self.BUTTON_HOVER = (220, 220, 200)  # slightly darker bone
        self.TURN_INDICATOR = (0, 100, 0)  # dark green
        self.HIGHLIGHT_COLOR = (255, 215, 0)  # gold color for highlighting
        
        # transparency colors
        self.WHITE_TRANSPARENT = (255, 255, 255, 200)  # semi-transparent white
        self.WHITE_MORE_OPAQUE = (255, 255, 255, 230)  # more opaque white
        self.WHITE_SOLID = (255, 255, 255, 255)  # solid white
        self.BLACK_TRANSPARENT = (0, 0, 0, 128)  # semi-transparent black
        self.BLACK_SOLID = (0, 0, 0)  # solid black
        
        # UI state colors
        self.PATTERN_COLOR = (200, 200, 200)  # light gray for card back patterns
        self.DISABLED_BUTTON = (200, 200, 200)  # gray for disabled buttons
        self.DISABLED_TEXT = (150, 150, 150)  # darker gray for disabled text
        
        # card dimensions - adjusted for 1280x720 (so if you change that change these)
        self.CARD_WIDTH = 100 
        self.CARD_HEIGHT = 140
        self.CARD_CORNER_RADIUS = 8  
        self.CARD_BORDER_WIDTH = 2
        
        # UI element dimensions
        self.BUTTON_CORNER_RADIUS = 10
        self.LABEL_CORNER_RADIUS = 10
        self.POPUP_CORNER_RADIUS = 20
        self.CARD_SPACING = 20  # spacing between cards in the grid
        self.GRID_VERTICAL_OFFSET = 30  # vertical spacing above grid
        
        self.card_symbol_font = pygame.font.Font(None, 24)
        self.use_simple_letters = True
        
        # fonts - adjusted sizes for 1280x720
        self.title_font = pygame.font.Font(None, 40)  
        self.card_font = pygame.font.Font(None, 20)
        self.button_font = pygame.font.Font(None, 28)  
        self.description_font = pygame.font.Font(None, 18)  
        
        # initialize game state
        self.game = None
        self.selected_card = None
        self.hovered_card = None
        self.game_started = False
        self.current_player = None
        self.drawn_card = None
        self.showing_scores = False
        self.game_mode = None
        self.ai_difficulty = None
        self.showing_rules = False
        self.took_from_discard = False
        self.game_over = False
        
        # custom images
        self.game_image = pygame.image.load('./Prob_1/GolfCardGame/ust-crest.png')  
        self.start_image = pygame.image.load('./Prob_1/GolfCardGame/ust-logo.webp')   
        
        # add confirmation popup state
        self.showing_confirmation = False
        self.confirmation_buttons = {
            'yes': pygame.Rect(0, 0, 150, 50),
            'no': pygame.Rect(0, 0, 150, 50)
        }
        
        # load card images
        self.card_images = {}
        self.load_card_images()
        
        # buttons - Centered at bottom of screen
        button_width = 150  # Reduced from 180
        button_height = 40  # Reduced from 50
        button_spacing = 15  # Reduced from 20
        total_buttons_width = (button_width * 5) + (button_spacing * 4)  # Reduced for 5 buttons
        start_x = (self.screen_width - total_buttons_width) // 2
        start_y = self.screen_height - 80
        
        self.buttons = {
            'draw': pygame.Rect(start_x, start_y, button_width, button_height),
            'discard': pygame.Rect(start_x + button_width + button_spacing, start_y, button_width, button_height),
            'take_discard': pygame.Rect(start_x + (button_width + button_spacing) * 2, start_y, button_width, button_height),
            'rules': pygame.Rect(start_x + (button_width + button_spacing) * 3, start_y, button_width, button_height),
            'quit': pygame.Rect(start_x + (button_width + button_spacing) * 4, start_y, button_width, button_height)
        }
        
        # Mode selection buttons - Centered
        mode_button_width = 350  # Increased from 250
        mode_button_height = 60  # Increased from 50
        mode_start_x = (self.screen_width - mode_button_width) // 2
        mode_start_y = (self.screen_height - mode_button_height * 3) // 2
        
        self.mode_buttons = {
            'pvp': pygame.Rect(mode_start_x, mode_start_y, mode_button_width, mode_button_height),
            'pve': pygame.Rect(mode_start_x, mode_start_y + mode_button_height + 20, mode_button_width, mode_button_height),
            'rules': pygame.Rect(mode_start_x, mode_start_y + (mode_button_height + 20) * 2, mode_button_width, mode_button_height)
        }
        
        # difficulty selection buttons
        diff_button_width = 300  
        diff_button_height = 50
        diff_start_x = (self.screen_width - diff_button_width) // 2
        diff_start_y = (self.screen_height - diff_button_height * 4) // 2
        
        self.difficulty_buttons = {
            'easy': pygame.Rect(diff_start_x, diff_start_y, diff_button_width, diff_button_height),
            'medium': pygame.Rect(diff_start_x, diff_start_y + diff_button_height + 15, diff_button_width, diff_button_height),
            'hard': pygame.Rect(diff_start_x, diff_start_y + (diff_button_height + 15) * 2, diff_button_width, diff_button_height)
        }

    def load_card_images(self):
        """
        create card images for each theme
        """
        for value in SUSTAINABILITY_MAP.keys():
            if value == 'Joker':
                self.card_images[value] = self.create_card_image(value, 'Joker')
            else:
                # create images for each suit
                for suit in ['Hearts', 'Diamonds', 'Clubs', 'Spades']:
                    key = f"{value}_{suit}"
                    self.card_images[key] = self.create_card_image(value, suit)
    
    def draw_rounded_rect(self, surface, color, rect, radius):
        """
        draw a rounded rectangle
        """
        pygame.draw.rect(surface, color, rect, border_radius=radius)
    
    def create_card_image(self, value, suit):
        """
        create a more visually appealing card
        """
        card = pygame.Surface((self.CARD_WIDTH, self.CARD_HEIGHT), pygame.SRCALPHA)
        
        # draw card background with rounded corners
        self.draw_rounded_rect(card, self.CARD_BG, (0, 0, self.CARD_WIDTH, self.CARD_HEIGHT), self.CARD_CORNER_RADIUS)
        
        # draw card border
        pygame.draw.rect(card, self.CARD_BORDER, (0, 0, self.CARD_WIDTH, self.CARD_HEIGHT), 
                        self.CARD_BORDER_WIDTH, border_radius=self.CARD_CORNER_RADIUS)
        
        # add theme text
        theme = SUSTAINABILITY_MAP[value]['theme']
        card_value = str(SUSTAINABILITY_MAP[value]['value'])
        
        # create value text for corners
        value_font = pygame.font.Font(None, 36)  # larger font for corner values
        value_text = value_font.render(card_value, True, self.TEXT_COLOR)
        
        # draw value in top-left corner
        card.blit(value_text, (10, 10))
        
        # draw value in bottom-right corner (rotated 180 degrees)
        rotated_value = pygame.transform.rotate(value_text, 180)
        card.blit(rotated_value, (self.CARD_WIDTH - rotated_value.get_width() - 10, 
                                self.CARD_HEIGHT - rotated_value.get_height() - 10))
        
        # split theme into words and render each on a new line
        theme_words = theme.split()
        theme_surfaces = []
        max_width = 0
        for word in theme_words:
            word_surface = self.card_font.render(word, True, self.TEXT_COLOR)
            theme_surfaces.append(word_surface)
            max_width = max(max_width, word_surface.get_width())
        
        # center the theme words vertically and horizontally
        total_height = len(theme_surfaces) * (self.card_font.get_height() + 2)  # 2 pixels spacing between lines
        start_y = (self.CARD_HEIGHT - total_height) / 2
        
        for i, word_surface in enumerate(theme_surfaces):
            word_rect = word_surface.get_rect(center=(self.CARD_WIDTH/2, start_y + i * (self.card_font.get_height() + 2)))
            card.blit(word_surface, word_rect)
        
        # add suit symbols to corners only for non-Joker cards
        if value != 'Joker':
            suit_symbols = {
                'Hearts': 'H',
                'Diamonds': 'D',
                'Clubs': 'C',
                'Spades': 'S'
            }
            
            suit_text = self.card_symbol_font.render(suit_symbols[suit], True, 
                                                   (255, 0, 0) if suit in ['Hearts', 'Diamonds'] else self.TEXT_COLOR)
            card.blit(suit_text, (self.CARD_WIDTH - suit_text.get_width() - 10, 10))
            
            # draw suit in bottom-left corner (rotated 180 degrees)
            rotated_suit = pygame.transform.rotate(suit_text, 180)
            card.blit(rotated_suit, (10, self.CARD_HEIGHT - rotated_suit.get_height() - 10))
        
        return card
    
    def draw_card(self, card, x, y, face_up=True, selected=False, highlighted=False):
        """
        draw a card and back
        """
        # draw card back first (for face-down cards or empty spaces)
        if card is None or not face_up:

            # create a surface for the card back
            card_surface = pygame.Surface((self.CARD_WIDTH, self.CARD_HEIGHT), pygame.SRCALPHA)
            
            # draw card background with rounded corners
            self.draw_rounded_rect(card_surface, self.CARD_BG, 
                                 (0, 0, self.CARD_WIDTH, self.CARD_HEIGHT), 
                                 self.CARD_CORNER_RADIUS)
            
            # draw pattern on card back
            pattern_color = self.PATTERN_COLOR
            
            # draw diagonal lines
            for i in range(0, self.CARD_WIDTH + self.CARD_HEIGHT, 20):
                start_pos = (max(0, i - self.CARD_HEIGHT), min(i, self.CARD_HEIGHT))
                end_pos = (min(i, self.CARD_WIDTH), max(0, i - self.CARD_WIDTH))
                pygame.draw.line(card_surface, pattern_color, start_pos, end_pos, 2)
            
            # draw decorative circles
            for i in range(0, self.CARD_WIDTH, 30):
                for j in range(0, self.CARD_HEIGHT, 30):
                    pygame.draw.circle(card_surface, pattern_color, 
                                    (i, j), 3)
            
            # draw card border
            pygame.draw.rect(card_surface, self.CARD_BORDER, 
                           (0, 0, self.CARD_WIDTH, self.CARD_HEIGHT), 
                           self.CARD_BORDER_WIDTH, 
                           border_radius=self.CARD_CORNER_RADIUS)
            
            # blit the card surface onto the screen
            self.screen.blit(card_surface, (x, y))
            
        elif face_up:
            # draw face-up card using pre-rendered image | none implemented atm
            if card.value == 'Joker':
                image_key = 'Joker'
            else:
                image_key = f"{card.value}_{card.suit}"
            self.screen.blit(self.card_images[image_key], (x, y))
        
        # if card is highlighted (hovered while having a drawn card), draw a highlight border
        if highlighted:
            highlight_color = self.HIGHLIGHT_COLOR
            highlight_width = 3
            highlight_rect = pygame.Rect(x - 2, y - 2, 
                                      self.CARD_WIDTH + 4, 
                                      self.CARD_HEIGHT + 4)
            pygame.draw.rect(self.screen, highlight_color, highlight_rect, 
                           highlight_width, border_radius=self.CARD_CORNER_RADIUS + 2)
            
            # only show "Replace with" text when the player has a drawn card
            # but never show descriptions of face-down cards
            if self.drawn_card:
                replace_text = self.description_font.render("Replace", True, self.TEXT_COLOR)
                self.screen.blit(replace_text, (x + (self.CARD_WIDTH - replace_text.get_width()) // 2, y + self.CARD_HEIGHT + 10))

    def draw_button(self, rect, text, hover=False):
        """
        draw a button
        """

        # disable button visually during AI's turn
        if isinstance(self.current_player, AIPlayer):
            color = self.DISABLED_BUTTON  # gray out buttons
            text_color = self.DISABLED_TEXT
        else:
            color = self.BUTTON_HOVER if hover else self.BUTTON_COLOR
            text_color = self.TEXT_COLOR
            
        self.draw_rounded_rect(self.screen, color, rect, self.BUTTON_CORNER_RADIUS)
        pygame.draw.rect(self.screen, self.CARD_BORDER, rect, 2, border_radius=self.BUTTON_CORNER_RADIUS)
        
        text_surface = self.button_font.render(text, True, text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)
    
    def draw_grid(self, player, start_x, start_y, is_current_player=False):
        """
        draw the card grid
        """
        # draw player name with background - using WHITE_TRANSPARENT for consistency
        name_bg = pygame.Surface((300, 50), pygame.SRCALPHA)
        self.draw_rounded_rect(name_bg, self.WHITE_TRANSPARENT, 
                             (0, 0, 300, 50), self.LABEL_CORNER_RADIUS)
        self.screen.blit(name_bg, (start_x, start_y - 50))
        
        text = self.title_font.render(f"{player.user_name}'s Cards", True, self.TEXT_COLOR)
        text_rect = text.get_rect(center=(start_x + 150, start_y - 25))
        self.screen.blit(text, text_rect)
        
        # draw the grid with increased spacing from title
        card_spacing = self.CARD_SPACING
        grid_width = (self.CARD_WIDTH * 3) + (card_spacing * 2)  # Width of 3 cards with 2 spaces
        
        # don't adjust visual position of cards, only hitboxes are shifted in handle_click/handle_hover
        grid_start_x = start_x + (300 - grid_width) // 2
        
        # add vertical spacing between title and grid - MUST match the value used in handle_click/handle_hover
        grid_start_y = start_y + self.GRID_VERTICAL_OFFSET
        
        for i, row in enumerate(player.grid):
            for j, card in enumerate(row):
                x = grid_start_x + j * (self.CARD_WIDTH + card_spacing)
                y = grid_start_y + i * (self.CARD_HEIGHT + card_spacing)
                face_up = (i, j) in player.seen_cards
                selected = self.selected_card == (i, j)
                
                # check if this card is being hovered over
                highlighted = False
                if self.hovered_card:
                    hover_i, hover_j, hover_player_idx = self.hovered_card
                    player_idx = self.game.players.index(player)
                    highlighted = (i == hover_i and j == hover_j and player_idx == hover_player_idx)
                
                self.draw_card(card, x, y, face_up, selected, highlighted)

    def draw_turn_indicator(self):
        """
        draw the current player's turn indicator
        """
        if not self.game_started or not self.game or not self.current_player:
            return
            
        # position above the drawn card
        x = self.screen_width // 2
        y = self.screen_height // 2 - 350  # position above drawn card
        
        # draw background
        turn_bg = pygame.Surface((300, 50), pygame.SRCALPHA)
        self.draw_rounded_rect(turn_bg, self.WHITE_TRANSPARENT,
                             (0, 0, 300, 50), self.LABEL_CORNER_RADIUS)
        self.screen.blit(turn_bg, (x - 150, y))
        
        # draw turn text with dark green color
        turn_text = self.title_font.render(f"{self.current_player.user_name}'s Turn", True, self.TURN_INDICATOR)
        turn_rect = turn_text.get_rect(center=(x, y + 25))
        self.screen.blit(turn_text, turn_rect)
        
        # if it's AI's turn, handle its move immediately
        if isinstance(self.current_player, AIPlayer):

            # let the AI make its move using its own logic
            move_result = self.current_player.make_move(self.game)
            
            # check if all cards are face up after AI's move
            if len(self.current_player.seen_cards) == 9:
                self.game_over = True

                # reveal all cards for the other player
                other_player = self.game.players[1 - self.game.players.index(self.current_player)]
                for i in range(3):
                    for j in range(3):
                        other_player.seen_cards.add((i, j))
                self.showing_scores = True
            
            # clear drawn card state
            self.drawn_card = None
            
            # switch to human player after AI's turn
            self.switch_player()

    def draw_deck(self):
        """
        draw the deck visualization
        """
        # position between the two grids
        x = self.screen_width // 2 - 50  # moved closer to center
        y = self.screen_height // 2 - 150  # position above discard pile
        
        # draw label with background
        label_bg = pygame.Surface((100, 30), pygame.SRCALPHA)
        self.draw_rounded_rect(label_bg, self.WHITE_TRANSPARENT, 
                             (0, 0, 100, 30), self.LABEL_CORNER_RADIUS)
        self.screen.blit(label_bg, (x - 50, y - 30))
        
        text = self.card_font.render("Deck", True, self.TEXT_COLOR)
        text_rect = text.get_rect(center=(x, y - 15))
        self.screen.blit(text, text_rect)
        
        # draw a face-down card to represent the deck
        card_x = x - (self.CARD_WIDTH // 2)
        self.draw_card(None, card_x, y + 20, False)

    def draw_drawn_card(self):
        """
        draw the drawn card with improved positioning
        """
        # position between the two grids
        x = self.screen_width // 2 - 150  # moved to be symmetrical with discard pile
        y = self.screen_height // 2  # center vertically
        
        # draw label with background
        label_bg = pygame.Surface((120, 40), pygame.SRCALPHA)
        self.draw_rounded_rect(label_bg, self.WHITE_TRANSPARENT,
                             (0, 0, 120, 40), self.POPUP_CORNER_RADIUS)
        self.screen.blit(label_bg, (x - 60, y - 40))
        
        # draw text with proper spacing using button font
        text = self.button_font.render("Drawn", True, self.TEXT_COLOR)
        text_rect = text.get_rect(center=(x, y - 20))
        self.screen.blit(text, text_rect)
        
        # draw the card or placeholder
        card_x = x - (self.CARD_WIDTH // 2)
        card_y = y + 20
        
        # check if mouse is hovering over the drawn card
        mouse_pos = pygame.mouse.get_pos()
        card_rect = pygame.Rect(card_x, card_y, self.CARD_WIDTH, self.CARD_HEIGHT)
        is_hovering = card_rect.collidepoint(mouse_pos)
        
        if self.drawn_card:
            # draw with highlight if being hovered
            self.draw_card(self.drawn_card, card_x, card_y, True, False, is_hovering)
            
            # show description if hovering
            if is_hovering:
                self.draw_card_description(self.drawn_card, card_x, card_y, True)
        else:
            # draw placeholder card back
            self.draw_card(None, card_x, card_y, False)
    
    def draw_card_description(self, card, x, y, face_up):
        """
        draw card description with word wrapping for better readability
        """
        if card and face_up:
            # get the description text
            description = SUSTAINABILITY_MAP[card.value]['description']
            
            # create a slightly larger background with padding
            padding = 15
            max_width = min(400, self.screen_width - x - 30)  # limit width to avoid going off-screen
            
            # split description into words and then build lines that fit within max_width
            words = description.split()
            lines = []
            current_line = []
            current_width = 0
            
            for word in words:
                # test width with this word added
                test_line = current_line + [word]
                test_text = self.description_font.render(' '.join(test_line), True, self.TEXT_COLOR)
                test_width = test_text.get_width()
                
                if test_width <= max_width:
                    # word fits, add it to current line
                    current_line = test_line
                    current_width = test_width
                else:
                    # word doesn't fit, store current line and start a new one
                    if current_line:  # avoid empty lines
                        lines.append(' '.join(current_line))
                    current_line = [word]
                    current_width = self.description_font.render(word, True, self.TEXT_COLOR).get_width()
            
            # add the last line if it's not empty
            if current_line:
                lines.append(' '.join(current_line))
            
            # calculate background size based on text lines
            line_height = self.description_font.get_height() + 2
            bg_width = max_width + padding * 2
            bg_height = (len(lines) * line_height) + padding * 2
            
            # position the background so it doesn't go off-screen on the right
            bg_x = min(x, self.screen_width - bg_width - 5)
            bg_y = y + self.CARD_HEIGHT + 5
            
            # draw semi-transparent background with rounded corners
            bg_rect = (bg_x, bg_y, bg_width, bg_height)
            self.draw_rounded_rect(self.screen, self.WHITE_MORE_OPAQUE, bg_rect, self.POPUP_CORNER_RADIUS)
            
            # draw text lines
            for i, line in enumerate(lines):
                text = self.description_font.render(line, True, self.TEXT_COLOR)
                self.screen.blit(text, (bg_x + padding, bg_y + padding + i * line_height))
    
    def draw_rules(self):
        """
        draw the rules screen
        """
        if not self.showing_rules:
            return
            
        # create semi-transparent background overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill(self.BLACK_TRANSPARENT)
        self.screen.blit(overlay, (0, 0))
        
        # create rules background
        rules_width = 800
        rules_height = 600
        rules_x = (self.screen_width - rules_width) // 2
        rules_y = (self.screen_height - rules_height) // 2
        
        rules_bg = pygame.Surface((rules_width, rules_height), pygame.SRCALPHA)
        self.draw_rounded_rect(rules_bg, self.WHITE_SOLID, 
                             (0, 0, rules_width, rules_height), self.POPUP_CORNER_RADIUS)
        self.screen.blit(rules_bg, (rules_x, rules_y))
        
        # rules text
        rules_font = pygame.font.Font(None, 24)
        
        # draw rules text
        y_offset = rules_y + 20
        for line in GAME_RULES:
            text = rules_font.render(line, True, self.TEXT_COLOR)
            self.screen.blit(text, (rules_x + 20, y_offset))
            y_offset += 25 
        
        # draw close button
        close_button = pygame.Rect(rules_x + rules_width - 100, rules_y + rules_height - 50, 80, 40)
        self.draw_button(close_button, "Close", close_button.collidepoint(pygame.mouse.get_pos()))
        
        return close_button

    def draw_mode_selection(self):
        """
        draw the game mode selection screen with improved styling
        """
        self.screen.fill(self.BACKGROUND)
        
        # draw title with background
        title_bg = pygame.Surface((400, 80), pygame.SRCALPHA)
        self.draw_rounded_rect(title_bg, self.WHITE_TRANSPARENT,
                             (0, 0, 400, 80), self.POPUP_CORNER_RADIUS)
        title_x = (self.screen_width - 400) // 2 
        self.screen.blit(title_bg, (title_x, 120))
        
        title = self.title_font.render("Select Game Mode", True, self.TEXT_COLOR)
        title_rect = title.get_rect(center=(self.screen_width // 2, 160))
        self.screen.blit(title, title_rect)
        
        # draw mode buttons with improved styling
        for name, rect in self.mode_buttons.items():
            hover = rect.collidepoint(pygame.mouse.get_pos())
            button_text = {
                'pvp': "Player vs Player",
                'pve': "Player vs AI",
                'rules': "Rules"
            }[name]
            self.draw_button(rect, button_text, hover)
        
        # draw custom image at bottom left if loaded
        if self.start_image:
            # scale the image to a larger size
            target_width = 500
            aspect_ratio = self.start_image.get_height() / self.start_image.get_width()
            target_height = int(target_width * aspect_ratio)
            
            # scale the image
            scaled_image = pygame.transform.scale(self.start_image, (target_width, target_height))
            
            # position in bottom left corner
            img_rect = scaled_image.get_rect(bottomleft=(20, self.screen_height - 20))
            
            # draw the image
            self.screen.blit(scaled_image, img_rect)

    def draw_difficulty_selection(self):
        """
        draw the difficulty selection screen
        """
        self.screen.fill(self.BACKGROUND)
        
        # draw title with background
        title_bg = pygame.Surface((400, 80), pygame.SRCALPHA) 
        self.draw_rounded_rect(title_bg, self.WHITE_TRANSPARENT,
                             (0, 0, 400, 80), self.POPUP_CORNER_RADIUS)
        title_x = (self.screen_width - 400) // 2  
        self.screen.blit(title_bg, (title_x, 120))
        
        title = self.title_font.render("Select AI Difficulty", True, self.TEXT_COLOR)
        title_rect = title.get_rect(center=(self.screen_width // 2, 160))
        self.screen.blit(title, title_rect)
        
        # draw difficulty buttons
        for name, rect in self.difficulty_buttons.items():
            hover = rect.collidepoint(pygame.mouse.get_pos())
            self.draw_button(rect, name.capitalize(), hover)
            
        # draw "Click to Start" text
        if self.ai_difficulty:

            # draw background for the text
            text_bg = pygame.Surface((350, 50), pygame.SRCALPHA) 
            self.draw_rounded_rect(text_bg, self.WHITE_TRANSPARENT, 
                                 (0, 0, 350, 50), self.POPUP_CORNER_RADIUS)
            text_x = (self.screen_width - 350) // 2 
            text_y = self.screen_height - 120
            self.screen.blit(text_bg, (text_x, text_y))
            
            # draw the text
            click_text = self.title_font.render("Click anywhere to start", True, self.TEXT_COLOR)
            click_rect = click_text.get_rect(center=(self.screen_width // 2, text_y + 25))
            self.screen.blit(click_text, click_rect)
        
        # draw custom image at bottom left if loaded
        if self.start_image:

            # scale the image to a larger size
            target_width = 500
            aspect_ratio = self.start_image.get_height() / self.start_image.get_width()
            target_height = int(target_width * aspect_ratio)
            
            # scale the image
            scaled_image = pygame.transform.scale(self.start_image, (target_width, target_height))
            
            # position in bottom left corner
            img_rect = scaled_image.get_rect(bottomleft=(20, self.screen_height - 20))
            
            # draw the image
            self.screen.blit(scaled_image, img_rect)

    def draw_scores(self):
        """
        draw the final scores screen showing player scores and the winner
        
        returns: 'mode' if the user clicks "Back to Menu", none otherwise
        """
        if not self.showing_scores:
            return
            
        # create semi-transparent background overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill(self.BLACK_TRANSPARENT)
        self.screen.blit(overlay, (0, 0))
        
        # create scores background
        scores_width = 650
        scores_height = 600
        scores_x = (self.screen_width - scores_width) // 2
        scores_y = (self.screen_height - scores_height) // 2
        
        scores_bg = pygame.Surface((scores_width, scores_height), pygame.SRCALPHA)
        self.draw_rounded_rect(scores_bg, self.WHITE_SOLID, 
                             (0, 0, scores_width, scores_height), self.POPUP_CORNER_RADIUS)
        self.screen.blit(scores_bg, (scores_x, scores_y))
        
        # draw title
        title_font = pygame.font.Font(None, 72)
        title = title_font.render("Final Scores", True, self.TEXT_COLOR)
        title_rect = title.get_rect(center=(self.screen_width // 2, scores_y + 60))
        self.screen.blit(title, title_rect)
        
        # draw each player's score
        score_font = pygame.font.Font(None, 48)
        y_offset = scores_y + 150
        for player in self.game.players:

            # calculate score using game's method
            score = self.game.calculate_player_score(player)
            
            # draw player name and score
            text = score_font.render(f"{player.user_name}: {score} points", True, self.TEXT_COLOR)
            text_rect = text.get_rect(center=(self.screen_width // 2, y_offset))
            self.screen.blit(text, text_rect)
            y_offset += 80
        
        # find winner and draw winner announcement
        winner = self.game.get_winner()
        winner_font = pygame.font.Font(None, 60)
        winner_text = winner_font.render(f"Winner: {winner.user_name} with {self.game.calculate_player_score(winner)} points!", 
                                       True, self.TEXT_COLOR)
        winner_rect = winner_text.get_rect(center=(self.screen_width // 2, y_offset + 40))
        self.screen.blit(winner_text, winner_rect)
        
        # draw buttons
        button_width = 300
        button_height = 60
        button_spacing = 20
        
        # play Again button
        play_again_x = self.screen_width // 2 - button_width - button_spacing // 2
        play_again_y = scores_y + scores_height - 100
        play_again_button = pygame.Rect(play_again_x, play_again_y, button_width, button_height)
        self.draw_button(play_again_button, "Play Again", play_again_button.collidepoint(pygame.mouse.get_pos()))
        
        # back to Menu button
        menu_x = self.screen_width // 2 + button_spacing // 2
        menu_y = scores_y + scores_height - 100
        menu_button = pygame.Rect(menu_x, menu_y, button_width, button_height)
        self.draw_button(menu_button, "Back to Menu", menu_button.collidepoint(pygame.mouse.get_pos()))
        
        # handle button clicks
        if pygame.mouse.get_pressed()[0]:
            if play_again_button.collidepoint(pygame.mouse.get_pos()):

                # start a new game with the same settings
                if self.game_mode == 'pvp':
                    player_names = ["Player 1", "Player 2"]
                    self.game = GolfGame(player_names, "pvp")
                else:
                    player_names = ["Player"]
                    self.game = GolfGame(player_names, "pve", self.ai_difficulty)
                
                self.game.setup_game()
                self.game_started = True
                self.current_player = self.game.players[0]
                self.selected_card = None
                self.hovered_card = None
                self.drawn_card = None
                self.showing_scores = False
                self.game_over = False
                return
            elif menu_button.collidepoint(pygame.mouse.get_pos()):

                # reset all game state
                self.game = None
                self.game_started = False
                self.current_player = None
                self.selected_card = None
                self.hovered_card = None
                self.drawn_card = None
                self.showing_scores = False
                self.game_mode = None
                self.ai_difficulty = None
                self.showing_rules = False
                self.took_from_discard = False
                self.game_over = False
                return 'mode'  # return to mode selection screen

    def handle_click(self, pos):
        """
        handle mouse click events during gameplay.
        
        this method processes:
        - button clicks (draw, discard, take_discard, rules, quit)
        - card replacement when a card is drawn
        - card flipping (when a face-down card is clicked without holding a drawn card)
        - game end conditions
        
        returns: false if the game should exit, true otherwise
        """
        if not self.game_started or not self.game:
            return True
            
        # don't handle any clicks if showing final scores
        if self.showing_scores:

            # handle quit button click on final scores screen
            for name, rect in self.buttons.items():
                if rect.collidepoint(pos):
                    if name == 'quit':
                        return False  # this will close the window
            return True
            
        # check if any player has all cards face up at the start of turn
        if self.game.is_game_over():
            # reveal all cards for the other player
            other_player = self.game.players[1 - self.game.players.index(self.current_player)]
            for i in range(3):
                for j in range(3):
                    other_player.seen_cards.add((i, j))
            self.game_over = True
            self.showing_scores = True
            return True
            
        # handle confirmation popup clicks
        if self.showing_confirmation:
            for name, rect in self.confirmation_buttons.items():
                if rect.collidepoint(pos):
                    if name == 'yes':
                        self.showing_scores = True
                        self.game_over = True
                    self.showing_confirmation = False
                    return True
            return True
            
        # check button clicks - only process if it's a human player's turn
        if isinstance(self.current_player, Player) and not isinstance(self.current_player, AIPlayer):
            for name, rect in self.buttons.items():
                if rect.collidepoint(pos):
                    if name == 'draw':

                        # draw a card from the deck
                        if not self.drawn_card:  # only draw if no card is currently drawn
                            self.drawn_card = self.game.deck.deal()
                            self.took_from_discard = False  # reset the flag when drawing from deck
                            
                            # handle empty deck
                            if self.drawn_card is None:
                                if len(self.game.discard_pile) <= 1:
                                    self.showing_confirmation = True
                                    return True
                                
                                # reshuffle discard pile
                                top_discard = self.game.discard_pile.pop()
                                self.game.deck.cards = self.game.discard_pile
                                self.game.discard_pile = [top_discard]
                                self.game.deck.shuffle()
                                self.drawn_card = self.game.deck.deal()
                    elif name == 'discard':

                        # discard the currently drawn card
                        if self.drawn_card and not self.took_from_discard:  # only allow discard if not from discard pile

                            # store the card to be discarded
                            card_to_discard = self.drawn_card

                            # clear the drawn card
                            self.drawn_card = None

                            # add the card to the discard pile
                            self.game.discard_pile.append(card_to_discard)

                            # switch to next player
                            self.switch_player()
                    elif name == 'take_discard':

                        # take the top card from the discard pile
                        if not self.drawn_card and self.game.discard_pile:
                            self.drawn_card = self.game.discard_pile.pop()
                            self.took_from_discard = True  # set flag when taking from discard pile
                    elif name == 'rules':

                        # show the rules screen
                        self.showing_rules = True
                        return True
                    elif name == 'quit':

                        # exit the game
                        return False
        
        # check card clicks for replacement - only process if it's a human player's turn
        if isinstance(self.current_player, Player) and not isinstance(self.current_player, AIPlayer):

            # calculate grid position based on current player
            player_idx = self.game.players.index(self.current_player)
            
            # calculate the correct grid positions for hitboxes
            if player_idx == 0:

                # first player grid (left side) 
                grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)
                left_grid_x = 50  # standard starting position
                grid_start_x = left_grid_x + (300 - grid_width) // 2

                # apply hitbox offset (only for hitbox, not visual)
                grid_x = grid_start_x 
            else:
                # second player grid (right side)
                # calculate grid position using same logic as draw_grid
                grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)  # width of 3 cards with 2 spaces
                label_width = 300  # width of the player name label
                right_grid_x = self.screen_width - 50 - label_width
                
                # calculate the actual start position of cards (adjusted for grid centering)
                grid_x = right_grid_x + (300 - grid_width) // 2
            
            # base y position is 100 (as set in draw_grid) plus the vertical offset
            start_y = 100 + self.GRID_VERTICAL_OFFSET
            card_spacing = self.CARD_SPACING
            
            # only check the current player's grid
            for i in range(3):
                for j in range(3):
                    card_rect = pygame.Rect(
                        grid_x + j * (self.CARD_WIDTH + card_spacing),
                        start_y + i * (self.CARD_HEIGHT + card_spacing),
                        self.CARD_WIDTH,
                        self.CARD_HEIGHT
                    )
                    if card_rect.collidepoint(pos):

                        # if we have a drawn card, replace the clicked card
                        if self.drawn_card:

                            # store the old card before replacing
                            old_card = self.current_player.grid[i][j]

                            # replace the card in the grid
                            self.current_player.grid[i][j] = self.drawn_card
                            self.current_player.seen_cards.add((i, j))

                            # add the old card to the discard pile
                            self.game.discard_pile.append(old_card)

                            # clear the drawn card
                            self.drawn_card = None
                            self.took_from_discard = False  # reset the flag after replacement
                            
                            # check if all cards are face up after replacement
                            if len(self.current_player.seen_cards) == 9:
                                self.game_over = True

                                # reveal all cards for the other player
                                other_player = self.game.players[1 - player_idx]
                                for i in range(3):
                                    for j in range(3):
                                        other_player.seen_cards.add((i, j))
                                self.showing_scores = True
                            
                            # switch to next player
                            self.switch_player()

                        # if we don't have a drawn card but clicked a face-down card, flip it
                        elif (i, j) not in self.current_player.seen_cards:
                            self.current_player.seen_cards.add((i, j))
                            
                            # check if all cards are face up after flipping
                            if len(self.current_player.seen_cards) == 9:
                                self.game_over = True

                                # reveal all cards for the other player
                                other_player = self.game.players[1 - player_idx]
                                for i in range(3):
                                    for j in range(3):
                                        other_player.seen_cards.add((i, j))
                                self.showing_scores = True
                            
                            # switch to next player
                            self.switch_player()
                        return True
        
        return True
    
    def switch_player(self):
        """
        switch to the next player's turn
        """
        current_idx = self.game.players.index(self.current_player)
        next_idx = (current_idx + 1) % len(self.game.players) # again, implementation supports more than 2 players
        self.current_player = self.game.players[next_idx]
        self.selected_card = None
        self.hovered_card = None
    
    def handle_hover(self, pos):
        # only handle hover for current player's grid
        if not self.game_started or not self.game or not self.current_player:
            self.hovered_card = None
            return
            
        if not isinstance(self.current_player, AIPlayer):
            # Rrset hover state
            self.hovered_card = None
            
            # check both players' grids for hover
            for player_idx, player in enumerate(self.game.players):
                # calculate grid positions for hitboxes (must match handle_click)
                if player_idx == 0:
                    # first player grid (left side)
                    grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)
                    left_grid_x = 50  # standard starting position
                    grid_start_x = left_grid_x + (300 - grid_width) // 2

                    # apply hitbox offset (only for hitbox, not visual)
                    grid_x = grid_start_x
                else:
                    # second player grid (right side)
                    grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)  # width of 3 cards with 2 spaces
                    label_width = 300  # width of the player name label
                    right_grid_x = self.screen_width - 50 - label_width

                    # calculate the actual start position of cards (adjusted for grid centering)
                    grid_x = right_grid_x + (300 - grid_width) // 2
                
                # base y position is 100 (as set in draw_grid) plus the vertical offset
                start_y = 100 + self.GRID_VERTICAL_OFFSET
                card_spacing = self.CARD_SPACING
                
                for i in range(3):
                    for j in range(3):
                        card_rect = pygame.Rect(
                            grid_x + j * (self.CARD_WIDTH + card_spacing),
                            start_y + i * (self.CARD_HEIGHT + card_spacing),
                            self.CARD_WIDTH,
                            self.CARD_HEIGHT
                        )
                        if card_rect.collidepoint(pos):
                            # for current player: highlight any card when drawn card is active, 
                            if player == self.current_player:
                                # allow highlighting any card when drawn card is active
                                if self.drawn_card:
                                    self.hovered_card = (i, j, player_idx)
                                # otherwise only highlight/show descriptions for face-up cards
                                elif (i, j) in player.seen_cards:
                                    self.hovered_card = (i, j, player_idx)
                            # for other players: only highlight face-up cards | doesn't really matter as we are on the same machine
                            elif (i, j) in player.seen_cards:
                                self.hovered_card = (i, j, player_idx)
                            return

    def handle_mode_selection(self, pos):
        for name, rect in self.mode_buttons.items():
            if rect.collidepoint(pos):
                if name == 'rules':
                    self.showing_rules = True
                    return 'mode'  # stay on mode selection screen while showing rules
                self.game_mode = name
                if name == 'pve':
                    return 'difficulty'
                else:  # pvp mode
                    self.start_game()  # start game immediately for PvP
                    return 'start'
        return 'mode'
    
    def handle_difficulty_selection(self, pos):
        for name, rect in self.difficulty_buttons.items():
            if rect.collidepoint(pos):
                self.ai_difficulty = name
                self.start_game()  # start game immediately after selecting difficulty
                return 'start'
        return 'difficulty'
    
    def start_game(self):
        if self.game_mode == 'pvp':
            # player vs player mode
            player_names = ["Player 1", "Player 2"]
            self.game = GolfGame(player_names, "pvp")
        else:
            # player vs AI mode
            player_names = ["Player"]
            self.game = GolfGame(player_names, "pve", self.ai_difficulty)
        
        self.game.setup_game()
        self.game_started = True
        self.current_player = self.game.players[0]

    def draw_game_image(self):
        """
        draw the game image below the turn indicator
        """
        if self.game_image:
            # scale the image to a more appropriate size
            target_width = 200

            # calculate the height while maintaining aspect ratio
            aspect_ratio = self.game_image.get_height() / self.game_image.get_width()
            target_height = int(target_width * aspect_ratio)
            
            # scale the image
            scaled_image = pygame.transform.scale(self.game_image, (target_width, target_height))
            
            # draw the scaled image
            img_rect = scaled_image.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 180))  # Moved down from -200 to -180
            self.screen.blit(scaled_image, img_rect)

    def draw_discard_pile(self):
        """
        draw the discard pile with improved positioning
        """
        if self.game.discard_pile:
            # position between the two grids
            x = self.screen_width // 2 + 150  # moved further right
            y = self.screen_height // 2  # center vertically
            
            # draw label with background 
            label_bg = pygame.Surface((120, 40), pygame.SRCALPHA)
            self.draw_rounded_rect(label_bg, self.WHITE_TRANSPARENT,
                                 (0, 0, 120, 40), self.POPUP_CORNER_RADIUS)
            self.screen.blit(label_bg, (x - 60, y - 40))
            
            # draw text with proper spacing using button font
            text = self.button_font.render("Discard", True, self.TEXT_COLOR)
            text_rect = text.get_rect(center=(x, y - 20))
            self.screen.blit(text, text_rect)
            
            # draw top card of discard pile
            card_x = x - (self.CARD_WIDTH // 2)
            card_y = y + 20
            
            # check if mouse is hovering over the discard pile card
            mouse_pos = pygame.mouse.get_pos()
            card_rect = pygame.Rect(card_x, card_y, self.CARD_WIDTH, self.CARD_HEIGHT)
            is_hovering = card_rect.collidepoint(mouse_pos)
            
            # draw the top card with highlight if being hovered
            self.draw_card(self.game.discard_pile[-1], card_x, card_y, True, False, is_hovering)
            
            # show description if hovering
            if is_hovering:
                self.draw_card_description(self.game.discard_pile[-1], card_x, card_y, True)

    def run(self):
        current_screen = 'mode'
        running = True
        clock = pygame.time.Clock()
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:

                    # if rules are showing, only handle clicks on the close button
                    if self.showing_rules:
                        close_button = self.draw_rules()
                        if close_button and close_button.collidepoint(event.pos):
                            if event.button == 1:  # Left mouse button
                                self.showing_rules = False
                        continue  # skip all other click handling while rules are showing
                        
                    if current_screen == 'start' and self.game_started and isinstance(self.current_player, AIPlayer):
                        continue
                        
                    if current_screen == 'mode':
                        current_screen = self.handle_mode_selection(event.pos)
                    elif current_screen == 'difficulty':
                        current_screen = self.handle_difficulty_selection(event.pos)
                    elif current_screen == 'start':
                        if not self.game_started:
                            self.start_game()
                        if isinstance(self.current_player, Player) and not isinstance(self.current_player, AIPlayer):
                            running = self.handle_click(event.pos)
                elif event.type == pygame.MOUSEMOTION and current_screen == 'start':
                    if not (self.game_started and isinstance(self.current_player, AIPlayer)):
                        self.handle_hover(event.pos)
                    else:
                        self.hovered_card = None
            
            # draw everything
            if current_screen == 'mode':
                self.draw_mode_selection()
            elif current_screen == 'difficulty':
                self.draw_difficulty_selection()
            elif current_screen == 'start':
                self.screen.fill(self.BACKGROUND)
                
                if self.game_started:
                    # calculate grid positions for symmetry
                    grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)  # width of 3 cards with 2 spaces
                    label_width = 300  # width of the player name label
                    left_grid_x = 50  # fixed distance from left edge
                    right_grid_x = self.screen_width - 50 - label_width  # account for label width
                    
                    # draw both players' grids
                    self.draw_grid(self.game.players[0], left_grid_x, 100, self.game.players[0] == self.current_player)
                    self.draw_grid(self.game.players[1], right_grid_x, 100, self.game.players[1] == self.current_player)
                    
                    # draw turn indicator
                    self.draw_turn_indicator()
                    
                    # draw game image
                    self.draw_game_image()
                    
                    # draw center elements (drawn card and discard pile)
                    self.draw_drawn_card()
                    self.draw_discard_pile()
                    
                    # draw buttons
                    for name, rect in self.buttons.items():
                        hover = rect.collidepoint(pygame.mouse.get_pos())
                        button_text = name.replace('_', ' ').capitalize()
                        if name == 'take_discard':
                            button_text = "Take Discard"
                        self.draw_button(rect, button_text, hover)
                    
                    # draw hovered card description
                    if self.hovered_card:
                        i, j, player_idx = self.hovered_card
                        player = self.game.players[player_idx]
                        card = player.grid[i][j]
                        face_up = (i, j) in player.seen_cards
                        
                        # show description ONLY for face-up cards
                        if face_up:
                            # get the correct grid starting position
                            if player_idx == 0:
                                grid_x = left_grid_x
                            else:
                                grid_x = right_grid_x
                                
                            # calculate proper centering offset for consistency 
                            grid_width = (self.CARD_WIDTH * 3) + (self.CARD_SPACING * 2)
                            grid_start_x = grid_x + (300 - grid_width) // 2
                            
                            # position is based on the grid position, not the naked grid_x
                            x = grid_start_x + j * (self.CARD_WIDTH + self.CARD_SPACING)
                            y = 100 + self.GRID_VERTICAL_OFFSET + i * (self.CARD_HEIGHT + self.CARD_SPACING)
                            self.draw_card_description(card, x, y, face_up)
                    
                    # draw scores if showing
                    if self.showing_scores:
                        result = self.draw_scores()
                        if result == 'mode':
                            current_screen = 'mode'
                            continue
            
            # draw rules if showing (moved outside of screen-specific drawing)
            if self.showing_rules:
                close_button = self.draw_rules()
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()

if __name__ == "__main__":
    gui = GolfGameGUI()
    gui.run() 