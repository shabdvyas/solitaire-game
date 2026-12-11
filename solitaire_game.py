#!/usr/bin/env python3
"""Klondike Solitaire — the classic single-player card game.

Rules: build the four foundations up from Ace to King by suit.
Build tableau columns down in alternating colours (red on black).
Only a King (or a King-led stack) can fill an empty column.
Commands: d = draw from stock, w = move waste to a foundation or
tableau, f <col> = move a tableau card to its foundation,
m <from> <to> = move a tableau stack, k <col> = move a King to an
empty column, q = quit. Win by moving all 52 cards to foundations.
"""
import random

SUITS = {"H": ("♥", "red"), "D": ("♦", "red"), "C": ("♣", "black"), "S": ("♠", "black")}
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
VALUE = {r: i + 1 for i, r in enumerate(RANKS)}


def build_deck():
    deck = [(r, s) for s in SUITS for r in RANKS]
    random.shuffle(deck)
    return deck


def card_str(card):
    if card is None:
        return "   "
    return f"{card[0]:>2}{SUITS[card[1]][0]}"


def can_stack(moving, target):
    if target is None:
        return moving[0] == "K"
    return (SUITS[moving[1]][1] != SUITS[target[1]][1]
            and VALUE[moving[0]] == VALUE[target[0]] - 1)


def main():
    print("=== Klondike Solitaire ===")
    print("Commands: d draw | w <f/tN> move waste | f <col> to foundation")
    print("          m <from> <to> move stack | q quit")
    print("Example: 'f 3' moves column 3's top card to a foundation.\n")
    deck = build_deck()
    tableau = [[deck.pop()] for _ in range(7)]
    for i in range(7):
        for _ in range(i):
            tableau[i].append(deck.pop())
    # Only the top card of each column is face-up; track face-up counts.
    face_up = [1] * 7
    stock = deck
    waste = []
    foundations = {s: [] for s in SUITS}

    def display():
        print("\nFoundations: " + "  ".join(
            f"{s}:{card_str(f[-1]) if f else '--'}" for s, f in foundations.items()))
        print(f"Stock: {len(stock)} cards   Waste: {card_str(waste[-1]) if waste else '--'}")
        print("Tableau:")
        for i, col in enumerate(tableau, 1):
            shown = ["??"] * (len(col) - face_up[i - 1]) + [card_str(c) for c in col[len(col) - face_up[i - 1]:]]
            print(f"  {i}: {' '.join(shown) if shown else '(empty)'}")

    def try_foundation(card):
        pile = foundations[card[1]]
        if (not pile and card[0] == "A") or (pile and VALUE[card[0]] == VALUE[pile[-1][0]] + 1):
            pile.append(card)
            return True
        return False

    while True:
        display()
        if all(len(f) == 13 for f in foundations.values()):
            print("\n🎉 YOU WIN! All 52 cards are on the foundations!")
            break
        try:
            cmd = input("\nCommand: ").strip().lower().split()
        except (EOFError, KeyboardInterrupt):
            print("\nThanks for playing!")
            break
        if not cmd:
            continue
        if cmd[0] == "q":
            print("Thanks for playing!")
            break
        if cmd[0] == "d":
            if stock:
                waste.append(stock.pop())
            elif waste:
                stock.extend(reversed(waste))
                waste.clear()
                print("Stock recycled.")
            else:
                print("No cards left to draw.")
            continue
        if cmd[0] == "f" and len(cmd) == 2 and cmd[1].isdigit():
            col = int(cmd[1]) - 1
            if not 0 <= col < 7 or not tableau[col]:
                print("Invalid column.")
                continue
            card = tableau[col][-1]
            if try_foundation(card):
                tableau[col].pop()
                face_up[col] -= 1
                if tableau[col] and face_up[col] == 0:
                    face_up[col] = 1
                print(f"Moved {card_str(card)} to its foundation.")
            else:
                print(f"{card_str(card)} cannot go to a foundation yet.")
            continue
        if cmd[0] == "w" and len(cmd) == 2:
            if not waste:
                print("Waste is empty — draw first.")
                continue
            card = waste[-1]
            if cmd[1] == "f":
                if try_foundation(card):
                    waste.pop()
                    print(f"Moved {card_str(card)} to its foundation.")
                else:
                    print(f"{card_str(card)} cannot go to a foundation yet.")
            elif cmd[1].startswith("t") and cmd[1][1:].isdigit():
                col = int(cmd[1][1:]) - 1
                if 0 <= col < 7 and can_stack(card, tableau[col][-1] if tableau[col] else None):
                    tableau[col].append(waste.pop())
                    face_up[col] += 1
                    print(f"Moved {card_str(card)} to column {col + 1}.")
                else:
                    print("That move is not allowed.")
            else:
                print("Usage: w f  or  w t<column>  (e.g. w t3)")
            continue
        if cmd[0] == "m" and len(cmd) == 3 and cmd[1].isdigit() and cmd[2].isdigit():
            src, dst = int(cmd[1]) - 1, int(cmd[2]) - 1
            if not (0 <= src < 7 and 0 <= dst < 7) or src == dst or not tableau[src]:
                print("Invalid columns.")
                continue
            # Find the longest movable face-up stack from the source column.
            start = len(tableau[src]) - face_up[src]
            moved = False
            for i in range(start, len(tableau[src])):
                stack = tableau[src][i:]
                target = tableau[dst][-1] if tableau[dst] else None
                if can_stack(stack[0], target):
                    tableau[dst].extend(stack)
                    face_up[dst] += len(stack)
                    del tableau[src][i:]
                    face_up[src] -= len(stack)
                    if tableau[src] and face_up[src] == 0:
                        face_up[src] = 1
                    print(f"Moved {len(stack)} card(s) from column {src + 1} to {dst + 1}.")
                    moved = True
                    break
            if not moved:
                print("That move is not allowed.")
            continue
        print("Unknown command. Try: d | f <col> | w f | w t<col> | m <from> <to> | q")


if __name__ == "__main__":
    main()
