"""6×4 격자 시트(흰 배경, 회색 그림자)를 잘라 게임용 시트+atlas 항목으로 만든다.
사용: python3 assets/src/build_sheets6.py   (저장소 루트에서)
- 배경·그림자: 가장자리에서 흰색/옅은 회색(채도 낮음)을 따라 번지는 영역만 지운다 → 윤곽선 안쪽 흰 점(눈·반짝이)은 남는다
- 조각: 연결된 덩어리를 찾아 무게중심이 속한 칸에 배정
- 출력 프레임은 같은 시트 안에서 크기가 같은 칸(발끝 기준선 정렬)이라, 같은 높이로 그리면 동작마다 몸 크기가 같다
"""
import json, numpy as np
from PIL import Image
from collections import deque

def clean(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
    mx, mn = im.max(2), im.min(2)
    cand = (mn > 165) & ((mx - mn) < 26)          # 흰 배경 + 옅은 회색 그림자
    H, W = cand.shape
    bg = np.zeros_like(cand)
    bg[0, :] = cand[0, :]; bg[-1, :] = cand[-1, :]; bg[:, 0] = cand[:, 0]; bg[:, -1] = cand[:, -1]
    while True:
        g = bg.copy()
        g[1:] |= bg[:-1]; g[:-1] |= bg[1:]; g[:, 1:] |= bg[:, :-1]; g[:, :-1] |= bg[:, 1:]
        g &= cand
        if (g == bg).all(): break
        bg = g
    a = np.where(bg, 0, 255).astype(np.uint8)
    rgba = np.dstack([im.astype(np.uint8), a])
    return rgba

def components(alpha, step=2, min_px=40):
    m = alpha[::step, ::step] > 0
    H, W = m.shape; lab = np.zeros((H, W), np.int32); n = 0; out = []
    for y in range(H):
        for x in range(W):
            if m[y, x] and not lab[y, x]:
                n += 1; q = deque([(y, x)]); lab[y, x] = n; pts = []
                while q:
                    cy, cx = q.popleft(); pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not lab[ny, nx]:
                                lab[ny, nx] = n; q.append((ny, nx))
                if len(pts) >= min_px:
                    p = np.array(pts) * step
                    out.append(dict(y0=p[:, 0].min(), y1=p[:, 0].max() + step, x0=p[:, 1].min(), x1=p[:, 1].max() + step,
                                    cy=p[:, 0].mean(), cx=p[:, 1].mean(), n=len(pts)))
    return out

def cells(rgba, cols=6, rows=4):
    H, W = rgba.shape[:2]; cw, ch = W / cols, H / rows
    comps = components(rgba[:, :, 3])
    grid = {}
    for c in comps:
        k = (min(rows - 1, int(c['cy'] // ch)), min(cols - 1, int(c['cx'] // cw)))
        grid.setdefault(k, []).append(c)
    boxes = {}
    for k, cs in grid.items():
        big = max(cs, key=lambda c: c['n'])
        # 주 덩어리 근처의 조각만 (옆 칸에서 넘어온 부스러기 제외)
        keep = [c for c in cs if c is big or c['n'] > 15]
        boxes[k] = dict(x0=min(c['x0'] for c in keep), x1=max(c['x1'] for c in keep),
                        y0=min(c['y0'] for c in keep), y1=max(c['y1'] for c in keep), cx=big['cx'],
                        bh=big['y1'] - big['y0'])
    return boxes

SRC = {
  'hrun6': 'assets/src/hrun6.png',   # 뒤·옆·앞 달리기/도약 (앞 영웅 시트와 같은 그림체)
  'hatk6': 'assets/src/hatk6.png',   # 찌르기·회전 베기·내려찍기·던지기
  'react6': 'assets/src/react6.png', # 영웅·슬라임·오거·임프 반응 6단계
}

def build():
    out_cells = []  # (sheet, row, col, rgba crop, base_offset)
    sheets = {}
    for name, path in SRC.items():
        rgba = clean(path); bx = cells(rgba)
        sheets[name] = (rgba, bx)
    # 칸 크기: 모든 프레임을 담는 공통 폭/높이 (행마다 발끝 기준선은 그 행 주 덩어리들의 아랫변 중앙값)
    frames = {}
    for name, (rgba, bx) in sheets.items():
        rows = sorted(set(k[0] for k in bx))
        for r in rows:
            ks = sorted(k for k in bx if k[0] == r)
            base = int(np.median([bx[k]['y1'] for k in ks]))
            for k in ks:
                b = bx[k]
                frames[(name, r, k[1])] = dict(b, base=max(base, b['y1']))
    PADW = max(int(max(abs(f['x0'] - f['cx']), abs(f['x1'] - f['cx']))) for f in frames.values()) + 4
    UP = max(int(f['base'] - f['y0']) for f in frames.values()) + 4
    CW, CH = PADW * 2, UP
    order = sorted(frames)
    COLS = 12; R = (len(order) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (COLS * CW, R * CH), (0, 0, 0, 0))
    atlas = {}
    for i, key in enumerate(order):
        name, r, c = key; f = frames[key]; rgba = sheets[name][0]
        x0 = int(round(f['cx'])) - PADW; y0 = f['base'] - UP
        crop = np.zeros((CH, CW, 4), np.uint8)
        sx0, sy0 = max(0, x0), max(0, y0); sx1 = min(rgba.shape[1], x0 + CW); sy1 = min(rgba.shape[0], y0 + CH)
        # 칸 밖(옆 프레임) 침범 방지: 이 프레임 상자 밖은 지운다
        part = rgba[sy0:sy1, sx0:sx1].copy()
        yy, xx = np.mgrid[sy0:sy1, sx0:sx1]
        inside = (xx >= f['x0'] - 2) & (xx <= f['x1'] + 2) & (yy >= f['y0'] - 2) & (yy <= f['y1'] + 2)
        part[~inside] = 0
        crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = part
        ox, oy = (i % COLS) * CW, (i // COLS) * CH
        sheet.paste(Image.fromarray(crop), (ox, oy))
        atlas.setdefault(f'{name}_r{r}', []).append([ox, oy, CW, CH])
    # 게임 화면은 저해상도(세로 240~360px)라 절반으로 줄여도 충분하다 (모바일 용량)
    SC = 0.5
    sheet = sheet.resize((int(sheet.width * SC), int(sheet.height * SC)), Image.LANCZOS)
    sheet.save('assets/h6.png', optimize=True)
    atlas = {k: [[int(v * SC) for v in b] for b in bs] for k, bs in atlas.items()}
    CW, CH = int(CW * SC), int(CH * SC)
    # 몸 높이 기준값(원본 px, 주 덩어리): 게임은 '그릴 몸 높이 × 칸높이/몸높이'로 칸을 그린다
    bh = lambda n, r, c: int(frames[(n, r, c)]['bh'] * SC)
    atlas['_m'] = dict(cell=[CW, CH],
                       hero=int(np.median([bh('hrun6', 2, c) for c in (0, 1, 2)])),
                       slime=bh('react6', 1, 3), ogre=bh('react6', 2, 3), imp=bh('react6', 3, 0))
    return atlas, (CW, CH)

if __name__ == '__main__':
    atlas, size = build()
    a = json.load(open('assets/atlas.json'))
    a['h6'] = atlas
    json.dump(a, open('assets/atlas.json', 'w'), separators=(',', ':'))
    print('cell', size, {k: len(v) for k, v in atlas.items()})
