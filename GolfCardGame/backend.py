"""
Golf Card Game Backend Logic

AUTHORS: Hunter Heffernan, Julia Masica
COURSE:  CISC 440
DATE:    04/12/2025

This file contains all core game logic for the Sustainability Golf Card Game.
It is designed to be used as a backend for a GUI or other interface.

# to run the complete game with GUI you'll need to install pygame (also ensure photos are in directory):
# pip install pygame
"""

import random
from typing import List, Tuple, Optional

"""
--- Sustainability Map: Card Value, Theme, and Description(s) ---
"""

SUSTAINABILITY_MAP = {
    'Joker': {
        'theme': "Nuclear Energy",
        'value': -5,
        'description': "Low carbon emissions but requires careful waste management. Provides reliable power without greenhouse gases."
    },
    'K': {
        'theme': "Community Garden",
        'value': 0,
        'description': "Promotes local food security, reduces emissions, builds community, and enhances biodiversity."
    },
    'A': {
        'theme': "Clean Water",
        'value': 1,
        'description': "Essential for all life. Conservation, proper treatment, and equitable access are critical for sustainable development and public health."
    },
    '2': {
        'theme': "Clean Air",
        'value': 2,
        'description': "Reducing pollution from transportation, industry, and energy production protects ecosystems and human health."
    },
    '3': {
        'theme': "Solar Panels",
        'value': 3,
        'description': "Converts sunlight directly to electricity with no emissions."
    },
    '4': {
        'theme': "Recycling",
        'value': 4,
        'description': "Reduces landfill waste, conserves raw materials and energy."
    },
    '5': {
        'theme': "Wind Power",
        'value': 5,
        'description': "Harnesses natural air movement to generate electricity."
    },
    '6': {
        'theme': "Industrial Agriculture",
        'value': 6,
        'description': "High-yield food production often relies on chemical fertilizers and pesticides. Can cause soil degradation and water pollution if run-off is not managed properly."
    },
    '7': {
        'theme': "Fossil Fuels",
        'value': 7,
        'description': "Coal, oil, and natural gas account combustion is the primary source of greenhouse gas emissions driving climate change."
    },
    '8': {
        'theme': "Carbon Emissions",
        'value': 8,
        'description': "CO2 and other greenhouse gases trap heat in the atmosphere."
    },
    '9': {
        'theme': "Landfills",
        'value': 9,
        'description': "Waste disposal sites that emit methane (greenhouse gas) and can leach toxins into groundwater."
    },
    '10': {
        'theme': "Global Warming",
        'value': 10,
        'description': "Rising global temperatures causing sea level rise, extreme weather, and ecosystem disruption."
    },
    'Q': {
        'theme': "Oil Spill",
        'value': 10,
        'description': "Petroleum release into oceans is devastating to marine life and coastal ecosystems. Taking years and even decades to recover from."
    },
    'J': {
        'theme': "Deforestation",
        'value': 10,
        'description': "Clearing of forests for agriculture, development, or resource extraction is often done is excess and causes ecosystems to crumble by removing habitats and biodiversity from an area."
    }
}


# --- game rules (for GUI) ---
GAME_RULES = [
    "Order of Play Per Round:",
    "- Draw a card from the deck or take the top card from the discard pile.",
    "- Replace one of your face-down cards with the drawn card.",
    "- Discard the replaced card to the discard pile.",
    "- The next player takes their turn.",
    "",
    "Scoring:",
    "- Each card's value is based on its sustainability impact:",
    "  - Lower values are better for the environment.",
    "  - Higher values represent more harmful practices.",
    "- Jokers are worth -5 points.",
    "",
    "Winning:",
    "- The game ends when a player reveals all 9 of their cards.",
    "- The player with the lowest score wins.",
    "",
    "Special Rules:",
    "- At the start of your turn, you can flip a face-down card instead of drawing.", 
    "- Your will end immediately after flipping a face-down card.",
    "- If you have two adjacent cards in the same column of the same value, they cancel each other out.",
    "- If the deck runs out, shuffle the discard pile (except top card) to create a new deck."
]

class Card:
    """
    represents a single playing card with a suit and value
    """
    def __init__(self, suit, value):
        self.suit = suit  # suit: Hearts, Clubs, Diamonds, Spades, or Joker
        self.value = value  # value: 'A', '2', ..., 'K', or 'Joker'
        # get sustainability info for this card
        self.card_info = SUSTAINABILITY_MAP.get(value, {
            'theme': "Unknown",
            'value': 0,
            'description': "Unknown card"
        })

    def __repr__(self):
        # for debugging: show the theme and suit
        return f"{self.card_info['theme']} ({self.suit})"
    
class Deck:
    """
    represents a deck of 54 cards (52 + 2 Jokers)
    """
    def __init__(self):
        self.cards = []
        suits = ['Hearts', 'Clubs', 'Diamonds', 'Spades']
        values = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']

        # create one card of each suit and value combination
        for suit in suits:
            for value in values:
                self.cards.append(Card(suit, value))

        # add two jokers (nuclear energy)
        self.cards.extend([Card("Joker", "Joker") for _ in range(2)])
        self.shuffle()  # shuffle deck at start

    def shuffle(self):
        """
        shuffle the deck
        """
        random.shuffle(self.cards)
    
    def deal(self):
        """
        deal one card from the deck. returns None if empty
        """
        if not self.cards:
            return None
        return self.cards.pop()  # remove and return the top card
    
class Player:
    """
    represents a player with a 3x3 grid of cards
    """
    def __init__(self, user_name):
        self.user_name = user_name
        self.grid = []  # 3x3 grid of card objects
        self.seen_cards = set()  # set of (row, col) tuples for face-up cards

    def initialize_grid(self, deck, rows=3, cols=3):
        """
        fill the player's grid with cards from the deck
        """
        self.grid = []
        for i in range(rows):
            row = []
            for j in range(cols):
                row.append(deck.deal())  # deal a card for each grid position
            self.grid.append(row)
    
    def replace_card(self, row, col, new_card):
        """
        replace a card in the grid and return the old card
        """
        old_card = self.grid[row][col]
        self.grid[row][col] = new_card
        return old_card

class AIPlayer(Player):
    """
    AI player with minimax/alpha-beta logic and difficulty settings corresponding to depth of search
    """
    def __init__(self, name, difficulty="None"): 
        super().__init__(name)
        self.difficulty = difficulty

        # set search depth based on difficulty (easy: random moves, medium: shallow, hard: deeper)
        self.depth = {"easy": None, "medium": 2, "hard": 4}[difficulty]

    def evaluate_state(self, game):
        """
        heuristic evaluation of the current game state for the AI
        """
        ai_score = game.calculate_player_score(self)

        # calculate average score of all other players (1) - but works for any number of players if multi play gets added (we prolly want a bigger screen though)
        other_scores = [game.calculate_player_score(p) for p in game.players if p != self]
        avg_opponent_score = sum(other_scores) / len(other_scores) if other_scores else 0

        # count potential matches in columns (for future moves)
        potential_matches = 0
        for j in range(3):
            # only consider face-up cards in each column
            column_values = [self.grid[i][j].value for i in range(3) if (i, j) in self.seen_cards]
            for i in range(len(column_values) - 1):
                if column_values[i] == column_values[i + 1]:
                    potential_matches += 1
        # weighted sum of factors (tune these for AI behavior, just picked what felt right lol)
        return (
            1.0 * ai_score +  # AI's own score
            0.8 * (avg_opponent_score - ai_score) +  # difference from opponents
            0.5 * (9 - len(self.seen_cards)) +  # uncertainty (unseen cards)
            -0.3 * potential_matches  # matching pairs are good (reduce score)
        )

    def minimax(self, game, depth, alpha, beta, is_maximizing):
        """
        minimax with alpha-beta pruning for AI move search;
        considers: take discard and flip moves only (drawing is handled separately)
        """
        if depth == 0 or game.is_game_over():
            return self.evaluate_state(game)

        # build the set of unknown cards (not face up, not in discard pile)
        suits = ['Hearts', 'Clubs', 'Diamonds', 'Spades']
        values = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        all_cards = [Card(suit, value) for suit in suits for value in values] + [Card("Joker", "Joker"), Card("Joker", "Joker")]
        known_cards = set()
        for player in game.players:
            for i in range(3):
                for j in range(3):
                    if (i, j) in player.seen_cards:
                        known_cards.add((player.grid[i][j].suit, player.grid[i][j].value))
                        
        for card in game.discard_pile:
            known_cards.add((card.suit, card.value))

        if self.difficulty == "hard": # if hard, add all unknown cards to known cards 
            for i in range(3):
                for j in range(3):
                    if (i, j) not in self.seen_cards:
                        known_cards.add((self.grid[i][j].suit, self.grid[i][j].value))

        if is_maximizing:
            max_eval = float('-inf')

            # take from discard pile and replace any card
            if game.discard_pile:
                discard_card = game.discard_pile[-1]
                for i in range(3):
                    for j in range(3):
                        old_card = self.grid[i][j]
                        was_seen = (i, j) in self.seen_cards
                        self.replace_card(i, j, discard_card)
                        self.seen_cards.add((i, j))
                        eval = self.minimax(game, depth - 1, alpha, beta, False)
                        self.replace_card(i, j, old_card)
                        if not was_seen:
                            self.seen_cards.remove((i, j))
                        max_eval = max(max_eval, eval)
                        alpha = max(alpha, eval)
                        if beta <= alpha:
                            break
                    if beta <= alpha:
                        break

            # flip a face-down card
            for i in range(3):
                for j in range(3):
                    if (i, j) not in self.seen_cards:
                        self.seen_cards.add((i, j))
                        eval = self.minimax(game, depth - 1, alpha, beta, False)
                        self.seen_cards.remove((i, j))
                        max_eval = max(max_eval, eval)
                        alpha = max(alpha, eval)
                        if beta <= alpha:
                            break

            return max_eval
        
        else:
            min_eval = float('inf')

            # take from discard pile and replace any card
            if game.discard_pile:
                discard_card = game.discard_pile[-1]
                for i in range(3):
                    for j in range(3):
                        old_card = self.grid[i][j]
                        was_seen = (i, j) in self.seen_cards
                        self.replace_card(i, j, discard_card)
                        self.seen_cards.add((i, j))
                        eval = self.minimax(game, depth - 1, alpha, beta, True)
                        self.replace_card(i, j, old_card)
                        if not was_seen:
                            self.seen_cards.remove((i, j))
                        min_eval = min(min_eval, eval)
                        beta = min(beta, eval)
                        if beta <= alpha:
                            break

            # flip a face-down card
            for i in range(3):
                for j in range(3):
                    if (i, j) not in self.seen_cards:
                        self.seen_cards.add((i, j))
                        eval = self.minimax(game, depth - 1, alpha, beta, True)
                        self.seen_cards.remove((i, j))
                        min_eval = min(min_eval, eval)
                        beta = min(beta, eval)
                        if beta <= alpha:
                            break

            return min_eval

    def find_best_move(self, game):
        """
        find the best move for the AI using minimax without simulating specific draws
        """
        best_score = float('inf')
        best_move = None
        
        # add known cards (face-up cards from all players)
        known_cards = set()
        for player in game.players:
            for i in range(3):
                for j in range(3):
                    if (i, j) in player.seen_cards:
                        known_cards.add((player.grid[i][j].suit, player.grid[i][j].value))

        # add discard pile cards
        for card in game.discard_pile:
            known_cards.add((card.suit, card.value))

        # only hard difficulty knows its face-down cards
        if self.difficulty == "hard":
            for i in range(3):
                for j in range(3):
                    if (i, j) not in self.seen_cards:
                        known_cards.add((self.grid[i][j].suit, self.grid[i][j].value))

        # take from discard pile and replace any card
        if game.discard_pile:
            discard_card = game.discard_pile[-1]
            for i in range(3):
                for j in range(3):
                    old_card = self.grid[i][j]
                    was_seen = (i, j) in self.seen_cards
                    self.replace_card(i, j, discard_card)
                    self.seen_cards.add((i, j))
                    score = self.minimax(game, self.depth - 1, float('-inf'), float('inf'), True)
                    self.replace_card(i, j, old_card)
                    if not was_seen:
                        self.seen_cards.remove((i, j))
                    if score < best_score:
                        best_score = score
                        best_move = ('discard', i, j, discard_card)

        # flip a face-down card
        for i in range(3):
            for j in range(3):
                if (i, j) not in self.seen_cards:
                    self.seen_cards.add((i, j))
                    score = self.minimax(game, self.depth - 1, float('-inf'), float('inf'), True)
                    self.seen_cards.remove((i, j))
                    if score < best_score:
                        best_score = score
                        best_move = ('flip', i, j, None)

        # for both medium and hard difficulties, evaluate if drawing is generally beneficial
        # but don't simulate specific cards (used to do this, but there was a disconnect between the AI's evaluation and actual performance)
        current_avg_value = 0
        count = 0
        
        # calculate average value of face-up cards
        for i in range(3):
            for j in range(3):
                if (i, j) in self.seen_cards:
                    current_avg_value += self.grid[i][j].card_info['value']
                    count += 1
        
        if count > 0:
            current_avg_value /= count
        
        # more sophisticated for hard difficulty - consider additional factors
        if self.difficulty == "hard":
            
            # consider how many cards are left in deck, discard pile value, etc.
            deck_cards_left = len(game.deck.cards)
            
            # if we have high-value cards or few cards left to flip, drawing is more attractive
            draw_score = current_avg_value - (9 - len(self.seen_cards))/3
            
            # adjust based on game progression
            if deck_cards_left < 10:  # late game
                draw_score -= 1       # more conservative about drawing late
            
            if draw_score > 2 and best_score > draw_score:  # lower threshold to make drawing more likely
                best_move = ('draw', None, None, None)
        
        # simpler for medium difficulty
        elif self.difficulty == "medium":

            # if average card value is high, drawing is potentially good
            if current_avg_value > 3 and (best_score > current_avg_value - 2):
                best_move = ('draw', None, None, None)
        
        return best_move

    def make_move(self, game):
        """
        make a move based on the AI's difficulty level
        """
        if self.difficulty == "easy":
            return self.make_random_move(game)
        
        best_move = self.find_best_move(game)
        if best_move is None:
            return None
        source, row, col, card = best_move

        if source == 'discard':
            if game.discard_pile:
                discard_card = game.discard_pile.pop()
                old_card = self.replace_card(row, col, discard_card)
                self.seen_cards.add((row, col))
                game.discard_pile.append(old_card)
                return ('discard', row, col, discard_card)
            
        elif source == 'flip':
            self.seen_cards.add((row, col))
            return ('flip', row, col, None)
        
        elif source == 'draw':

            # draw a card and make a decision based on its value
            drawn_card = game.deck.deal()
            
            # handle empty deck by reshuffling discard pile
            if drawn_card is None and len(game.discard_pile) > 1:

                # keep top discard card
                top_discard = game.discard_pile.pop()

                # use the rest of discard pile as the new deck
                game.deck.cards = game.discard_pile.copy()

                # reset discard pile with just the top card
                game.discard_pile = [top_discard]

                # shuffle the new deck
                game.deck.shuffle()

                # draw a card from the reshuffled deck
                drawn_card = game.deck.deal()
            
            if drawn_card:
                drawn_value = drawn_card.card_info['value']
                
                # find worst card to potentially replace
                worst_pos = None
                worst_value = -1
                
                # for hard difficulty, consider all cards
                if self.difficulty == "hard":
                    for i in range(3):
                        for j in range(3):

                            # hard can evaluate all cards because it knows face-down values
                            card_value = self.grid[i][j].card_info['value']
                            if card_value > worst_value:
                                worst_value = card_value
                                worst_pos = (i, j)
                else:

                    # medium only considers face-up cards
                    for i in range(3):
                        for j in range(3):
                            if (i, j) in self.seen_cards:
                                card_value = self.grid[i][j].card_info['value']
                                if card_value > worst_value:
                                    worst_value = card_value
                                    worst_pos = (i, j)
                
                # replace if drawn card is better
                if worst_pos and drawn_value < worst_value:
                    i, j = worst_pos
                    old_card = self.replace_card(i, j, drawn_card)
                    self.seen_cards.add((i, j))
                    game.discard_pile.append(old_card)
                    return ('deck', i, j, drawn_card)
                else:

                    # otherwise discard it
                    game.discard_pile.append(drawn_card)
                    return ('deck_discard', None, None, drawn_card)
            
        return None

    def make_random_move(self, game):
        """
        make a random move for easy difficulty
        """
        # 33% chance to flip a random face-down card
        # 33% chance to take from discard pile if available
        # 33% chance to draw from deck
        choice = random.randint(1, 3)
        
        # option 1: flip a random face-down card
        if choice == 1:
            face_down_cards = [(i, j) for i in range(3) for j in range(3) if (i, j) not in self.seen_cards]
            if face_down_cards:
                i, j = random.choice(face_down_cards)
                self.seen_cards.add((i, j))
                return ('flip', i, j, None)
        
        # option 2: take from discard pile and replace a random card
        elif choice == 2 and game.discard_pile:
            discard_card = game.discard_pile.pop()

            # pick a random card position to replace
            i, j = random.choice([(x, y) for x in range(3) for y in range(3)])
            old_card = self.replace_card(i, j, discard_card)
            self.seen_cards.add((i, j))
            game.discard_pile.append(old_card)
            return ('discard', i, j, discard_card)
        
        # option 3: draw from deck
        else:

            # actually draw a card from the deck
            drawn_card = game.deck.deal()
            
            # Handle empty deck by reshuffling discard pile
            if drawn_card is None and len(game.discard_pile) > 1:
                # Keep top discard card
                top_discard = game.discard_pile.pop()
                # Use the rest of discard pile as the new deck
                game.deck.cards = game.discard_pile.copy()
                # Reset discard pile with just the top card
                game.discard_pile = [top_discard]
                # Shuffle the new deck
                game.deck.shuffle()
                # Draw a card from the reshuffled deck
                drawn_card = game.deck.deal()
            
            if drawn_card:

                # 50% chance to replace a card, 50% chance to discard
                if random.random() < 0.5: # replace a random card
                    i, j = random.choice([(x, y) for x in range(3) for y in range(3)])
                    old_card = self.replace_card(i, j, drawn_card)
                    self.seen_cards.add((i, j))
                    game.discard_pile.append(old_card)
                    return ('deck', i, j, drawn_card)
                
                else: # discard the drawn card
                    game.discard_pile.append(drawn_card)
                    return ('deck_discard', None, None, drawn_card)
        
        # if deck is empty and no other move was possible
        return None

class GolfGame:
    """
    main game logic and state management for game
    """
    def __init__(self, player_names, game_mode="pvp", ai_difficulty=None):
        self.players = []
        self.game_mode = game_mode
        self.ai_difficulty = ai_difficulty

        # create players based on game mode
        if game_mode == "pvp":
            for name in player_names:
                self.players.append(Player(name))
        else:
            self.players.append(Player(player_names[0]))
            self.players.append(AIPlayer("AI", ai_difficulty))

        self.deck = Deck()
        self.discard_pile = []
    
    def setup_game(self):
        """
        set up a new game (reset deck, discard, and player grids)
        """
        self.deck = Deck()
        self.discard_pile = []
        for player in self.players:
            player.initialize_grid(self.deck)
            player.seen_cards.clear()
        first_card = self.deck.deal()
        if first_card:
            self.discard_pile.append(first_card)

    def calculate_player_score(self, player):
        """
        calculate the player's score based on their grid
        adjacent matching cards in the same column cancel each other out
        """
        total_score = 0

        # debugging: print(f"\nScoring grid for {player.user_name}:")
        for col in range(3):
            column_cards = []
            for row in range(3):
                if (row, col) in player.seen_cards:
                    column_cards.append((row, player.grid[row][col]))

            # sort by row to ensure we check adjacent rows
            column_cards.sort(key=lambda x: x[0])
            i = 0
            while i < len(column_cards):
                current_row, current_card = column_cards[i]

                # check if there's a next card and if it's adjacent
                if i + 1 < len(column_cards):
                    next_row, next_card = column_cards[i + 1]

                    # if two adjacent cards in the same column have the same sustainability value, cancel both
                    if next_row - current_row == 1 and current_card.card_info['value'] == next_card.card_info['value']:

                        # debugging: print(f"  Skipping pair: {current_card.value} at ({current_row},{col}) and {next_card.value} at ({next_row},{col})")

                        i += 2
                        continue

                # otherwise, add the value of the current card
                card_val = SUSTAINABILITY_MAP[current_card.value]['value']

                # debugging:print(f"  Scoring {current_card.value} at ({current_row},{col}): +{card_val}")

                total_score += card_val
                i += 1

        # debugging: print(f"Total score for {player.user_name}: {total_score}\n")
        return total_score

    def get_winner(self):
        """
        return the player with the lowest score
        """
        return min(self.players, key=lambda p: self.calculate_player_score(p))

    def is_game_over(self):
        """
        return true if any player has all cards face up
        """
        return any(len(player.seen_cards) == 9 for player in self.players)

    def handle_card_replacement(self, player, row, col, new_card):
        """
        replace a card in a player's grid and mark it as seen
        """
        if 0 <= row < 3 and 0 <= col < 3:
            old_card = player.replace_card(row, col, new_card)
            player.seen_cards.add((row, col))
            return old_card
        return None

    def handle_card_flip(self, player, row, col):
        """
        flip a card in sa player's grid (if not already seen)
        """
        if 0 <= row < 3 and 0 <= col < 3 and (row, col) not in player.seen_cards:
            player.seen_cards.add((row, col))
            return True
        return False