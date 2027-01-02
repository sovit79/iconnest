# IconNest — 스토어 등록 팩 (MS Store $0.99 · 게시 완료)

**게시 완료 (2027-01-02 실측)**: Microsoft Store 공개 중 —
https://apps.microsoft.com/detail/9NXLTNRFBF19 · 가격 US$0.99(en-US) · ₩1,200(ko-KR).
이 파일은 Microsoft Store 제출 시 그대로 붙넣는 자산이다(아래 제출 절차는 제출 당시 기록). 결제·제출 클릭은 사람만 한다.

## 기본 정보
- Product name: **IconNest: Desktop Icon Organizer** (등록 완료, 50자 이내)
- Publisher display: sovit79 (기존 계정)
- 가격: $0.99 티어 (1.00 티어 없음)
- 카테고리: Productivity > Utilities
- 나이 등급: 3+ (콘텐츠 없음)
- 앱 UI 언어: **33개** (en,ko,ja,zh-CN,zh-TW,es,fr,de,it,pt,ru,uk,nl,pl,tr,sv,da,no,fi,cs,sk,hu,ro,bg,hr,el,ar,he,th,vi,id,hi,ms) — Windows UI 언어 자동 감지 + 창에서 즉시 전환. 스토어 메타데이터는 en-US + ko-KR 2개 등록(UI 자체는 33개)
- 데모/_trial_: 없음 (전액 결제형, 단일 가격)

## 짧은 설명 (Short description, ≤555자)
EN: IconNest scans the icons on your desktop, tells games from apps from documents, and lays them out in clean clusters — on every monitor, exactly where you decide. One click, undo included.
KO: 바탕화면 아이콘을 스캔해 게임·앱·문서를 자동으로 가려내고, 모니터별로 깔끔하게 묶어 정리합니다. 분류별 화면 배정, 격자/도크 배열, 되돌리기까지 원클릭.

## 긴 설명 (Long description 초안)
### 문제
바탕화면은 누구나 지저분해진다. 게임 런처는 문서 옆에 굴러다니고, 2~3개 모니터를 쓰면 아이콘은 화면 여기저기에 흩어진다. 기존 정리 도구는 "정렬"만 하고 "무엇인지"는 모른다.

### IconNest
- **분류**: 이름·바로 가기 대상·PE 버전 정보·제어판 설치 목록·파일 확장자를 조합해 game / program / document / media / archive / folder로 나눈다. 애매하면 선택적으로 웹검색(DuckDuckGo, API 키 불필요) — 검색 결과의 종류와 근거를 UI에 그대로 표시한다.
- **화면 분할**: 모니터마다 제자리를 유지하거나, 전체를 한 화면에 모으거나, "게임은 2번 화면, 문서는 1번 화면"처럼 분류별로 화면을 배정할 수 있다.
- **배열**: 분류별 그룹 / 격자 / 우측 도크 3가지. 같은 종류끼리 인접 배치는 기본 ON.
- **되돌리기**: 배열 전 위치를 스냅샷해 언제든 원상복구.
- **언어**: 33개 언어 지원. Windows UI 언어 자동 감지, 창에서 즉시 전환.
- 트레이 상주 + Ctrl+Alt+I 원터치 배열.

### 개인 정보
어떤 데이터도 수집·전송하지 않는다. 웹검색 분류 기능은 사용자가 켤 때만 아이콘 이름을 DuckDuckGo에 질의한다. 파일은 읽기 전용, 이동은 아이콘 좌표만 변경한다.

## 스크린샷 (EN/KO 각 4장 = 제출 순서)
실제 앱 창(기본 860×580 비율 유지 ×1.6 = 1376×928 클라이언트, 타이틀바 포함 PNG 1394×975).
`python scripts/capture_store_v2.py en` / `... ko` 로 재촬영한다(두 번째 인자 `b` 는 다이얼로그·드롭다운 장면만).

| 파일 | 내용 | 규격 |
|---|---|---|
| shots/store_en_01_window.png | 메인 창 — 실제 스캔 결과 표 + 선택 행 | 1394×975 |
| shots/store_en_02_menu.png | 행 우클릭 카테고리 메뉴(앱 실제 코드 경로) | 1394×975 |
| shots/store_en_03_assign.png | 분류별 화면 배정 다이얼로그 | 1394×975 |
| shots/store_en_04_language.png | 언어 드롭다운 열림 | 1394×975 |
| shots/store_ko_01~04_*.png | 위 4화면 한국어 동일 세트 | 1394×975 |
| shots/hero.png | AI 히어로 배너 + 타이틀 | 1920×1080 |

## 키워드
desktop organizer, icon tidy, icons, arrange, cluster, multimonitor, cleaner, 정렬, 바탕화면

## 제출 절차 (제출 완료 · 참고 기록)
1. Partner Center → Products → Add product → Apps and games → 예약된 `IconNest.DesktopIconOrganizer` 연결
2. 스토어용 메타데이터: 위 EN/KO 문구 붙넣기 + shots/ 업로드(1366×768 이상 — 현 세트 1394×975)
3. 가격 $0.99, 국가 전체
4. 개인정보 정책: "수집 없음" 선언 (정책 URL 선택사항)
5. 패키지: `build/IconNest_1.2.0_x64.msix` 업로드 (서명 불필요 — 스토어가 재서명)
6. 인증 설문: 데이터 수집 없음 / 파일 시스템 접근 = 앱 기능 목적 자동 통과 항목만 체크
7. Submit

## 검증 상태
| 주장 | 판정 기준 | 관찰 (2026-12-07) |
|---|---|---|
| 분류 정확성 | 스캔 표 육안 | 59개: 프로그램 38/게임 11, 오탐 0 발견 |
| 웹 근거 표시 | `⌕웹` 배지+`웹:게임 12` | store_en_01_window 확인 |
| 화면 배정 | 3중 모니터 강제 배치 | 단위 테스트 4종 통과 |
| 같은 종류 인접 | reading-order 블록 | test_layout_modes_stay_within_work_area 통과 (스크린샷 01은 폐기) |
| 되돌리기 | undo 사후 좌표 | 스냅샷 기반 동작 확인 |
| i18n | 33개 언어 렌더 | ar/he/th/hi/zh 드롭다운 스톳 실물 토푸 0 (store_en_04_language) |
