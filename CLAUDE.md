# 태핑히어로

단일 파일 웹게임(`index.html`) + PWA(`manifest.webmanifest`, `sw.js`, `icons/`).
배포: main에 push하면 두 곳에 자동 반영 — Vercel https://tapping-hero.vercel.app (메인), GitHub Pages https://jaymun-arch.github.io/tapping-hero/

## 게임 철학 (기능 추가 시 깨지 않기)
- 정해진 기술·정답 패턴 없음. 지금 두드린 묶음(멈출 때까지)만 그 순간의 공격이 됨.
- 전투력 = 독창성(나만의 리듬) × 일정함(얼마나 똑같이 재현). 키를 많이 쓰는 것보다 리듬이 핵심.
  세 살 아이가 키 하나로 일정한 리듬을 치면 연속기 쓰는 어른과도 겨룰 수 있어야 함.
- 같은 패턴은 언제나 같은 공격 연출. 게임 밖에서도 손끝으로 떠올리고, 자랑하고, 퍼뜨리고 싶게.
- 입력: 7·8·4·5 (2×2), 동시 입력 = 조합키. 노트북 U·I·J·K.
- 그래픽 고도화는 나중. 기본 틀 우선.

## 수정 후
1. 브라우저 미리보기로 확인
2. `sw.js`의 CACHE 버전은 핵심 파일 목록을 바꿀 때만 올림 (네트워크 우선이라 평소엔 그대로 반영됨)
3. commit (작성자 jaymun-arch noreply) → `git push`

## 파일 편집 주의
- index.html은 LF 줄바꿈 유지. 파이썬으로 쓸 때 `open(..., newline="
")` (기본값은 CRLF로 바꿔 버림)
