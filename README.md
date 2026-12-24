# Richman 8 English patch (unofficial)

An English translation for the Steam version of Richman 8 (大富翁8).
You need your own copy of the game. This patch does not include any game files.

## What is in English

- Menus, buttons, bank, stock market, cards, places and messages
- All quiz questions, with a √ in front of the right answer
- What the 16 characters say, the story scenes and the landmark descriptions

The voices, the movie clips and some decorative art are still Chinese.

## Install

1. Install [Python](https://www.python.org/downloads/) and tick "Add python.exe to PATH".
2. Download this project (green **Code** button, then **Download ZIP**) and unzip it.
3. Close the game and double-click `install.bat`.
4. If it asks for the game folder, drag the Richman 8 folder onto the window and press Enter.

The first run downloads Pillow, a common picture library for Python.

To go back to Chinese, double-click `uninstall.bat`.

If the installer says a file is not the original, use Steam's
**Properties > Installed Files > Verify integrity of game files** and try again.

## How it works

The installer reads your own game files, writes the English text into them and redraws
the lettering on about 60 buttons and labels. It first saves the 36 files it changes in
`english-patch-backup` inside the game folder. The game program is never touched.

On Linux or Mac: `pip install -r requirements.txt`, then `python3 patch.py install "/path/to/game"`.

## Fixing a translation

All the text is in `english_patch/text`. Edit a line, then run `install.bat` again.

- Keep the number or name before the `=`.
- Keep `%s` and `%d` in the same order. The game puts names and numbers there.
- `\` starts a new line. Long lines are broken for you.

## Legal

This is a free, unofficial fan project. It is not made or approved by Softstar or any other
owner of Richman 8. The game, its characters and its original text belong to their owners.
Please buy the game. If you own rights in the game and have a concern, please open an issue.

The code is under the [MIT license](LICENSE). That license covers only this project's own work,
and gives no rights in the game or its story and text. The font is Baloo 2, under the
[SIL Open Font License](english_patch/font/OFL.txt).

## Credits

- Notes on the game's file formats: [rm8-port](https://github.com/Sunbrella114514/rm8-port). No code from it is used here.
- The translation and the code were written with the help of AI (Claude) and tested by a player.
