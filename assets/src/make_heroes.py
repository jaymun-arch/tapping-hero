# 주인공 시트 6장: 남·여 × 검·창·활. 칸 80×80, 5열×4행 = 20프레임
#   0–3 대기 · 4–9 달리기 · 10–15 공격(13번이 타격 순간) · 16–19 승리
# 의존성: Pillow만. 코드로 직접 그린 뒤 외곽선을 두른다.
# 출력: assets/heroes/{m,f}_{sword,spear,bow}.png, 미리보기 assets/src/heroes_x3.png · heroes_atk.gif
import math, os
from PIL import Image, ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
BASE=dict(ol=(42,27,46),skin=(242,193,154),skin2=(217,154,116),hb=(58,111,196),hl=(111,163,232),hd=(36,70,126),
       vis=(200,204,214),vis2=(138,144,160),tun=(232,137,42),tun2=(184,98,28),tunl=(246,173,78),cape=(217,102,42),cape2=(168,70,28),
       belt=(107,62,34),gold=(232,192,80),pant=(47,79,143),pant2=(33,58,106),boot=(122,74,42),boot2=(85,50,25),glove=(138,90,50),
       wood=(138,90,50),wood2=(96,60,32),steel=(223,228,238),steel2=(154,162,180),eye=(42,27,46),white=(255,255,255),glow=(255,236,150),
       hair=(201,132,58),hair2=(150,88,36),lip=(214,96,110),string=(240,236,220))
FEM=dict(cape=(200,62,98),cape2=(150,40,72),tun=(240,150,70),tun2=(196,108,40))
S=80;OX,OY=10,14

def frame(p,sex,wp):
    C=dict(BASE);C.update(FEM if sex=='f' else {})
    im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im)
    b=p.get('bob',0);jy=p.get('jump',0);lean=p.get('lean',0);ox=p.get('ox',0)
    hx,hy=OX+30+lean*.4+ox,OY+45+b-jy
    sx,sy=OX+30+lean+ox,OY+34+b-jy
    T=lambda q:(q[0]+OX+ox,q[1]+OY)
    L=lambda a,bb,col,w:d.line([a,bb],fill=col,width=w)
    cx,cy=sx+2,sy-11
    fl=p.get('cape',0);cw=p.get('capew',0)
    # 여자: 투구 뒤로 흘러내리는 묶은 머리(망토보다 뒤)
    if sex=='f':
        sw=fl*.8
        hairp=[(cx-10,cy-2),(cx-3,cy+2),(cx-4,cy+12),(cx-8-sw*.5,cy+15+cw*.2),(cx-13-sw*.7,cy+13),(cx-12,cy+2)]   # 어깨까지 오는 긴 머리
        d.polygon(hairp,fill=C['hair']);d.line([(cx-9,cy+3),(cx-11-sw*.6,cy+12)],fill=C['hair2']);d.line([(cx-6,cy+4),(cx-7-sw*.4,cy+13)],fill=C['hair2'])
    # 망토
    cape=[(sx-3,sy-1),(sx+2,sy-1),(hx-2,hy+1),(hx-9-fl,hy+5+cw),(hx-13-fl*1.6,hy+1+cw*.5),(sx-9-fl*1.2,sy+5)]
    d.polygon(cape,fill=C['cape']);d.polygon([(sx-3,sy),(hx-9-fl,hy+5+cw),(hx-13-fl*1.6,hy+1+cw*.5),(sx-9-fl*1.2,sy+5)],fill=C['cape2'])
    def leg(o,foot,back):
        hip=(hx+o,hy);fx=hx+foot[0];fy=min(OY+61,hy+foot[1]) if not jy else hy+foot[1]
        knee=((hip[0]+fx)/2+2,(hip[1]+fy)/2)
        L(hip,knee,C['pant2'] if back else C['pant'],5 if sex=='m' else 4);L(knee,(fx,fy-3),C['boot2'] if back else C['boot'],5 if sex=='m' else 4)
        d.rectangle([fx-2,fy-3,fx+4,fy],fill=C['boot2'] if back else C['boot'])
    def arm(sh,hand,col):
        L(sh,hand,col,4);d.ellipse([hand[0]-2,hand[1]-2,hand[0]+2,hand[1]+2],fill=C['glove'])
    leg(-2,p['lb'],True)
    bh=T(p['bh']);bfront=p.get('bfront',False)
    if not bfront:arm((sx-2,sy+1),bh,C['tun2'])
    # 몸통 (여자: 허리가 잘록하고 치마단이 길다)
    w=5 if sex=='m' else 4
    d.polygon([(sx-w,sy-1),(sx+w,sy-1),(hx+6,hy),(hx-6,hy)],fill=C['tun'])
    d.polygon([(sx-w,sy-1),(sx-1,sy-1),(hx-2,hy),(hx-6,hy)],fill=C['tun2'])
    d.line([(sx+3,sy+1),(hx+4,hy-2)],fill=C['tunl'],width=1)
    d.rectangle([hx-6,hy-3,hx+6,hy-1],fill=C['belt']);d.rectangle([hx+2,hy-3,hx+4,hy-1],fill=C['gold'])
    sk=3 if sex=='m' else 6
    d.polygon([(hx-6,hy),(hx+6,hy),(hx+6+(sex=='f'),hy+sk),(hx-6-(sex=='f'),hy+sk)],fill=C['tun2'])
    leg(2,p['lf'],False)
    d.rectangle([sx-5,sy-2,sx+5,sy+1],fill=C['cape'])
    # 머리
    d.ellipse([cx-10,cy-9,cx+10,cy+9],fill=C['hb']);d.pieslice([cx-10,cy-9,cx+10,cy+9],200,290,fill=C['hl'])
    d.ellipse([cx-3,cy-1,cx+10,cy+(11 if sex=='m' else 10)],fill=C['skin'])
    d.line([(cx-2,cy+10),(cx+3,cy+10)],fill=C['skin2'])
    d.rectangle([cx-10,cy-3,cx+11,cy+0],fill=C['vis']);d.line([(cx-10,cy+0),(cx+11,cy+0)],fill=C['vis2'])
    d.rectangle([cx-10,cy,cx-4,cy+8],fill=C['hd'])
    if sex=='m':
        for i,(tx,h) in enumerate([(-6,5),(-2,7),(2,6),(5,4)]):d.polygon([(cx+tx-2,cy-7),(cx+tx+2,cy-7),(cx+tx-1+(i%2),cy-7-h)],fill=C['hb'])
    else:
        d.polygon([(cx-4,cy-8),(cx+3,cy-8),(cx-2,cy-14)],fill=C['hb']);d.polygon([(cx-1,cy-14),(cx+1,cy-9),(cx-4,cy-9)],fill=C['hl'])  # 작은 깃 장식
        d.rectangle([cx+1,cy+1,cx+9,cy+2],fill=C['hair']);d.point((cx+9,cy+3),fill=C['hair'])                                      # 앞머리
    if p.get('blink'):d.line([(cx+5,cy+4),(cx+7,cy+4)],fill=C['eye'])
    else:
        d.rectangle([cx+5,cy+2,cx+7,cy+5],fill=C['eye']);d.point((cx+6,cy+2),fill=C['white']);d.point((cx+5,cy+3),fill=C['white'])
        if sex=='f':d.line([(cx+7,cy+1),(cx+8,cy+1)],fill=C['eye']);d.point((cx+8,cy+2),fill=C['eye'])        # 속눈썹
    if sex=='m':d.line([(cx+4,cy+1),(cx+8,cy+1)],fill=C['hd'])
    d.point((cx+9,cy+6),fill=(236,140,130));d.point((cx+3,cy+6),fill=(236,140,130))
    d.point((cx+10,cy+5),fill=C['skin2'])
    if p.get('shout'):d.rectangle([cx+6,cy+7,cx+8,cy+9],fill=(160,40,40))
    else:d.line([(cx+6,cy+8),(cx+8,cy+8)],fill=C['lip'] if sex=='f' else C['skin2'])
    # 무기 + 앞 팔
    hand=T(p['fh']);a=math.radians(p['sp']);ux,uy=math.cos(a),math.sin(a);nx,ny=-uy,ux
    tip=None
    if wp=='spear':
        back=(hand[0]-ux*13,hand[1]-uy*13);fw=p.get('fw',21);end=(hand[0]+ux*fw,hand[1]+uy*fw)
        L(back,end,C['wood'],2);tip=(end[0]+ux*7,end[1]+uy*7)
        d.polygon([(end[0]+nx*2.5,end[1]+ny*2.5),tip,(end[0]-nx*2.5,end[1]-ny*2.5)],fill=C['steel']);d.line([end,tip],fill=C['steel2'])
    elif wp=='sword':
        L((hand[0]-ux*4,hand[1]-uy*4),hand,C['wood2'],3)                                   # 손잡이
        L((hand[0]+nx*4,hand[1]+ny*4),(hand[0]-nx*4,hand[1]-ny*4),C['gold'],2)            # 날밑
        end=(hand[0]+ux*16,hand[1]+uy*16);tip=(end[0]+ux*4,end[1]+uy*4)
        d.polygon([(hand[0]+nx*1.8,hand[1]+ny*1.8),(end[0]+nx*1.8,end[1]+ny*1.8),tip,(end[0]-nx*1.8,end[1]-ny*1.8),(hand[0]-nx*1.8,hand[1]-ny*1.8)],fill=C['steel'])
        L((hand[0]+ux*2,hand[1]+uy*2),end,C['steel2'],1)
    else: # bow: 손을 중심으로 조준 방향에 수직인 활대
        pull=T(p['pull']) if p.get('pull') else None
        pts=[(hand[0]+ux*(3*(1-t*t))-ux*1+nx*t*13,hand[1]+uy*(3*(1-t*t))-uy*1+ny*t*13) for t in [i/6-1 for i in range(13)]]
        d.line(pts,fill=C['wood'],width=2);top,bot=pts[0],pts[-1]
        mid=pull or (hand[0]-ux*3,hand[1]-uy*3)
        d.line([top,mid,bot],fill=C['string'],width=1)
        if p.get('arrow'):
            ae=(hand[0]+ux*9,hand[1]+uy*9);L(mid,ae,C['wood'],1);tip=(ae[0]+ux*4,ae[1]+uy*4)
            d.polygon([(ae[0]+nx*2,ae[1]+ny*2),tip,(ae[0]-nx*2,ae[1]-ny*2)],fill=C['steel'])
            d.line([(mid[0]-ux*1+nx*2,mid[1]-uy*1+ny*2),(mid[0]+ux*2,mid[1]+uy*2)],fill=(230,80,80))
    arm((sx+3,sy+1),hand,C['tun'])
    if bfront:arm((sx-1,sy+1),bh,C['tun2'])
    # 외곽선
    ap=im.split()[3].load();out=im.copy();op=out.load()
    for y in range(S):
        for x in range(S):
            if ap[x,y]==0 and any(0<=x+dx<S and 0<=y+dy<S and ap[x+dx,y+dy]>0 for dx,dy in((1,0),(-1,0),(0,1),(0,-1))):op[x,y]=C['ol']+(255,)
    g=ImageDraw.Draw(out);G=C['glow']
    if p.get('glow')=='spear' and tip:
        gx,gy=tip
        for r,al in((6,90),(3,180)):g.ellipse([gx-r,gy-r,gx+r,gy+r],outline=G+(al,),width=2)
        g.line([(gx-14,gy),(gx+6,gy)],fill=G+(200,),width=1)
    if p.get('glow')=='sword':   # 베기 궤적: 어깨를 중심으로 위→앞→아래 초승달
        c0=(sx+2,sy+2)
        for r,al,wd in((24,110,4),(21,200,2)):g.arc([c0[0]-r,c0[1]-r,c0[0]+r,c0[1]+r],-110,40,fill=G+(al,),width=wd)
    if p.get('glow')=='bow':     # 날아가는 화살 + 꼬리빛
        ay=hand[1];x0=hand[0]+8
        g.line([(x0,ay),(x0+16,ay)],fill=G+(150,),width=3);g.line([(x0+6,ay),(x0+20,ay)],fill=C['wood']+(255,),width=1)
        g.polygon([(x0+20,ay-2),(x0+24,ay),(x0+20,ay+2)],fill=C['steel']+(255,))
    return out

def poses(wp):
    F=[]
    # 대기 4
    IDLE={'spear':((45,41),-86),'sword':((42,43),-55),'bow':((43,44),-8)}
    for i,bb in enumerate([0,0,1,1]):
        (fx,fy),sp=IDLE[wp];F.append(dict(bob=bb,lb=(-3,15),lf=(4,15),fh=(fx,fy+bb),sp=sp,cape=bb,blink=i==2,bh=(26,43+bb)))
    # 달리기 6
    RUN={'spear':((40,41),-28),'sword':((41,41),-38),'bow':((42,42),-12)}
    for i in range(6):
        ph=i/6*2*math.pi;s=math.sin(ph);c=math.cos(ph);(fx,fy),sp=RUN[wp]
        F.append(dict(bob=-abs(c)*2+1,lean=3,lb=(-s*7-1,15-max(0,c)*4),lf=(s*7+2,15-max(0,-c)*4),fh=(fx,fy),sp=sp,cape=4+i%2*2,capew=-3,bh=(27+s*3,42)))
    # 공격 6 (13번째 = 인덱스 3이 타격 순간)
    if wp=='spear':
        A=[dict(lean=0,fh=(44,41),sp=-60),dict(lean=-2,fh=(31,40),sp=-8),dict(lean=-3,fh=(28,40),sp=-4,shout=1),
           dict(lean=4,fh=(46,38),sp=-2,glow='spear',shout=1,cape=5,fw=16),dict(lean=4,fh=(47,38),sp=-2,cape=6,fw=16),dict(lean=1,fh=(43,40),sp=-35,cape=2)]
        for t in A:F.append(dict(bob=0,ox=-7,lb=(-6,15),lf=(6,15),bh=(26,42),**t))
    elif wp=='sword':
        A=[dict(lean=0,fh=(42,40),sp=-70),dict(lean=-2,fh=(34,28),sp=-125),dict(lean=-2,fh=(33,25),sp=-150,shout=1),
           dict(lean=5,fh=(47,41),sp=25,glow='sword',shout=1,cape=5),dict(lean=5,fh=(45,45),sp=60,cape=6),dict(lean=1,fh=(42,42),sp=-40,cape=2)]
        for t in A:F.append(dict(bob=0,ox=-4,lb=(-6,15),lf=(6,15),bh=(26,42),**t))
    else:
        A=[dict(lean=0,fh=(44,38),sp=0,bh=(36,39),bfront=True),dict(lean=0,fh=(46,37),sp=0,bh=(40,37),pull=(40,37),arrow=1,bfront=True),
           dict(lean=-1,fh=(47,37),sp=0,bh=(32,36),pull=(32,36),arrow=1,bfront=True,shout=1),
           dict(lean=1,fh=(47,37),sp=0,bh=(27,33),glow='bow',bfront=True,shout=1,cape=4),dict(lean=1,fh=(47,37),sp=0,bh=(28,35),bfront=True,cape=5),
           dict(lean=0,fh=(43,40),sp=-50,bh=(26,42),cape=2)]
        for t in A:F.append(dict(bob=0,ox=-6,lb=(-6,15),lf=(6,15),**t))
    # 승리 4
    for i,j in enumerate([0,4,6,2]):
        F.append(dict(jump=j,lb=(-3,15),lf=(4,15 if not j else 12),fh=(45,29-j) if wp!='bow' else (43,14-j),sp=-89,shout=1,cape=1+j//2,capew=j//2,bh=(25,40-j)))
    return F

sheets={}
for sex in 'mf':
    for wp in ('sword','spear','bow'):
        Fs=[frame(p,sex,wp) for p in poses(wp)]
        sh=Image.new('RGBA',(S*5,S*4),(0,0,0,0))
        for i,f in enumerate(Fs):sh.paste(f,((i%5)*S,(i//5)*S))
        sh.save(os.path.join(ROOT,'assets','heroes',f'{sex}_{wp}.png'),optimize=True);sheets[(sex,wp)]=Fs
# 미리보기: 6줄(캐릭터) × 20프레임, 3배
K=3;pv=Image.new('RGBA',(S*20*K//2,S*6*K//2),(58,40,62,255))
for r,(k,Fs) in enumerate(sheets.items()):
    for i,f in enumerate(Fs):pv.alpha_composite(f.resize((S*K//2,S*K//2),Image.NEAREST),(i*S*K//2,r*S*K//2))
pv.convert('RGB').save(os.path.join(HERE,'heroes_x3.png'))
# 움직이는 미리보기: 6명이 나란히 대기 2 → 공격 6 → 승리 2
seq=[0,1,10,11,12,13,14,15,16,17,18,19,4,5,6,7,8,9]
gif=[]
for fi in seq:
    g=Image.new('RGBA',(S*3*3,S*2*3),(58,40,62,255))
    for r,(k,Fs) in enumerate(sheets.items()):g.alpha_composite(Fs[fi].resize((S*3,S*3),Image.NEAREST),((r%3)*S*3,(r//3)*S*3))
    gif.append(g.convert('P',palette=Image.ADAPTIVE))
gif[0].save(os.path.join(HERE,'heroes_atk.gif'),save_all=True,append_images=gif[1:],duration=[220,220]+[110]*6+[160]*4+[90]*6,loop=0)
print('ok')
