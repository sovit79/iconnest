<p align="center"><img src="docs/images/banner.png" alt="IconNest — 흩어진 바탕화면 아이콘을 검색·분류 엔진이 모니터별 격자로 정리" width="100%"/></p>

<h1 align="center">IconNest — 바탕화면 아이콘 분류·정리 앱</h1>

<p align="center">
  <a href="README.md">한국어</a> ·
  <a href="README.en.md">English</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows-0ea5e9" alt="Platform: Windows"/>
  <img src="https://img.shields.io/badge/license-Proprietary-22d3ee" alt="License: Proprietary"/>
  <img src="https://img.shields.io/badge/languages-33-f59e0b" alt="33 UI languages"/>
  <a href="https://github.com/sovit79/iconnest/releases"><img src="https://img.shields.io/github/v/release/sovit79/iconnest?color=FF8C1A&label=release" alt="Release"/></a>
</p>

Windows 바탕화면의 아이콘을 **실제 ListView를 읽어서** 스캔하고, 게임/프로그램/문서/미디어/압축/폴더로 자동 분류한 뒤, 모니터별로 깔끔하게 묶어 배치한다. 파일은 이동하지 않고 아이콘 좌표만 움직인다. 되돌리기는 항상 가능.

> **💜 응원은 $0.99로** — 설치 파일은 이 저장소 [릴리스](https://github.com/sovit79/iconnest/releases)에서 **누구나 무료로** 내려받을 수 있다. 써 보고 만족했다면 [Microsoft Store에서 $0.99 구매](https://apps.microsoft.com/detail/9NXLTNRFBF19)로 응원해 줬으면 좋겠다. 유료·무료 기능이 100% 동일하고, 구매는 오직 개발과 업데이트의 원동력이 된다.

- Microsoft Store: https://apps.microsoft.com/detail/9NXLTNRFBF19 *(승인 완료 후 활성)*
- 홈페이지: https://sovit79.github.io/iconnest/ · 소개 글: https://gridtile.xyz/iconnest.html
- 개인정보 처리방침: https://gist.github.com/sovit79/3b83b223400a22b45cf51ac18502532e (원문 `docs/PRIVACY_POLICY_KO.md`)
- 릴리스(설치 파일, 무료): https://github.com/sovit79/iconnest/releases

## ⬇️ 다운로드 · 설치 (Windows 10/11 x64)

| 파일 | 크기 | 언제 쓰나 |
|---|---|---|
| **[IconNest-Setup-1.2.1.exe](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest-Setup-1.2.1.exe)** | 15.7 MB | 일반 설치 — 권장 |
| [IconNest_1.2.1_x64.msix](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest_1.2.1_x64.msix) | 21.0 MB | MSIX(앱 패키지)가 필요할 때 |

1. exe를 받아 실행한다. SmartScreen 경고가 뜨면 **추가 정보 → 실행** (설치 파일 서명 인증서가 아직 초기(자체 서명)라 경고가 뜨는 것이 정상)
2. 설치 창에서 Next → Install. 사용자 폴더 `%LOCALAPPDATA%\Programs\IconNest`에 설치되고 **관리자 권한은 필요 없다**
3. 실행 후 **Ctrl+Alt+I** 또는 트레이 아이콘 우클릭 → 지금 정리

체크섬 확인 (PowerShell):
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\IconNest-Setup-1.2.1.exe" -Algorithm SHA256
# 94cfc21baff5188140d83abb1c29b1b1445f7a2ad451ffb51e42b10bea8ceb61
```

## ☕ 후원 (Solana)

```
7ezFFRe8fvEPPFySXcgUZoh9sHWN7De7gDCEVceVgDGm
```

SOL·USDC·USDT 모두 이 주소 하나로 받는다 (SPL 네트워크). **SPL 외 네트워크로 보내면 회수 불가**이며, 이 주소와 다른 주소를 요구하는 사람은 전부 사기다. 스토어 구매가 가장 좋은 후원, 코인은 그 다음이다.

## 스크린샷

<p align="center"><img src="shots/hero.png" alt="IconNest 히어로" width="900"/></p>

| 분류된 바탕화면 (게임·프로그램·문서 컬럼) | 메인 창 (근거 컬럼 + ⌕웹 배지) |
|---|---|
| <img src="shots/store_01_desktop.png" alt="정리된 바탕화면" width="460"/> | <img src="shots/store_02_window.png" alt="메인 창" width="460"/> |
| **화면 분할 배정 다이얼로그** | **33개 언어 실시간 전환** |
| <img src="shots/store_03_assign.png" alt="화면 배정" width="460"/> | <img src="shots/store_04_language.png" alt="언어 선택" width="460"/> |

## 왜 기존 도구와 다른가

| | 정렬 도구 | IconNest |
|---|---|---|
| 아이콘 "무엇인지" 판단 | ✕ (이름/확장자만) | ✓ PE 버전정보 + 설치 레지스트리 + 대상 경로 + 웹검색 |
| 게임 vs 런처 구분 | ✕ | ✓ (Steam 클라이언트=프로그램, steam://게임=게임) |
| 멀티모니터 전략 | 단순 격자 | 자동 유지 / 한 화면 집결 / **분류별 화면 배정** |
| 근거 투명성 | 없음 | 분류 근거 컬럼 (규칙/캐시/웹 + 승수), `⌕웹` 배지 |
| 되돌리기 | 제한적 | 전체 스냅샷 기반 |
| 언어 | — | **33개 언어** UI, OS 언어 자동 감지, 실시간 전환 |

```
스캔 → 분류(캐시) → [웹검색 보강] → 화면/배열 결정 → 적용 → (되돌리기)
```

## 구조

```
launcher.py            진입점 (PyInstaller용)
iconnest/
  desk.py              SHELLDLL_DefView → SysListView32 원격 읽기/쓰기 (VirtualAllocEx)
  resolve.py           데스크톱 실제 폴더 2곳(CSIDL 0x0+0x19) → 이름→경로 매칭
  win.py               PE 버전정보(FileVersion.dll), 설치 레지스트리 → 게시자 DB
  classify.py          규칙 → 웹검색(DDG, 키 불필요) → 캐시(categories.json, 출처 보존)
  layout.py            격자/그룹/도크, 화면 분할(assign_monitors_forced), 같은 종류 클러스터
  pipeline.py          scan/apply_layout/undo — Explorer 스냅 격자 보정 포함
  i18n.py              33개 언어 테이블, LANGID 자동 감지, 스크립트 폴백
  tray.py              트레이+전역 단축키(Ctrl+Alt+I), ctypes 순수 구현
  app.py               tkinter GUI (다크, 색상분류 표, 화면 배정 다이얼로그)
```

## 빌드

```powershell
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean IconNest.spec   # dist\IconNest
"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" installer\iconnest.iss      # build\IconNest-Setup-1.2.0.exe
makeappx pack /d build\stage /p build\IconNest_1.2.0_x64.msix /o            # 스토어 업로드용(무서명)
```

## 함정 (실전 검증)

1. **아이템 좌표는 ListView 클라이언트 공간** — 모니터 work rect에서 `GetWindowRect(listview)` 원점을 빼야 올바른 모니터에 배정된다.
2. **Explorer의 align-to-grid는 좌표 하드 스냅 + 점프 보정 진동**. 임의 좌표 반복 보정은 실패한다. 전부 하단으로 대피 → 앵커 노드 1개 읽기 → 대상 좌표를 노드 격자로 스냅 → 빈 노드 기록 = 정확 착지.
3. **LVS_AUTOARRANGE를 먼저 꺼야** 이동이 되돌아가지 않는다.
4. 트레이 스레드 wndproc은 실제 메서드여야 한다 (`_wnd`). 존재 없는 참조는 스레드만 조용히 죽는다.
5. `ctypes.wintypes`에 `MONITORINFOEXW`·`UINT_PTR` 없다. 핸들/메모리 반환은 restype를 `c_void_p`로 선언 안 하면 ASLR 주소에서 터진다 — 한 번 되고 한 번 안 되는 최악의 형태.
6. 게시자 부분 문자열 토큰 지뢰 ("ea"가 삼성 프린터를 잡는다). 사전 경계/긴 토큰만. 규칙을 바꾸면 categories.json을 삭제해 캐시 오염을 풀 것.
7. Inno: 언어별 `[Tasks:english]` 분기보다 `[CustomMessages]` + `{cm:}`가 안전하다 (공통 섹션의 task 참조 검증 문제).

## 검증 — 성공 판정은 결과물로만 (2026-12-07)

| 주장 | 통과 조건 | 관찰 |
|---|---|---|
| 스캔 | 59개 라이브 아이콘 | 58 배열 + 휴지통(시스템) 제외 정상 |
| 웹 근거 표시 | `⌕웹` 배지 + `웹:게임 12` | 스크린샷 rv_raw_02 확인 |
| 화면 분할 | 3 모니터 강제/배정 시나리오 | 단위 테스트 4종 통과 |
| 같은 종류 인접 | reading-order 연속 블록 | 1열=게임, 2열=게임→앱, 폴더/압축 후행 |
| 정확 배치 | 기록 좌표 vs 라이브 좌표 | 56/56 드리프트 0 (노드 스냅 후) |
| i18n | 33개 언어 드롭다운 렌더 | store_05 실물: ar/he/th/hi/zh 토푸 0 |
| 설치 게이트 | `/VERYSILENT` → 실행 → 창 클래스 | Installed exe 실행 확인 |

## 스토어 & 라이선스

등록 자산과 제출 절차는 [STORE.md](STORE.md). 코드는 독점 라이선스(All rights reserved) — 소스는 열람·참고용으로만 공개한다. 복사·수정·재배포·재판매·파생물 제작은 서면 허가 없이 금지한다. **IconNest이라는 이름과 Microsoft Store 유료 목록은 코드와 별개다.** 쓰다가 마음에 들었다면 스토어에서 한 번 사 주세요.

관련 프로젝트: [GridTile](https://github.com/sovit79/gridtile) · [session-tracker](https://github.com/sovit79/session-tracker)
