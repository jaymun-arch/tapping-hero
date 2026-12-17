# 태핑히어로

단일 파일 웹게임(`index.html`) + PWA(`manifest.webmanifest`, `sw.js`, `icons/`).
배포: main에 push하면 두 곳에 자동 반영 — Vercel https://tapping-hero.vercel.app (메인), GitHub Pages https://jaymun-arch.github.io/tapping-hero/

## 게임 철학 (기능 추가 시 깨지 않기)
- 정해진 기술·정답 패턴 없음. 지금 두드린 묶음(멈출 때까지)만 그 순간의 공격이 됨.
- 전투력 = 독창성(나만의 리듬) × 일정함(얼마나 똑같이 재현). 키를 많이 쓰는 것보다 리듬이 핵심.
  세 살 아이가 키 하나로 일정한 리듬을 치면 연속기 쓰는 어른과도 겨룰 수 있어야 함.
- 같은 패턴은 언제나 같은 공격 연출. 게임 밖에서도 손끝으로 떠올리고, 자랑하고, 퍼뜨리고 싶게.
- 입력: 버튼판 3단계 — 1×2(7·8) / 2×2(+4·5) / 3×2(+1·2). 동시 입력 = 조합키. 노트북 U·I·J·K·M·,(쉼표).
  전환: 휴대폰은 화면을 좌우로 쓸기(오른쪽 = 버튼 많아짐), PC는 Space. 달리는 중엔 지금 판에 없는 키는 무시된다.
  아랫줄 키일수록 어렵고 위력 배율이 붙는다(`KEY_TIER`: 4·5 ×1.15, 1·2 ×1.3) — 묶음 위력·패턴 전투력·기본 타격에 모두 곱한다. 리듬이 핵심이라는 철학은 그대로: 배율은 보너스일 뿐이다.
- 그래픽: 사용자가 이미지 AI로 만든 1994 레트로 픽셀 스프라이트(`assets/`)를 사용. 코드 도형 그리기는 이펙트(참격·링·빔)만 남음.

## 모바일 세로 레이아웃
- 화면 = 위쪽 무대(`#stage`) + 아래쪽 불투명 버튼판(`#panel`). 무대는 `bottom:var(--panel-h)`이고, `--panel-h`는 ResizeObserver가 버튼판 높이를 재서 채운다.
- **버튼판 높이는 판(1×2·2×2·3×2)과 상관없이 고정**이다(`.kpad`의 `--pad-h: clamp(180px,32vh,300px)`, `grid-auto-rows:1fr`). 줄 수만 그 안에서 나눈다. 판마다 높이가 달라지면 쓸어 넘길 때 무대 비율이 틀어진다. 버튼에 `aspect-ratio`를 다시 주지 말 것: 고정 행 높이를 넘쳐 아래 줄이 화면 밖으로 잘린다(실제로 그랬다).

## 전리품(태핑함) 시스템
- `save.trophies[]`: 응축 100%로 포텐이 터진 패턴(`potential`)과 도장에서 전수받은 패턴(`acquire`)은 `addTrophy`로 영구 보관된다. `save.motifs`는 14개로 잘리지만 전리품은 80개까지 남고, 같은 패턴이 다시 터지면 같은 id의 전리품이 갱신된다(Lv·박자·전투력).
- 등급은 Lv로 정한다(`gradeOf`: 동·은·금·전설). 카드 배경색이 등급을 따른다.
- 태핑함(`#vault`, `openVault`)은 시작·일시정지·결과 화면에서 연다. 달리는 중(일시정지)에는 '시청'이 꺼진다 — 시청이 `run`을 갈아끼우기 때문이다.
- 시청(`watchTrophy`)은 `mode='watch'`, `run=newRun(true)`+`run.watch=true`로 무대에 허수아비 3마리를 세우고 `playRhythm`으로 박자를 치며 `swingTok`·`tokFx`, 끝에 `phraseAttack`을 그대로 돌린다. 끝나면 `endWatch`가 보관해 둔 이전 `run`·`mode`를 되돌리고 태핑함을 다시 연다. Esc로 중단 가능.
- 자랑은 기존 `shareMotif`를 그대로 쓴다. `shareFrom`으로 닫을 때 돌아갈 화면(기억 카드/태핑함)을 가른다.
- 예전 저장분은 켤 때 한 번 Lv≥1인 motif를 전리품으로 옮긴다(`let mode,run` 선언 뒤에서 — `addTrophy`가 `run`을 읽는다).

## 배경음악
- 외부 음원 없음. `music` 엔진이 Web Audio로 칩튠을 직접 친다(`musicStep`): Am–F–C–G 4마디 진행(`PROG`), 8마디 리드(`LEAD`, 16분음표 128칸), 베이스·아르페지오·킥/스네어/하이햇(노이즈 버퍼).
- 모드 둘: `battle`(달리기, BPM 126 + 웨이브당 7, 최대 178, 웨이브 2부터 아르페지오·3부터 16분 하이햇)과 `title`(시작·결과 화면, BPM 92, 드럼 없음).
- 브라우저 정책상 첫 터치 뒤에야 소리가 난다: 시작 화면의 첫 pointerdown에서 title 곡을 켠다. 일시정지면 `musicDuck`으로 1/4로 줄이고, 끄기는 HUD ♪ 버튼·일시정지 메뉴(`save.music`에 저장).
- 효과음(`sfx`)과 같은 AudioContext를 쓰며 음악은 `music.g`(0.6) 한 노드로 묶여 있다 — 볼륨 균형은 거기서 맞춘다.

## 수정 후
1. 브라우저 미리보기로 확인
2. `sw.js`의 CACHE 버전은 핵심 파일 목록을 바꿀 때만 올림 (네트워크 우선이라 평소엔 그대로 반영됨)
3. commit (작성자 jaymun-arch noreply) → `git push`

## 파일 편집 주의
- index.html은 LF 줄바꿈 유지. 파이썬으로 쓸 때 `open(..., newline="
")` (기본값은 CRLF로 바꿔 버림)

## 그림 자산 파이프라인
- 원본 시트: `assets/src/{h4dir,hact,hair,monsters,props,bg}.webp` (투명 배경, 라벨 글자 포함). hero.webp(구 4프레임 시트)는 더 쓰지 않음
- 영웅 시트: `build_hero.py`가 행·열 띠로 자동 분할 → atlas의 h4dir(4방향 이동·공격 10프레임), hact(14동작 8프레임), hair(탑다운 이동·공격 10프레임)는 이름→프레임 배열. 그릴 때는 `drawFrame(시트, 이름, 프레임, …)`
- 영웅 동작 선택은 drawHero(): 시점(heroView)·탑다운 여부(cam.h>2.7)·현재 동작(hero.act, playAct로 우선순위 재생)
- 자르기: scratchpad의 `build_atlas.py`에 각 조각의 상자 좌표가 적혀 있음 → `assets/{hero,monsters,props}.png`(라벨 지운 시트), `assets/bg1~3.png`(배경 3겹, 위쪽 페이드), `assets/atlas.json`(이름→[x,y,w,h])
- 게임은 `atlas.json`을 fetch한 뒤 `drawSpr(시트, 이름, x, 바닥y, 높이, 좌우반전, 알파)`로 그림. 단위: 높이는 월드 단위×원근 배율(p.s)
- 땅은 모드7 방식: `buildGround()`가 타일(dirt/borderL/borderR/grass)로 15×4 텍스처를 만들고 `drawGround()`가 화면 한 줄씩 원근 샘플링 (yaw 회전·lane 압축 포함)
- 하늘: bg1(하늘·구름) → 해/달·별 → bg2(산) → bg3(숲) 순서로 패럴랙스 띠. 시간대는 전체 오버레이(dusk/night)로 표현
- 새 그림을 추가하려면: 시트에 넣고 build_atlas.py의 BOX에 좌표 추가 → 실행 → 코드에서 이름으로 호출
- `assets/src`는 .vercelignore로 배포 제외
