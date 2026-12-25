"""Puts the English text into the game's text files."""
import re

from .files import UI_KEY, data_lines, read_text, scramble, unscramble, write_text

HAN = re.compile('[\u4e00-\u9fff]')
CHATTER = re.compile('语音信息|语言信息|金泡菜信息')

# first id, last id, characters per row: how wide the text box is where these messages appear
WIDTHS = [
    (31, 34, 26), (41, 41, 27), (51, 51, 27), (53, 54, 27), (81, 171, 27),
    (206, 212, 27), (251, 283, 27), (301, 359, 41), (407, 434, 27), (501, 574, 27),
    (1, 9, 26), (3828, 3835, 28), (3901, 3904, 32), (3905, 3930, 27), (4001, 4035, 14),
    (4101, 4106, 22), (4201, 4226, 22), (4301, 4310, 19), (4401, 4424, 44), (4501, 4504, 46),
    (4601, 4604, 36), (4701, 4740, 16), (4801, 4811, 35), (4901, 4902, 41), (5001, 5006, 28),
    (5101, 5106, 28), (5201, 5207, 22), (5301, 5323, 27), (5412, 5413, 22), (5601, 5630, 22),
    (5901, 5905, 24), (6312, 6318, 26), (6501, 6549, 22), (6601, 6611, 31), (6901, 6916, 22),
    (6951, 6956, 44), (6972, 6977, 44), (7150, 7150, 27), (7351, 7352, 26),
]


def cells(s):
    """Room a text takes on screen. The game draws some symbols twice as wide as letters."""
    return len(s) + sum(s.count(c) for c in "'`$#&*;√")


def shown_length(s):
    """Room a message takes, with typical values in place of %s and %d."""
    s = re.sub(r'(?<=on )%s', 'x' * 13, s)
    s = re.sub(r'\$%d', 'x' * 8, s).replace('%%', '%')
    s = re.sub(r'%6d', 'x' * 6, s)
    return cells(re.sub(r'%d', 'xx', re.sub(r'%s', 'x' * 11, s)))


def rows(text, width):
    """Break between words. The game itself cuts words at the edge of a box."""
    out = []
    for part in text.split('\\'):
        cur = ''
        for word in part.split(' '):
            longer = cur + ' ' + word if cur else word
            if cur and shown_length(longer) > width:
                out.append(cur)
                cur = word
            else:
                cur = longer
        out.append(cur)
    return out


def table(name, sep='='):
    return dict(l.split(sep, 1) for l in data_lines(name))


def names():
    n = table('names.txt')
    n['阿土伯'] = 'Uncle Tu Bo'
    n['沙拉公主'] = n['莎拉公主']
    return n


# names under the portraits, where 9 characters fit; the story and the menus keep the full names
SHORT_NAMES = {'大老千': 'Cheater', '钱夫人': 'Mme Qian', '孙小美': 'Xiaomei', '金贝贝': 'Beibei',
               '沙隆巴斯': 'Shalong', '莎拉公主': 'Sarah'}
SHORT_NAME_LISTS = ((4007, 4022), (4210, 4225), (4408, 4423), (4812, 4827))


def messages(b):
    """string.bin: interface, character chatter and story"""
    ui, chatter, story, known = table('interface.txt'), table('chatter.txt'), table('story.txt'), names()
    lines, section = read_text(b), ''
    for i, l in enumerate(lines):
        if l.startswith('['):
            section = l
            continue
        if '=' not in l:
            continue
        key, old = l.split('=', 1)
        if CHATTER.search(section) and '主持' not in section:
            if key in chatter:
                tag = re.search(r'\s*@\d+(\s*\$\d*)?\s*$', old)  # voice clip and face
                lines[i] = key + '=' + '\\'.join(rows(chatter[key], 22)) + (tag.group(0) if tag else '')
        elif key in story or key + 'N' in story:  # N: narration, in a much wider box
            wide = key + 'N' in story
            lines[i] = key + '=' + '\\'.join(rows(story[key + 'N' if wide else key], 88 if wide else 27))
        elif HAN.search(l) and section != '[字体]':
            tag = re.search(r'@\S+$', old)
            tag = tag.group(0) if tag else ''
            if old in SHORT_NAMES and any(a <= int(key) <= z for a, z in SHORT_NAME_LISTS):
                lines[i] = key + '=' + SHORT_NAMES[old]
                continue
            text = ui.get(key) or known[(old[:-len(tag)] if tag else old).strip()]
            for first, last, width in WIDTHS:
                if first <= int(key) <= last:
                    if key in REFLOW:
                        text = text.replace('\\', ' ')
                    text = '\\'.join(rows(text, width))
                    break
            lines[i] = key + '=' + text + tag
    return write_text(lines)


REFLOW = ('5412', '5413', '314', '336')


# the stock screens only have room for 10 characters
STOCK_NAMES = {'电力公司': 'Power Co', '点券中心': 'Coupon Ctr'}

# names under the cards in the shop and when stealing a card: there is room for 10 characters
CARD_NAMES = {'定时炸弹': 'Time Bomb', '遥控色子': 'Dice', '机器娃娃': 'Robot', '竹蜻蜓': 'Copter', '换位卡': 'Trade'}


def card_names():
    """The word "Card" is only kept where it fits."""
    short = {k: v[:-5] if v.endswith(' Card') and len(v) > 9 else v for k, v in names().items()}
    return dict(short, **CARD_NAMES)


def headers(b, special=()):
    """Tables where the section name is the name shown in the game."""
    known = dict(names(), **dict(special))
    return write_text([re.sub(r'^\[(.+)\](?=\s*$)', lambda m: '[' + known.get(m[1], m[1]) + ']', l)
                       for l in read_text(b)])


def quiz(b):
    """The right answer is always answer A in the file, so that one gets the tick."""
    questions = {p[0]: p[1:] for p in (l.split('|') for l in data_lines('quiz.txt'))}
    fields = ['Question', 'AnswerA', 'AnswerB', 'AnswerC', 'AnswerD']
    lines, cur = read_text(b), None
    for i, l in enumerate(lines):
        if l.startswith('['):
            cur = l.strip()[1:-1]
        key = l.split('=')[0]
        if key in fields:
            text = questions[cur][fields.index(key)]
            if key == 'Question' and cells(text) > 36:
                r = rows(text, 36)
                text = r[0] + ' ' * (36 - cells(r[0])) + r[1]
            lines[i] = key + '=' + ('√' if key == 'AnswerA' else '') + text
    return write_text(lines)


def bubble(text):
    """These files have no line break mark, so rows are padded to the 23 character bubble."""
    r = rows(text, 22)
    out = ''
    for x in r[:-1]:
        space = 22 - cells(x)
        out += ' ' * (space // 2) + x + ' ' * (space - space // 2 + 1)
    return out + r[-1]


def conversations():
    out = {}
    for l in data_lines('conversations.txt'):
        if l.startswith('##'):
            cur = out.setdefault(l[2:], [])
        else:
            cur.append(l.split('=', 1)[1])
    return out


def conversation(b, texts):
    texts = iter(texts)
    return write_text([l.split('=')[0] + '=' + bubble(next(texts)) if re.match(r'text\d+=', l) else l
                       for l in read_text(headers(b))])


def scenes(b):
    texts, lines, section = table('scenes.txt'), read_text(b), ''
    for i, l in enumerate(lines):
        if l.startswith('['):
            section = l.strip()[1:-1]
        m = re.match(r'text(\d+)=', l)
        if m:
            lines[i] = m[0] + bubble(texts[section + '.' + m[1]])
    return write_text(lines)


def landmarks(b):
    places = {p[0]: p[1:] for p in (l.split('|') for l in data_lines('landmarks.txt'))}
    lines = read_text(b)
    for i, l in enumerate(lines):
        m = re.match(r'(\d+)=.*?(#\d+)?\s*$', l)  # the number after # is the picture
        if m:
            title, text = places[m[1]]
            lines[i] = f"{m[1]}={' ' * ((42 - len(title)) // 2)}{title}\\" + '\\'.join(rows(text, 41)) + (m[2] or '')
    return write_text(lines)


COURT = [
    (b'[Com]\nType=button\nID=1\nLeft=0\n', b'[Com]\nType=button\nID=1\nLeft=-5\n', 1),
    (b'[Land]\nType=button\nID=5\nLeft=123\n', b'[Land]\nType=button\nID=5\nLeft=129\n', 1),
    (b'Left=23\nTop=11\nWidth=41\n', b'Left=14\nTop=11\nWidth=59\n', 3),
    (b'CapFontSize=16\nEnabled=false\nIgnore=true\n', b'CapFontSize=14\nEnabled=false\nIgnore=true\n', 3),
]
CUR_NAME = b'[curStockName]\nType=label\nID=0\nLeft=107\nTop=3\nWidth=90'


def ui_edit(b, old, new, count):
    t = unscramble(b, UI_KEY)
    if t.count(old) != count:
        raise ValueError('unexpected window layout file')
    return scramble(t.replace(old, new), UI_KEY)


def all_files(read):
    """read(path) gives an original file; returns {path: translated bytes}"""
    out = {'config/string.bin': messages(read('config/string.bin'))}
    for f in ('street', 'stage', 'npcinfo', 'building', 'terra', 'event', 'movie'):
        out[f'config/{f}.bin'] = headers(read(f'config/{f}.bin'))
    out['config/roleinfo.bin'] = headers(read('config/roleinfo.bin'), SHORT_NAMES)
    out['config/card.bin'] = headers(read('config/card.bin'), card_names())
    out['config/stock.bin'] = headers(read('config/stock.bin'), STOCK_NAMES)
    out['config/questions_normal.bin'] = quiz(read('config/questions_normal.bin'))
    out['config/introduce.bin'] = landmarks(read('config/introduce.bin'))
    out['config/speech/drama.bin'] = scenes(read('config/speech/drama.bin'))
    for n, texts in conversations().items():
        out[f'config/speech/sp_{n}.bin'] = conversation(read(f'config/speech/sp_{n}.bin'), texts)
    # the day label shared its picture with Sunday, so it now uses the emptied "week" picture
    out['config/UI/gmaindlg.ui'] = ui_edit(read('config/UI/gmaindlg.ui'), b'Pic=657\n', b'Pic=659\n', 3)
    # both speech bubbles get the same width
    out['config/UI/speech.ui'] = ui_edit(read('config/UI/speech.ui'), b'Width=196\n', b'Width=190\n', 1)
    # room for a 10 character stock name
    out['config/UI/SingleStock.ui'] = ui_edit(read('config/UI/SingleStock.ui'), CUR_NAME + b'\n', CUR_NAME[:-2] + b'105\n', 1)
    # smaller card names when stealing a card
    out['config/UI/rob.ui'] = ui_edit(ui_edit(
        read('config/UI/rob.ui'), b'Width=66\n', b'Width=70\n', 8), b'CapFontSize=16\n', b'CapFontSize=14\n', 8)
    # courtroom: the charge buttons are drawn wider (pictures.wide_buttons), so spread them out and use smaller letters
    court = read('config/UI/court.ui')
    for old, new, count in COURT:
        court = ui_edit(court, old, new, count)
    out['config/UI/court.ui'] = court
    return out
