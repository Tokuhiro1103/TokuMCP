# Notakto: Toku's Object-oriented Design Project in C# (QUT IFN563)

## What Notakto Is

Notakto is a console board game Toku built in C# (.NET) for IFN563 Object Oriented Design at QUT in 2025. It is a misère variant of tic-tac-toe played on three boards at once: a player who completes three in a row loses. It supports Human vs Human and Human vs Computer, undo and redo, saving and loading a game (the save file records the game mode and loading checks it matches), and a help screen. The assignment was graded mainly on the design (CRC cards and a UML class diagram), with the code submitted alongside. It was an individual assignment.

## Design Patterns and SOLID Principles in Notakto

- Template Method: an abstract Game class holds the shared game flow (switching players, save, resume, undo, redo), and each game only implements how it starts, so a new game such as Gomoku can be added by inheriting from Game (open-closed principle).
- Command: a Move class records which board, row and column was played, so undo, redo and saving all reuse the same data and the move history is separated from the game logic.
- Player is split into HumanPlayer and ComputerPlayer; the computer picks a random empty cell.

Toku is also clear about what was not finished: the game loop checks whether the current player is a computer at runtime instead of using an interface, so dependency inversion is incomplete; non-numeric input can crash the game; there is one save slot; and Gomoku appears in the menu but is "coming soon".
