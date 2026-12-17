# 태핑히어로

단일 파일 웹게임(`index.html`) + PWA(`manifest.webmanifest`, `sw.js`, `icons/`).
배포: main에 push하면 두 곳에 자동 반영 — Vercel https://tapping-hero.vercel.app (메인), GitHub Pages https://jaymun-arch.github.io/tapping-hero/

## 게임 철학 (기능 추가 시 깨지 않기)
- 정해진 기술·정답 패턴 없음. 지금 두드린 묶음(멈출 때까지)만 그 순간의 공격이 됨.
- 전투력 = 독창성(나만의 리듬) × 일정함(얼마나 똑같이 재현). 키를 많이 쓰는 것보다 리듬이 핵심.
  세 살 아이가 키 하나로 일정한 리듬을 치면 연속기 쓰는 어른과도 겨룰 수 있어야 함.
- 같은 패턴은 언제나 같은 공격 연출. 게임 밖에서도 손끝으로 떠올리고, 자랑하고, 퍼뜨리고 싶게.
- 입력: 7·8·4·5 (2×2), 동시 입력 = 조합키. 노트북 U·I·J·K.
- 그래픽: 사용자가 이미지 AI로 만든 1994 레트로 픽셀 스프라이트(`assets/`)를 사용. 코드 도형 그리기는 이펙트(참격·링·빔)만 남음.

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
