# Making a patch for another language

This is what we learned while making the English patch. You are welcome to copy this project and
replace the English with your own language.

## Keep it a patch

These are the rules this project follows. They are good manners, not legal advice, and the law differs
between countries.

- **Share only your own work:** your translation, your code, and fonts whose license allows it.
- **Never share game files,** including changed ones. That means nothing ending in `.dat`, `.bin`, `.ui` or `.tga`,
  no game program, and no disc image. `.gitignore` already blocks these.
- **Don't include the original dialogue, story or messages** next to your translation. Use the line numbers instead.
  The one exception here is `names.txt` and the short name lists in `translate.py`. They hold the original names of
  characters, streets and companies, because the patch needs them to find each name.
- **Write your own translation.** Don't copy one from another release or another fan project without permission.
- **Everyone uses their own bought copy.** Don't link to downloads of the game, and don't touch the game program
  or anything that checks for a bought copy.
- **Keep it free,** say clearly that it is unofficial, and don't use the game's logo or art to promote it.
- **If a rights owner asks you to stop or change something, listen.**

## Check your alphabet first

The game stores its text in an older Chinese character set called GBK. A letter that is not in GBK can't be used,
and the installer will stop with an error.

| Language | In the game's text |
| --- | --- |
| Italian | All the usual letters work |
| Russian | All letters are in GBK |
| Spanish | á é í ó ú ü work, but ñ ¿ ¡ do not |
| French | é è ê à ù work, but â ç î ï ô û œ ë do not |
| German | ü works, but ä ö ß do not |
| Portuguese | á é í ó ú ê work, but ã õ â ô ç do not |
| Polish, Turkish, Vietnamese | Most special letters are missing |
| Korean | Not possible this way |

For missing letters, use a common replacement, such as `ae` for `ä` or `n` for `ñ`.

This table comes from checking the character set. Only English has been tried in the game. Accented and Russian
letters may be drawn twice as wide as English ones, so **test one short message before you translate everything.**

Buttons are pictures, so they don't have this limit. The included font (Baloo 2) has accented Latin letters
but no Russian or Greek ones, so those need another free font.

## What to translate

Everything is in `english_patch/text`, about 4,000 lines. This order makes the game playable soonest:

| File | What it is |
| --- | --- |
| `interface.txt` | Menus, messages and card descriptions. **Start here.** |
| `names.txt` | Characters, cards, streets, buildings and companies. Change only the part after `=`. |
| `quiz.txt` | Number, question, then four answers. **The first answer must stay the right one.** |
| `story.txt`, `scenes.txt` | Story mode |
| `chatter.txt`, `conversations.txt` | What the characters say |
| `landmarks.txt` | Number, title, then description |

Save the files as UTF-8, and keep these as they are:

- The number or name before `=`, the `|` between parts, and lines starting with `##`.
- `%s` and `%d`, in the same order. The game puts names and numbers there.
- The order and number of lines in `conversations.txt`.

Some words are in the code instead:

- **Buttons and labels:** `english_patch/pictures.py`, mostly in `draw_menus`. Story Mode and the weekdays are further down.
- **Short names for tight spaces:** `SHORT_NAMES`, `STOCK_NAMES`, `CARD_NAMES` and `card_names` in `english_patch/translate.py`.

## Making it fit

This took more work than the translating.

- **The game cuts words in half** at the edge of a box, so the code breaks the lines first. `WIDTHS` in `translate.py`
  lists how many characters fit in each box.
- **An English letter is about 8 pixels wide** in 16 point text and 7 pixels in 14 point text.
- **If your letters are twice as wide,** the code needs to count them as two. See `cells` in `translate.py`, which already
  does this for the symbols below.
- **These symbols are drawn with a gap after them:** `'` `` ` `` `$` `#` `&` `*` `;`. No other apostrophe avoids it, so we wrote
  words like "don't" out in full in the menus and messages.
- **These spots are the tightest:**

| Where | Room |
| --- | --- |
| Stock names, and card names in the shop | 10 characters |
| Names under small portraits | About 9 characters |
| Card descriptions | 22 characters a line, 4 lines |
| Speech bubbles | 22 characters a line |
| Character introductions | 22 characters a line, 7 lines |
| Map descriptions | 31 characters a line, 7 lines |
| Courtroom charges | 8 characters a line, 2 lines |

## Testing

1. Work on a **copy** of the game folder, never your only one.
2. Run `python patch.py install "path to the copy"`. It checks the files, keeps a backup, and can be run again after each change.
3. Play and take screenshots. The bank, card shop, courtroom, stock market and round-end screens showed most of our problems.
4. Run the uninstaller once to check that the original files come back.

## Making a Windows installer

GitHub can build one from your copy of this project. Turn on Actions in your repository, change the names in
`installer.py` and `.github/workflows/build.yml`, then add a tag such as `v1.0`. The finished program appears on
your Releases page. It holds your text and code, and no game files.

## Before you share it

- Change the README, the project name and the credits to your own.
- Keep the [MIT license](LICENSE) for the code, and the [font license](english_patch/font/OFL.txt) if you use the font.
- Look through the file list once more for game files.
