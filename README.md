# Sustainable Golf AI

## Overview

Sustainable Golf AI is a sustainability-themed version of the card game Golf developed for CISC 440 at the University of St. Thomas. The project combines game development, artificial intelligence, and environmental education into an interactive card game experience.

The game replaces traditional card values with sustainability concepts such as renewable energy, recycling, fossil fuels, deforestation, and global warming. Lower scores represent more sustainable environmental practices, while higher scores represent environmentally harmful actions.

The project includes:
- A fully functional graphical user interface (GUI)
- Backend game logic
- AI opponents with multiple difficulty levels
- Minimax and alpha-beta pruning algorithms
- Sustainability-themed educational gameplay

---

## Features

- Player vs Player mode
- Player vs AI mode
- Multiple AI difficulty levels
  - Easy
  - Medium
  - Hard
- Graphical user interface using Pygame
- Sustainability-themed card system
- Dynamic score calculation
- Card descriptions explaining environmental concepts
- Rule and gameplay screens
- Game-over and score tracking systems

---

## Technologies Used

- Python
- Pygame
- Object-Oriented Programming
- Minimax Algorithm
- Alpha-Beta Pruning
- GUI Development

---

## AI Implementation

The AI opponent was implemented using:
- Minimax search
- Alpha-beta pruning optimization
- Heuristic evaluation functions
- Difficulty-based search depth

The AI evaluates:
- Card values
- Potential matches
- Opponent score comparisons
- Hidden information
- Future game states

---

## Sustainability Theme

Each card in the game represents an environmental concept.

Examples include:
- Nuclear Energy
- Clean Water
- Solar Panels
- Recycling
- Fossil Fuels
- Carbon Emissions
- Deforestation
- Global Warming

Lower-value cards represent more sustainable practices, while higher-value cards represent environmentally damaging practices.

---

## Installation Instructions

### Requirements

Install Python and Pygame:

```bash
pip install pygame
```

---

## Running the Game

Run the GUI version of the game:

```bash
python GolfGameGUI.py
```

The game window should open automatically.

---

## Game Rules

- Players attempt to achieve the lowest possible score.
- Each player has a grid of hidden cards.
- Players can draw from the deck or discard pile.
- Cards can be replaced or flipped during turns.
- Matching cards in the same column cancel out.
- The game ends when all cards are revealed.

---

## Project Structure

- `GolfGameGUI.py` — Main graphical user interface
- `backend.py` — Core game logic and AI implementation
- `genGUI.py` — Alternate/generated frontend prototype
- `ust-crest.png` and `ust-logo.webp` — Game assets and images

---

### Connection to the Common Good

This project connects to the University of St. Thomas mission for the common good by promoting environmental awareness and sustainability education through interactive gameplay. The game encourages players to think about environmental issues such as renewable energy, pollution, and climate change while engaging with artificial intelligence concepts and software development.

---

## My Contributions

My contributions to this project included:
- Game logic development
- Sustainability scoring system
- AI gameplay logic
- Frontend integration
- Rule implementation
- Testing and debugging
- GUI design improvements

---

## Team Information

This project was developed as a collaborative AI/game development project for CISC 440 at the University of St. Thomas.
