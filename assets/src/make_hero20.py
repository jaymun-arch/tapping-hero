# 주인공 20프레임 픽셀아트 시트 (대기 4 · 달리기 6 · 찌르기 6 · 승리 4)
# 의존성: Pillow만. 80×80 한 칸을 코드로 직접 그린 뒤 외곽선을 두른다.
# 출력: assets/hero20.png (5열×4행, 칸 80px), assets/src/hero20_x4.png(확대 미리보기), assets/src/hero20.gif
import math, os
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
C=dict(ol=(42,27,46),skin=(242,193,154),skin2=(217,154,116),hb=(58,111,196),hl=(111,163,232),hd=(36,70,126),
       vis=(200,204,214),vis2=(138,144,160),tun=(232,137,42),tun2=(184,98,28),tunl=(246,173,78),cape=(217,102,42),cape2=(168,70,28),
       belt=(107,62,34),gold=(232,192,80),pant=(47,79,143),pant2=(33,58,106),boot=(122,74,42),boot2=(85,50,25),glove=(138,90,50),
       shaft=(138,90,50),tip=(223,228,238),tip2=(154,162,180),eye=(42,27,46),white=(255,255,255),glow=(255,236,150))
S=80;OX,OY=10,14  # 칸 80px, 창끝이 잘리지 않게 여백

def frame(p):
    im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im)
    b=p.get('bob',0);jy=p.get('jump',0);lean=p.get('lean',0)
    hx,hy=OX+30+lean*.4,OY+45+b-jy     # 엉덩이
    sx,sy=OX+30+lean,OY+34+b-jy        # 어깨
    ox=p.get('ox',0);hx+=ox;sx+=ox
    T=lambda q:(q[0]+OX+ox,q[1]+OY)
    L=lambda a,bb,col,w:d.line([a,bb],fill=col,width=w)
    # 망토(뒤)
    fl=p.get('cape',0);cw=p.get('capew',0)
    cape=[(sx-3,sy-1),(sx+2,sy-1),(hx-2,hy+1),(hx-9-fl,hy+5+cw),(hx-13-fl*1.6,hy+1+cw*.5),(sx-9-fl*1.2,sy+5)]
    d.polygon(cape,fill=C['cape']);d.polygon([(sx-3,sy),(hx-9-fl,hy+5+cw),(hx-13-fl*1.6,hy+1+cw*.5),(sx-9-fl*1.2,sy+5)],fill=C['cape2'])
    # 다리: 엉덩이에서 발까지(뒤 다리 먼저)
    def leg(ox,foot,back):
        hip=(hx+ox,hy);fx,fy=hx+foot[0],min(OY+61,hy+foot[1]) if not jy else hy+foot[1]
        knee=((hip[0]+fx)/2+2,(hip[1]+fy)/2)
        col=C['pant2'] if back else C['pant']
        L(hip,knee,col,5);L(knee,(fx,fy-3),C['boot2'] if back else C['boot'],5)
        d.rectangle([fx-2,fy-3,fx+4,fy],fill=C['boot2'] if back else C['boot'])
    leg(-2,p['lb'],True)
    # 뒤 팔
    bh=T(p['bh']);L((sx-2,sy+1),bh,C['tun2'],4);d.ellipse([bh[0]-2,bh[1]-2,bh[0]+2,bh[1]+2],fill=C['glove'])
    # 몸통
    d.polygon([(sx-5,sy-1),(sx+5,sy-1),(hx+6,hy),(hx-6,hy)],fill=C['tun'])
    d.polygon([(sx-5,sy-1),(sx-1,sy-1),(hx-2,hy),(hx-6,hy)],fill=C['tun2'])
    d.line([(sx+3,sy+1),(hx+4,hy-2)],fill=C['tunl'],width=1)
    d.rectangle([hx-6,hy-3,hx+6,hy-1],fill=C['belt']);d.rectangle([hx+2,hy-3,hx+4,hy-1],fill=C['gold'])
    d.polygon([(hx-6,hy),(hx+6,hy),(hx+5,hy+3),(hx-5,hy+3)],fill=C['tun2'])  # 치마단
    leg(2,p['lf'],False)
    # 목도리(망토 깃)
    d.rectangle([sx-5,sy-2,sx+5,sy+1],fill=C['cape'])
    # 머리
    cx,cy=sx+2,sy-11
    d.ellipse([cx-10,cy-9,cx+10,cy+9],fill=C['hb'])                    # 투구
    d.pieslice([cx-10,cy-9,cx+10,cy+9],200,290,fill=C['hl'])           # 하이라이트
    d.ellipse([cx-3,cy-1,cx+10,cy+11],fill=C['skin'])                   # 얼굴
    d.line([(cx-2,cy+10),(cx+3,cy+10)],fill=C['skin2'])
    d.rectangle([cx-10,cy-3,cx+11,cy+0],fill=C['vis']);d.line([(cx-10,cy+0),(cx+11,cy+0)],fill=C['vis2'])  # 챙
    d.rectangle([cx-10,cy,cx-4,cy+8],fill=C['hd'])                      # 귀덮개
    for i,(tx,h) in enumerate([(-6,5),(-2,7),(2,6),(5,4)]):             # 뿔 장식
        d.polygon([(cx+tx-2,cy-7),(cx+tx+2,cy-7),(cx+tx-1+(i%2),cy-7-h)],fill=C['hb'])
    if p.get('blink'):d.line([(cx+5,cy+4),(cx+7,cy+4)],fill=C['eye'])
    else:d.rectangle([cx+5,cy+2,cx+7,cy+5],fill=C['eye']);d.point((cx+6,cy+2),fill=C['white']);d.point((cx+5,cy+3),fill=C['white'])
    d.line([(cx+4,cy+1),(cx+8,cy+1)],fill=C['hd'])                    # 눈썹
    d.point((cx+9,cy+6),fill=(236,140,130));d.point((cx+3,cy+6),fill=(236,140,130))  # 볼
    d.point((cx+10,cy+5),fill=C['skin2'])                                 # 코
    if p.get('shout'):d.rectangle([cx+6,cy+7,cx+8,cy+9],fill=(160,40,40))
    else:d.line([(cx+6,cy+8),(cx+8,cy+8)],fill=C['skin2'])
    # 창 + 앞 팔
    hand=T(p['fh']);a=math.radians(p['sp'])    # 0=오른쪽, -90=위
    ux,uy=math.cos(a),math.sin(a)
    back=(hand[0]-ux*13,hand[1]-uy*13);fw=p.get('fw',21);end=(hand[0]+ux*fw,hand[1]+uy*fw)
    L(back,end,C['shaft'],2)
    nx,ny=-uy,ux;tipe=(end[0]+ux*7,end[1]+uy*7)
    d.polygon([(end[0]+nx*2.5,end[1]+ny*2.5),tipe,(end[0]-nx*2.5,end[1]-ny*2.5)],fill=C['tip'])
    d.line([end,tipe],fill=C['tip2'])
    L((sx+3,sy+1),hand,C['tun'],4);d.ellipse([hand[0]-2,hand[1]-2,hand[0]+2,hand[1]+2],fill=C['glove'])
    # 외곽선
    a_=im.split()[3];px=im.load();ap=a_.load();out=im.copy();op=out.load()
    for y in range(S):
        for x in range(S):
            if ap[x,y]==0 and any(0<=x+dx<S and 0<=y+dy<S and ap[x+dx,y+dy]>0 for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):op[x,y]=C['ol']+(255,)
    # 찌르기 빛
    if p.get('glow'):
        g=ImageDraw.Draw(out);gx,gy=tipe
        for r,al in((6,90),(3,180)):g.ellipse([gx-r,gy-r,gx+r,gy+r],outline=C['glow']+(al,),width=2)
        g.line([(gx-14,gy),(gx+6,gy)],fill=C['glow']+(200,),width=1)
    return out

F=[]
# 대기 4: 숨쉬기, 3번째 눈 깜빡
for i,b in enumerate([0,0,1,1]):
    F.append(frame(dict(bob=b,lb=(-3,15),lf=(4,15),fh=(45,41+b),sp=-86,cape=b,blink=i==2,bh=(26,43+b))))
# 달리기 6: 다리 교차 + 몸 숙임 + 망토 펄럭
for i in range(6):
    ph=i/6*2*math.pi;s=math.sin(ph);c=math.cos(ph)
    F.append(frame(dict(bob=-abs(c)*2+1,lean=3,lb=(-s*7-1,15-max(0,c)*4),lf=(s*7+2,15-max(0,-c)*4),fh=(40,41),sp=-28,cape=4+i%2*2,capew=-3,bh=(27+s*3,42))))
# 찌르기 6: 준비 → 뒤로 당김 → 찌름(빛) → 뻗음 → 회수
TH=[dict(lean=0,fh=(44,41),sp=-60),dict(lean=-2,fh=(31,40),sp=-8),dict(lean=-3,fh=(28,40),sp=-4,shout=1),
    dict(lean=4,fh=(46,38),sp=-2,glow=1,shout=1,cape=5),dict(lean=4,fh=(47,38),sp=-2,cape=6),dict(lean=1,fh=(43,40),sp=-35,cape=2)]
for i,t in enumerate(TH):
    F.append(frame(dict(bob=0,ox=-7,fw=16 if t['fh'][0]>44 else 21,lb=(-6,15),lf=(6,15),bh=(26,42),**t)))
# 승리 4: 창을 하늘로, 깡충
for i,j in enumerate([0,4,6,2]):
    F.append(frame(dict(jump=j,lb=(-3,15),lf=(4,15 if not j else 12),fh=(45,29-j),sp=-89,shout=1,cape=1+j//2,capew=j//2,bh=(25,40-j))))
assert len(F)==20
sheet=Image.new('RGBA',(S*5,S*4),(0,0,0,0))
for i,f in enumerate(F):sheet.paste(f,((i%5)*S,(i//5)*S))
sheet.save(os.path.join(ROOT,'assets','hero20.png'))
big=sheet.resize((S*5*4,S*4*4),Image.NEAREST)
bg=Image.new('RGBA',big.size,(58,40,62,255))
for y in range(4):
    for x in range(5):
        if (x+y)%2:bg.paste((66,46,70,255),[x*S*4,y*S*4,x*S*4+S*4,y*S*4+S*4])
bg.alpha_composite(big);bg.convert('RGB').save(os.path.join(HERE,'hero20_x4.png'))
gif=[]
for f in F:
    g=Image.new('RGBA',(S*4,S*4),(58,40,62,255));g.alpha_composite(f.resize((S*4,S*4),Image.NEAREST));gif.append(g.convert('P',palette=Image.ADAPTIVE))
gif[0].save(os.path.join(HERE,'hero20.gif'),save_all=True,append_images=gif[1:],duration=[220]*4+[90]*6+[110]*6+[160]*4,loop=0)
print('ok')
