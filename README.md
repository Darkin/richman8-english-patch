# Richman 8 English patch (unofficial)

An English translation for the Steam version of Richman 8 (大富翁8).
You need your own copy of the game. This patch does not include any game files.

## What is in English

- Menus, buttons, bank, stock market, cards, places and messages
- All quiz questions, with a √ in front of the right answer
- What the 16 characters say, the story scenes and the landmark descriptions

The voices, the movie clips and some decorative art are still Chinese.

## Install

### With the Windows installer (easiest)

1. Download `Richman8-English.exe` from the [Releases page](../../releases/latest).
2. Close the game and run it. It looks for the game by itself. If it can't find it, press **Browse...**
   and choose the Richman 8 folder.
3. Press **Install English**. The **Back to Chinese** button undoes it.

Windows may warn that it doesn't know this program, because it isn't signed. Signing costs money every year.
If you'd rather not run it, use one of the other two ways below. GitHub builds the program from the code
on this page, using [this recipe](.github/workflows/build.yml).

### With Python

1. Install [Python](https://www.python.org/downloads/) and tick "Add python.exe to PATH".
2. Download this project (green **Code** button, then **Download ZIP**) and unzip it.
3. Close the game and double-click `install.bat`.
4. If it asks for the game folder, drag the Richman 8 folder onto the window and press Enter.

The first run downloads Pillow, a common picture library for Python.

To go back to Chinese, double-click `uninstall.bat`.

### Copy the files by hand

If you already have the translated files (a `config` folder and a `texture` folder), you can copy them in yourself.
They are not included in this project, because they are changed copies of the game's own files.
The installer makes them, so you can run it on one PC and copy the result to another PC where you own the game.

1. Close the game and open its folder. In Steam: right-click the game, then **Manage > Browse local files**.
2. Keep the old versions in case you want them back:
   - Make a copy of the `config` folder and name it `config-chinese`. Copy it, don't rename it,
     because the game still needs the files in it that the patch doesn't change.
   - In the `texture` folder, rename `tex0001.dat` to `tex0001-chinese.dat`.
3. Copy the translated `config` and `texture` folders into the game folder, and choose to replace the files.
   The big `tex0000.dat` stays as it is.

To go back to Chinese, put the old versions back. The installer can only undo its own changes.

### Good to know

Saved games remember company names, so an older save keeps the names it was started with.
Start a new game to see the new ones.

### If something goes wrong

Steam can repair the game: right-click it, then
**Properties > Installed Files > Verify integrity of game files**. This downloads the original Chinese files
again, so install the patch again afterwards. Do this too if the installer says a file is not the original,
for example because you copied the files by hand before.

## Why I made this

Back around 2009, I spent a lot of time at a friend's house. They were from Mainland China, and I would often find myself waiting there before we'd head out. They had an older computer that was still kicking around, but there wasn't much on it that interested me. There was, however, one game: **Richman 8**.

They described it as a sort of Mario Party-style game and let me give it a try while I waited. The entire game was in Chinese (a language I unfortunately don't understand), but I somehow managed to figure out the basics and even unlock a few things along the way.

Eventually, I stopped going over there, but the game stuck with me. It became one of those games I always remembered, something I wanted to revisit someday. More than anything, I wanted to know what I had actually been doing all those years ago.

Years later, I stumbled across Richman 8 on Steam. I bought it knowing full well it was still in Chinese, secretly hoping there might be an English version or at least an English patch floating around somewhere.

There wasn't.

Then along came LLMs, and I decided to see what I could do with them. After a bit of work, I managed to put together a pretty good English version of the game.

So, just in case, I'm releasing it out into the world. There's a small chance someone else out there has a similar memory of this game, or might simply discover it for the first time and have some fun with it.

**Enjoy!**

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

## Adding another language

Want to play in your own language? You are welcome to copy this project and replace the English text.
[TRANSLATING.md](TRANSLATING.md) explains which letters the game can show, what to translate first, how much text
fits on each screen, and how to test it.

Please share only your own translation and code, and never game files, not even changed ones.

## Legal

This is a free, unofficial fan project. It is not made or approved by Softstar or any other
owner of Richman 8. The game, its characters and its original text belong to their owners.
Please buy the game. If you own rights in the game and have a concern, please open an issue.

The code is under the [MIT license](LICENSE). That license covers only this project's own work,
and gives no rights in the game or its story and text. The font is Baloo 2, under the
[SIL Open Font License](english_patch/font/OFL.txt).

## Credits

- Notes on the game's file formats: [rm8-port](https://github.com/Sunbrella114514/rm8-port). No code from it is used here.
- The Windows installer also contains [Python](https://www.python.org/) and [Pillow](https://python-pillow.github.io/),
  packed with [PyInstaller](https://pyinstaller.org/). Press **Licenses** in the installer to read their licenses.
- The translation and the code were written with the help of AI (Claude) and tested by a player.
