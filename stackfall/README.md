# Stackfall

A falling-block puzzle game built for phones, in one HTML file with no build step.

## Run it

Open `index.html` in a browser, or serve the folder:

```
cd stackfall && python3 -m http.server 8000
```

## Controls

| Touch (on the well) | Buttons | Keyboard |
| --- | --- | --- |
| Tap: rotate | Rotate left / right | Up or X, Z |
| Drag sideways: move | Left / right (hold to repeat) | Left / right arrows |
| Drag down: soft drop | Down (hold) | Down arrow |
| Flick down: hard drop | Drop | Space |
| Flick up: hold piece | Hold | C or Shift |
| | Pause (top right) | P or Esc |

The on-screen buttons hide on large desktop screens.

## Rules

- Pieces come from a shuffled bag of all seven shapes, with a four-piece preview, a hold slot, a ghost showing where the piece will land, wall kicks when rotating, and half a second to slide a piece once it lands.
- Clearing 1 / 2 / 3 / 4 rows scores 100 / 300 / 500 / 800 times the level. Back-to-back four-row clears score 1.5 times; clearing rows on consecutive pieces adds a combo bonus. Soft drop scores 1 per row and hard drop 2 per row.
- The level goes up every 10 lines, and pieces fall faster with each level.
- The game pauses itself when you switch away.

## Leaderboard

After a game, enter a name and press **Save score**.

- **This device** keeps your top 20 games in the browser's local storage.
- **Everyone** is a shared board that works when the game is opened from its Claude artifact link: each player keeps one entry, their best score, and everyone who opens the page sees the names. Players who can only view the page can read the board but not post to it.
