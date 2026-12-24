"""Redraws the pictures that have Chinese lettering, using the player's own game files."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .files import data_path

S = 4  # letters are drawn at 4x and scaled down
IM = {}  # picture -> [new image, original image]
SOURCE = {}  # picture -> original bytes

# picture number used below -> name inside the texture archive
NAMES = {
    239: 'prt\\ui\\inside\\j115_1_1.tga',
    240: 'prt\\ui\\inside\\j115_1_2.tga',
    246: 'prt\\ui\\inside\\j115_2_3.tga',
    247: 'prt\\ui\\inside\\j115_2_4.tga',
    248: 'prt\\ui\\inside\\j115_2_5.tga',
    249: 'prt\\ui\\inside\\j115_2_6.tga',
    254: 'prt\\ui\\inside\\j115_6.tga',
    255: 'prt\\ui\\inside\\j115_7.tga',
    262: 'prt\\ui\\inside\\j116_7.tga',
    267: 'prt\\ui\\inside\\j119_1.tga',
    268: 'prt\\ui\\inside\\j119_2.tga',
    274: 'prt\\ui\\inside\\j121_1.tga',
    275: 'prt\\ui\\inside\\j121_1f.tga',
    276: 'prt\\ui\\inside\\j121_1j.tga',
    277: 'prt\\ui\\inside\\j121_2.tga',
    278: 'prt\\ui\\inside\\j121_2f.tga',
    279: 'prt\\ui\\inside\\j121_2j.tga',
    296: 'prt\\ui\\inside\\j203_2.tga',
    297: 'prt\\ui\\inside\\j203_3.tga',
    298: 'prt\\ui\\inside\\j203_3_1.tga',
    299: 'prt\\ui\\inside\\j203_3_2.tga',
    300: 'prt\\ui\\inside\\j203_3_3.tga',
    311: 'prt\\ui\\inside\\j206_5.tga',
    312: 'prt\\ui\\inside\\j207_1.tga',
    313: 'prt\\ui\\inside\\j207_2.tga',
    314: 'prt\\ui\\inside\\j207_3.tga',
    315: 'prt\\ui\\inside\\j207_4 f.tga',
    316: 'prt\\ui\\inside\\j207_4.tga',
    317: 'prt\\ui\\inside\\j207_5 f.tga',
    318: 'prt\\ui\\inside\\j207_5.tga',
    319: 'prt\\ui\\inside\\j207_6.tga',
    328: 'prt\\ui\\inside\\j209_3.tga',
    329: 'prt\\ui\\inside\\j209_3_1.tga',
    330: 'prt\\ui\\inside\\j209_3_2.tga',
    334: 'prt\\ui\\inside\\j210_2.tga',
    335: 'prt\\ui\\inside\\j211_1.tga',
    337: 'prt\\ui\\inside\\j211_3.tga',
    348: 'prt\\ui\\inside\\j216.tga',
    350: 'prt\\ui\\inside\\j217.tga',
    352: 'prt\\ui\\inside\\j218_1.tga',
    356: 'prt\\ui\\inside\\j220_1.tga',
    357: 'prt\\ui\\inside\\j220_2.tga',
    358: 'prt\\ui\\inside\\j221.tga',
    369: 'prt\\ui\\inside\\j225_2.tga',
    373: 'prt\\ui\\inside\\j227_2.tga',
    379: 'prt\\ui\\inside\\j231.tga',
    380: 'prt\\ui\\inside\\j232.tga',
    391: 'prt\\ui\\inside\\leave.tga',
    392: 'prt\\ui\\inside\\popo.tga',
    577: 'prt\\ui\\outside\\j001 6_1.tga',
    578: 'prt\\ui\\outside\\j002 1.tga',
    589: 'prt\\ui\\outside\\j002 1_2.tga',
    590: 'prt\\ui\\outside\\j002 1_3.tga',
    597: 'prt\\ui\\outside\\j003 1 j.tga',
    598: 'prt\\ui\\outside\\j003 2 j.tga',
    650: 'prt\\ui\\outside\\j005 9.tga',
    651: 'prt\\ui\\outside\\j005 9_1.tga',
    670: 'prt\\ui\\outside\\j006_2.tga',
    686: 'prt\\ui\\outside\\j007_4.tga',
    749: 'prt\\ui\\outside\\j229_2.tga',
    'j238.tga': 'prt\\ui\\inside\\j238.tga',
}
STORY_BUTTON = 'prt\\ui\\outside\\j002 1_1.tga'
DATE_NAMES = ('prt\\ui\\inside\\j123_1.tga', 'prt\\ui\\inside\\j123_2.tga', 'font\\number2.tga')


def tga_open(d):
    """Uncompressed 32 bit TGA only: keeps header and footer so only pixels change."""
    w, h = d[12] | d[13] << 8, d[14] | d[15] << 8
    if d[2] != 2 or d[16] != 32 or d[0] != 0:
        raise ValueError('unexpected picture format')
    im = Image.frombytes('RGBA', (w, h), d[18:18 + w * h * 4], 'raw', 'BGRA')
    return im if d[17] & 32 else im.transpose(Image.FLIP_TOP_BOTTOM)


def tga_save(d, im):
    n = im.size[0] * im.size[1] * 4
    im = im if d[17] & 32 else im.transpose(Image.FLIP_TOP_BOTTOM)
    return d[:18] + im.tobytes('raw', 'BGRA') + d[18 + n:]


def load(k):
    if k not in IM:
        im = tga_open(SOURCE[k])
        IM[k] = [im.copy(), im]
    return IM[k]


def font(size):
    f = ImageFont.truetype(data_path('font', 'Baloo2.ttf'), int(size * S))
    f.set_variation_by_axes([800])
    return f


lum=lambda c:c[0]*3+c[1]*6+c[2]
def text_masks(W,H,lines,maxw,size,lead,stroke):
    while max(font(size).getlength(t) for t in lines)/S+2*stroke>maxw: size-=.5
    ft=font(size); m=Image.new('L',(W*S,H*S)); o=m.copy(); dm,do=ImageDraw.Draw(m),ImageDraw.Draw(o)
    for i,t in enumerate(lines):
        y=(H/2+(i-(len(lines)-1)/2)*size*lead)*S+size*S*.04
        dm.text((W*S/2,y),t,font=ft,fill=255,anchor='mm'); do.text((W*S/2,y),t,font=ft,fill=255,anchor='mm',stroke_width=round(stroke*S))
    return m.resize((W,H),1),o.resize((W,H),1)
def cols(im,box):
    p=[c[:3] for c in im.crop(box).getdata() if c[3]>200]; p.sort(key=lum); n=len(p); return p[n//100],p[-n//50]
def put(im,box,bg,lines,maxw,size,out,fill,lead=1.0,stroke=2,glow=None,mask=None):
    x0,y0,x1,y1=map(int,box); W,H=x1-x0,y1-y0; m,o=text_masks(W,H,lines,maxw,size,lead,stroke)
    if glow: bg.paste(glow,(0,0),o.filter(ImageFilter.GaussianBlur(3)))
    if out: bg.paste(out,(0,0),o)
    bg.paste(fill,(0,0),m); a=im.crop((x0,y0,x1,y1)).getchannel('A'); bg=bg.convert('RGBA'); bg.putalpha(a); im.paste(bg,(x0,y0),mask)
def hexb(k,cx,cy,W,H,lines,size):
    im,og=load(k); out,fill=cols(og,(cx-26,cy-24,cx+26,cy+26)); base=og.getpixel((cx,cy-H//2+12))[:3]
    if lum(fill)-lum(base)<150: fill=tuple(min(255,v+(255-v)*7//10) for v in base)
    w,h=W/2-6,H/2-7; bw,bh=W//2,H//2; M=Image.new('L',(bw*2,bh*2)); ImageDraw.Draw(M).polygon([(bw,bh-h),(bw+w,bh-h/2),(bw+w,bh+h/2),(bw,bh+h),(bw-w,bh+h/2),(bw-w,bh-h/2)],fill=255)
    put(im,(cx-bw,cy-bh,cx+bw,cy+bh),Image.new('RGB',(2*bw,2*bh),base),lines,2*w-8,size,out,fill,lead=1.0,stroke=2,glow=fill,mask=M)
def bar(k,box,t,size,out=None,fill=None,glow=None,stroke=1.6,sx=None,dy=0,cl=9999):
    im,og=load(k); x0,y0,x1,y1=box; W,H=x1-x0,y1-y0
    if fill is None: out,fill=cols(og,box)
    bg=Image.new('RGB',(W,H)); q=bg.load()
    for y in range(H):
        a,b=[og.getpixel((v,min(y0+y+dy,cl))) for v in(sx or (x0-1,x1))]
        for x in range(W): q[x,y]=tuple(round(a[c]+(b[c]-a[c])*x/(W-1)) for c in range(3))
    put(im,box,bg,[t],W,size,out,fill,stroke=stroke,glow=glow)
def clear(k,items,size):
    im,og=load(k); W,H=im.size; p=sorted((c[:3] for c in og.getdata() if c[3]>220),key=lum); col=max(set(p),key=p.count)
    A=Image.new('L',(W,H))
    for y0,y1,t in items: m,_=text_masks(W,y1-y0,[t],W-4,size,1,0); A.paste(m,(0,y0))
    n=Image.new('RGBA',(W,H),col+(0,)); n.putalpha(A); IM[k][0]=n
def far(px,ref):
    p=sorted(px,key=lambda c:-sum(abs(c[i]-ref[i]) for i in range(3))); p=p[:max(1,len(p)//33)]; return tuple(sum(c[i] for c in p)//len(p) for i in range(3))
def but(k,cx,cy,w,h,t,size,mode='o',col=False,stroke=1.5,samp=1,one=''):
    """replace a label on an opaque button; bg rebuilt from the pixels beside (or above/below) it"""
    im,og=load(k); x0,y0=int(cx-w//2),int(cy-h//2); W,H=int(w),int(h); box=(x0,y0,x0+W,y0+H); bg=Image.new('RGB',(W,H)); q=bg.load(); X,Y=og.size
    for y in range(H):
        for x in range(W):
            if col: a,b,f=og.getpixel((x0+x,max(0,y0-samp))),og.getpixel((x0+x,min(Y-1,y0+H-1+samp))),y/(H-1)
            else: a,b,f=og.getpixel((max(0,x0-samp),y0+y)),og.getpixel((min(X-1,x0+W-1+samp),y0+y)),x/(W-1)
            if a[3]<128 or one=='r': a=b
            if b[3]<128 or one=='l': b=a
            q[x,y]=tuple(round(a[c]+(b[c]-a[c])*f) for c in range(3))
    px=[c[:3] for c in og.crop(box).getdata() if c[3]>200]
    if mode=='f': out,fill,stroke=None,far(px,q[W//2,H//2]),0
    else: out,fill=cols(og,box)
    put(im,box,bg,t if isinstance(t,list) else [t],W,size,out,fill,stroke=stroke)
def lab(k,cx,cy,w,h,t,size,stroke=2,mode='o'):
    """replace a label drawn on transparency"""
    im,og=load(k); x0,y0=int(cx-w//2),int(cy-h//2); box=(max(0,x0),max(0,y0),min(og.size[0],x0+w),min(og.size[1],y0+h)); W,H=box[2]-box[0],box[3]-box[1]
    out,fill=cols(og,box)
    if mode=='f': fill=out=max(set(p:=[c[:3] for c in og.crop(box).getdata() if c[3]>200]),key=p.count); stroke=0
    m,o=text_masks(W,H,[t],W-2,size,1,stroke); n=Image.new('RGB',(W,H),out); n.paste(fill,(0,0),m); n=n.convert('RGBA'); n.putalpha(o if stroke else m); im.paste(n,box[:2])


def draw_menus():
    for dx in(0,170):
        hexb(578,256+dx,63,110,126,['Settings'],25); hexb(578,256+dx,187,102,116,['Practice'],25); hexb(578,256+dx,439,117,134,['Multi-','player'],29)
        hexb(597,256+dx,125,145,167,['New','Game'],37)
        hexb(598,256+dx,63,110,126,['Game','Info'],29); hexb(598,256+dx,187,102,116,['Ending','Movies'],25); hexb(598,256+dx,439,117,134,['Load','Game'],30)
    for x,y in((192,65),(64,190)): hexb(589,x,y,86,100,['Quit','Game'],24); hexb(590,x,y,86,100,['Back'],26)
    W=(255,255,255)
    for k,ts in((650,['Start Cash','Coupons','Victory','Time Limit']),(651,['Vehicle','More Maps','Victory'])):
        for i,t in enumerate(ts): y=32+64*i; bar(k,(94,y-13,193,y+14),t,19)
    for i,t in enumerate(['Auto','Save','Load','Settings','Leave','Quit Game']):
        y=[22,65,107,150,193,236][i]
        for x in(37,165): bar(373,(x-2*(i==5),y-9,x+56+(i==5),y+9),t,15,None,load(373)[1].getpixel((0,0))[:3] if 0 else ((240,110,30) if x==37 else (247,160,110)),stroke=0,dy=-43*(i==5))
    for y,o in((15,(238,130,20)),(47,(246,196,70))):
        for x,t in((6,'OK'),(70,'Cancel')): bar(392,(x,y-9,x+52,y+9),t,16,o,(255,250,205),stroke=1.5)
    for y in(32,96): bar(670,(17,y-16,112,y+17),'Storage',25,(240,100,10),W,stroke=2.5,sx=(15,15),cl=y+8)
    clear(577,[(2,32,'Card Storage'),(34,64,'Load Game')],19)
    clear(379,[(0,16,'Let the AI play?')],14); clear(380,[(0,16,'Quit the game?')],14); clear('j238.tga',[(0,16,'Overwrite save?')],14)
    im,og=load(686)
    G=[['Hong Kong','Tokyo','Las Vegas','Australia'],['Taipei','Arabia','Hollywood','Fun Park'],['Paris','Shanghai','Hawaii']]
    for r,row in enumerate(G):
        for c,t in enumerate(row):
            cx,cy=40+80*c,57+int(85.5*r); ln=t.split(' ') if t=='Las Vegas' else [t]; h=20 if len(ln)>1 else 11; y0=cy-(29 if len(ln)>1 else 11); y1=cy+11
            put(im,(cx-34,y0,cx+34,y1),Image.new('RGB',(68,y1-y0),(255,255,255)),ln,64,16,None,(20,25,90),stroke=0,lead=1.0)
    OL=['OK','Leave']
    for x,t in((64,'Buy'),(192,'Sell')):
        for y in(33,97): but(248,x,y,56,26,t,21,'f')
        but(249,x,33,56,26,t,21,'f')
    lab(254,32,8,64,16,'Stocks',14,mode='f')
    for y in(17,48): but(255,64,y,100,24,'Stock Board',17,'f')
    for i,t in enumerate(['Total Assets','Cash','Deposit','Loan','Stocks','Coupons','Property']): lab(262,64,18+32*i,124,32,t,20)
    for k in(267,268):
        but(k,160,112,38,14,'OK',13,'f'); but(k,224,112,38,14,'Back',13,'f')
    for i,t in enumerate(['Deposit','Withdraw','Get Loan','Repay Loan','Cancel']):
        for x in(64,194): but(296,x,[26,77,130,181,232][i],88,24,t,17)
    for y,t in((32,'Get Loan'),(95,'Repay Loan')): but(297,65,y,88,24,t,17)
    for k in(298,299,300): but(k,97,241,32,16,'OK',14)
    for y in(16,48): but(311,32,y,42,18,'Leave',15); but(313,64,y,56,18,'Leave',16,'f')
    but(314,64,16,54,18,'Defendant',13,'f'); but(314,64,48,54,18,'Plaintiff',14,'f'); but(315,64,32,74,26,'Defendant',18,'f')
    lab(316,69,8,96,16,'Defendant',14,mode='f'); lab(316,69,24,96,16,'Days',14,mode='f')
    but(317,64,16,64,22,'Leave',20,'f')
    for y in(31,94): but(318,63,y,52,20,'Leave',18,'o')
    lab(319,64,17,124,34,'Charge',18); lab(319,64,47,124,32,'Defendant',18)
    for k,t in((328,'OK'),(391,'Leave')):
        for y in(32,96): but(k,65,y,70,24,t,20)
    NM=[['Big Cheater','Lena','Madame Qian','Nin Taro'],['A Tu Bo','Sun Xiaomei','Wu Meila','Jin Beibei'],['Wednesday','Wu Mi','Kimchi','Cool Wa']]
    for k in(274,275,276):
        for r in range(3):
            for c in range(4): lab(k,64+128*c,[23,66,108][r],124,[46,44,42][r],NM[r][c],27,stroke=3)
    for k in(277,278,279): lab(k,64,36,124,48,'Igloo',30,stroke=3); lab(k,192,36,124,48,'James',30,stroke=3)
    for y,t in((18,'OK'),(50,'Leave')):
        for x in(32,96): but(329,x,y,34,20,t,14)
        but(330,32,y,34,20,t,14)
        for x,t2 in((32,'OK'),(97,'Leave')): but(337,x,y,44,22,t2,16)
    lab(334,16,16,30,32,'Left',15,mode='f'); lab(334,48,16,30,32,'Left',15,mode='f')
    but(335,122,148,80,15,'Developing',13,'o',stroke=1.2)
    but(348,267,79,170,24,'Choose a building',19,col=True)
    for x,t in((177,'Lab'),(257,'Market'),(336,'Hotel')): but(348,x,189,54,19,t,14,col=True,stroke=1.2)
    but(350,256,100,170,24,'Choose your roll',19,col=True)
    lab(352,128,18,256,28,'Press a key to set the amount',18); lab(356,128,17,256,26,'Choose a card to discard',18); lab(357,128,17,256,26,'Choose a card to discard',18)
    but(358,254,79,132,28,'Choose a character',19,col=True)
    for y,t in((15,'Store'),(48,'Store'),(80,'Discard'),(111,'Discard')): but(369,64,y,74,21,t,17,'f')
    for y in(32,96): but(749,32,y,46,18,'Take',16)
    but(239,70,93,74,86,['Market','Index'],24,'f'); but(239,338,44,100,24,'Available',20,'f'); but(239,338,108,100,24,'Stock Value',20,'f')
    for x,t in((75,'Stock'),(180,'Price'),(282,'Change'),(385,'Volume')): but(239,x,198,78,22,t,18)
    but(239,478,198,68,24,'Avg Cost',16,one='l'); load(240)[0].paste(load(239)[1].getpixel((443,198)),(0,185,21,212))
    for x in(84,200,316,432): but(240,x,198,80,22,'Owned',18)
    for y,t in((98,'Stock'),(130,'Price'),(161,'Change'),(193,'Volume')): but(246,74,y,92,22,t,19,'f')
    but(246,297,175,68,26,'Deposit',18,'f')
    for x,t in((251,'Name'),(338,'Shares'),(427,'Share %')): but(247,x,77,74 if x==251 else 60,18,t,16,'f')
    for y,t in((107,'Chairman'),(135,'Holder'),(165,'Holder'),(194,'Holder')): but(247,65,y,82,20,t,16,'f')


def wide_buttons():
    """Courtroom: the empty charge buttons (normal and pointed at) grow from 45 to 61 pixels."""
    im, og = load(312)
    for x in (106, 362):
        old = og.crop((x, 9, x + 46, 55))
        im.paste(old.crop((0, 0, 10, 46)), (x - 8, 9))
        im.paste(old.crop((10, 0, 36, 46)).resize((42, 46), Image.BILINEAR), (x + 2, 9))
        im.paste(old.crop((36, 0, 46, 46)), (x + 44, 9))


def draw_story_button(d):
    im = tga_open(d)
    orig = im.copy()

    def button(dx, base, out, fill, glow):
        W, H = 138, 170
        X, Y = 188 + dx, 41
        m = Image.new('L', (W * S, H * S))
        mo = m.copy()
        f = font(37)
        for t, cy in (('Story', 66), ('Mode', 106)):
            ImageDraw.Draw(m).text((W * S // 2, cy * S), t, font=f, fill=255, anchor='mm')
            ImageDraw.Draw(mo).text((W * S // 2, cy * S), t, font=f, fill=255, anchor='mm', stroke_width=int(2.6 * S))
        m, mo = m.resize((W, H), 1), mo.resize((W, H), 1)
        c = Image.new('RGB', (W, H), base)
        for col, mask in ((glow, mo.filter(ImageFilter.GaussianBlur(3.5))), (out, mo), (fill, m)):
            c.paste(col, (0, 0), mask)
        hexagon = Image.new('L', (W, H), 0)
        points = ((256, 53), (321, 90), (321, 163), (256, 200), (192, 163), (192, 90))
        ImageDraw.Draw(hexagon).polygon([(x - 188, y - 41) for x, y in points], fill=255)
        im.paste(c.convert('RGBA'), (X, Y), hexagon)

    button(0, orig.getpixel((256, 57))[:3], (181, 60, 57), (254, 204, 200), (254, 215, 202))
    button(170, orig.getpixel((426, 57))[:3], (208, 88, 85), (254, 226, 223), (254, 232, 222))
    return tga_save(d, im)


def date_cell(t):
    """One yellow symbol with a black outline; weekdays are stretched because the game draws them small."""
    m = Image.new('L', (26 * S, 32 * S))
    o = m.copy()
    if t == '/':
        f = font(22)
        c = (12.5 * S, 16 * S)
        ImageDraw.Draw(m).text(c, t, font=f, fill=255, anchor='mm')
        for k in range(7):
            ImageDraw.Draw(o).text((c[0] + k * .7, c[1] + k), t, font=f, fill=255, anchor='mm', stroke_width=6)
    else:
        f = font(40)
        x0, y0, x1, y1 = f.getbbox(t)
        g = Image.new('L', (x1 - x0, y1 - y0))
        ImageDraw.Draw(g).text((-x0, -y0), t, font=f, fill=255)
        m.paste(g.resize((22 * S, 20 * S), 1), (2 * S, 5 * S))
        o = m.filter(ImageFilter.MaxFilter(2 * S - 1)).filter(ImageFilter.MaxFilter(S + 1))
    r = Image.new('RGBA', (26, 32), (0, 0, 0, 0))
    for color, mask in (((0, 0, 0), o), ((255, 238, 122), m)):
        layer = Image.new('RGBA', (26, 32), color + (255,))
        layer.putalpha(mask.resize((26, 32), 1))
        r.alpha_composite(layer)
    return r


def draw_date(d, cells):
    im = tga_open(d)
    if cells is None:  # the word "week" is not needed in English
        return tga_save(d, Image.new('RGBA', im.size, (0, 0, 0, 0)))
    for t, (c, r) in cells.items():
        x0, x1 = round(c * 25.6), round((c + 1) * 25.6)
        im.paste((0, 0, 0, 0), (x0, r * 32, x1, r * 32 + 32))
        im.paste(date_cell(t).crop((0, 0, x1 - x0, 32)), (x0, r * 32))
    return tga_save(d, im)


def draw_all(read):
    """read(name) gives a picture from the game; returns {name: new picture}"""
    IM.clear()
    SOURCE.clear()
    SOURCE.update((k, read(n)) for k, n in NAMES.items())
    draw_menus()
    wide_buttons()
    out = {STORY_BUTTON: draw_story_button(read(STORY_BUTTON))}
    for k in list(IM):
        out[NAMES[k]] = tga_save(SOURCE[k], IM[k][0])
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun', '/']
    a, b, c = DATE_NAMES
    out[a] = draw_date(read(a), {t: (i, 1) for i, t in enumerate(days)})
    out[b] = draw_date(read(b), None)
    out[c] = draw_date(read(c), {t: (i % 5, 1 + i // 5 * 2) for i, t in enumerate(days)})
    return out
