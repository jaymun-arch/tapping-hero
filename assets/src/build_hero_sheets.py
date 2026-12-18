"""사용자가 준 주인공(남·창) 고급 시트 4장 → 게임용 균일 칸 시트 + atlas 항목.
사용: python3 assets/src/build_hero_sheets.py   (저장소 루트에서)
원본(투명 배경 + 검은 글씨 라벨): assets/src/{skills,aerial8,special,rot16}.png
- 줄: 채도 있는 픽셀이 있는 가로 띠(글씨는 검정이라 안 잡힘). rot16은 줄 간격이 일정해서 계산으로
- 칸: 띠 안 세로 투영의 골짜기로 자른다(균등 분할 근처에서 최소점)
- 그림자(반투명 회색) 제거, 띠 바깥(라벨) 제외
- 출력: assets/hero/{name}.png (칸 크기 동일, 발끝을 같은 높이에 맞춤), atlas.json 의 heroX.{name}
"""
import json, os, numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC=os.path.join(ROOT,'assets','src');OUT=os.path.join(ROOT,'assets','hero');os.makedirs(OUT,exist_ok=True)
SPEC={
 'skills': dict(cols=10,rows=['airdash','dual','cleave','tornado','lightning','meteor','phantom','quake']),
 'special':dict(cols=10,rows=['lunge','jumpslam','cast','charge','shield','roll','pickup','awaken']),
 'aerial8':dict(cols=10,rows=['n','ne','e','se','s','sw','w','nw']),
 'rot16':  dict(cols=8, rows=['d%02d'%i for i in range(16)]),
}
def bands(col,n,name):
    if name=='rot16':
        return [(int(57+i*50.8)-4,int(57+i*50.8)+46) for i in range(16)]
    rows=col.sum(1)>3;b=[];y=0
    while y<len(rows):
        if rows[y]:
            y0=y
            while y<len(rows) and rows[y]:y+=1
            b.append([y0,y])
        y+=1
    m=[]
    for x in b:
        if m and x[0]-m[-1][1]<6:m[-1][1]=x[1]
        else:m.append(x)
    m=[x for x in m if x[1]-x[0]>20];assert len(m)==n,(name,len(m))
    return [(y0-5,y1+3) for y0,y1 in m]
def cuts(proj,x0,x1,n):
    w=(x1-x0)/n;cs=[x0]
    for i in range(1,n):
        u=int(x0+w*i);lo,hi=int(u-w*.28),int(u+w*.28)
        seg=proj[lo:hi];cs.append(lo+int(np.argmin(seg+np.abs(np.arange(lo,hi)-u)*.02)))
    cs.append(x1);return cs
atlas_path=os.path.join(ROOT,'assets','atlas.json');atlas=json.load(open(atlas_path))
meta={}
for name,sp in SPEC.items():
    a=np.array(Image.open(os.path.join(SRC,name+'.png')).convert('RGBA')).astype(int)
    al=a[...,3];mx=a[...,:3].max(2);mn=a[...,:3].min(2);sat=mx-mn
    # 그림자: 반투명이거나 채도 낮은 중간 회색
    shadow=(sat<28)&(mx>70)&(mx<215)&(al<235)
    a[shadow,3]=0;al=a[...,3]
    col=(al>40)&(sat>45)
    # 라벨 글씨·워터마크 제거: 채도 없는 픽셀 중 (1) 색 있는 그림에서 7px 넘게 떨어진 것, (2) 글씨 줄(색 픽셀 거의 없는 가로줄)에 있는 것
    near=col.copy()
    for _ in range(7):
        g=near.copy();g[1:]|=near[:-1];g[:-1]|=near[1:];g[:,1:]|=near[:,:-1];g[:,:-1]|=near[:,1:];near=g
    grey=(al>0)&(sat<35)
    textrow=((grey&(mx<110)).sum(1)>25)&(col.sum(1)<12)
    if name=='rot16':  # 라벨이 왼쪽 띠에만 있다 → 그 띠만 지운다 (글씨 줄 판정은 작은 그림의 얼굴선까지 지워 버림)
        textrow[:]=False;a[:,:230,3]=0;al=a[...,3];col[:,:230]=False
    kill=grey&(~near|textrow[:,None])
    if name=='rot16':kill[:,:]=False;kill[600:,-140:]=(grey&~near)[600:,-140:]  # 창끝(무채색)을 살린다 · 워터마크(별)는 오른쪽 아래에만
    a[kill,3]=0;al=a[...,3]
    B=bands(col,len(sp['rows']),name)
    xs=np.where(col.any(0))[0];X0,X1=int(xs.min())-6,int(xs.max())+7
    if name=='rot16':X0,X1=232,min(a.shape[1],X1+24)  # 왼쪽을 겨눈 창끝(무채색)이 첫 칸에서 잘리지 않게
    frames=[];cw=0;ch=max(y1-y0 for y0,y1 in B)
    for (y0,y1) in B:
        proj=(al[y0:y1]>40).sum(0).astype(float)
        cs=cuts(proj,X0,X1,sp['cols']);row=[]
        for i in range(sp['cols']):
            sub=a[y0:y1,cs[i]:cs[i+1]].copy()
            # 라벨 글씨 찌꺼기(채도 없는 검정 덩어리, 띠 위쪽)를 막기 위해 띠 밖은 애초에 제외됨
            row.append(sub);cw=max(cw,sub.shape[1])
        frames.append(row)
    # 균일 칸: 가로 가운데, 세로 아래 맞춤
    R,C=len(frames),sp['cols'];sheet=np.zeros((R*ch,C*cw,4),np.uint8);foot=[];hts=[]
    for r,row in enumerate(frames):
        for c,sub in enumerate(row):
            h,w=sub.shape[:2];ox=c*cw+(cw-w)//2;oy=r*ch+(ch-h)
            sheet[oy:oy+h,ox:ox+w]=sub.clip(0,255).astype(np.uint8)
        f0=row[0];ys=np.where((f0[...,3]>60).any(1))[0]
        foot.append(int(f0.shape[0]-1-ys.max()));hts.append(int(ys.max()-ys.min()))
    Image.fromarray(sheet).quantize(colors=255,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(os.path.join(OUT,name+'.png'),optimize=True)  # 팔레트 PNG로 용량 1/4
    meta[name]=dict(cell=[cw,ch],cols=C,rows={n:i for i,n in enumerate(sp['rows'])},foot=foot,h0=hts)
    print(name,'cell',cw,ch,'foot',foot[:4],'h0',hts[:6])
atlas['heroX']=meta;json.dump(atlas,open(atlas_path,'w'),separators=(',',':'))
