# Myusik

A  minimal TUI music player built with Python and the **Textual** framework. It extracts song metadata automatically, groups them by album, renders album art and displays everything in an elegant split-pane dashboard.

(i just wanted to try out TUI stuff for fun)

## Screenshot

<img width="1061" height="792" alt="Screenshot 2026-07-01 224948" src="https://github.com/user-attachments/assets/ec1df9c7-3f5b-4ffb-9814-d54e34d83191" />


## Keyboard Controls

| Key | Action |
| :--- | :--- |
| **`Space`** | Play / Pause |
| **`Tab`** | Switch focus between Albums and Tracks panes |
| **`Left Arrow`** | Focus Albums pane |
| **`Right Arrow`** | Focus Tracks pane |
| **`[`** / **`]`** or **`-`** / **`+`** | Adjust volume down / up by 5% |
| **`,`** / **`.`** | Skip to previous / next track in the album |
| **`Up`** / **`Down`** | Navigate list items |
| **`Enter`** | Play selected track |

## Technologies Used

- **Python 3.8+**
- **Textual**: For the terminal UI layout and event-driven keyboard/mouse bindings.
- **Pygame**: To handle clean audio mixer playback.
- **Mutagen**: For reading ID3 audio tags and extracting cover art bytes.
- **Pillow (PIL)**: For resizing image covers.
