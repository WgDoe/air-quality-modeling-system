# CMAQ 문서 읽는 순서 (2026-12-11)

> **설치·컴파일과 CASE 실행을 나눠 기록한다.** 01은 새 시스템에서 한 번(또는 메커니즘·소스·라이브러리·격자를 바꿀 때만) 따르는 설치 문서다. 02는 CASE가 바뀔 때마다 반복하는 실행 문서다. 03은 자료가 없는 부분의 처리와 개선 과제다. 기상(MCIP)과 배출량(SMOKE·MEGAN) 입력은 각 폴더 문서에서 만들고, 이 폴더는 그 입력으로 CCTM을 돌리는 단계부터 다룬다.

| 순서 | 문서 | 구분 | 읽는 목적 | 상태 |
|---|---|---|---|---|
| **01 필수(설치)** | [CCTM 구축 가이드](01_CCTM_Installation_Guide.md) | 설치·컴파일·공용 입력 | CCTM `cb6r5_ae7_aq`·`m3dry` 빌드, EPA 벤치마크 실행·참조 비교, ICON·BCON 빌드(§8.1), CAMS 다운로드·변환 도구 설치(§9.1·9.2), 해양 파일 4개 도메인 × 12개월 생성(§9.3) | 완료 (2026-12-10) |
| **02 필수(CASE)** | [부산 CMAQ 실행 가이드](02_Busan_CMAQ_Case_Run_Guide.md) | CASE 실행 | CAMS 다운로드 → 27KM ICON·BCON 변환 → 실행 스크립트 생성(공식 스크립트 사본) → 27KM CCTM → 09·03·01KM ICON·BCON(공식 regrid)·CCTM → 결과 확인 | `TEST_20260901` 4개 도메인 × 2일 정상 종료 (2026-12-11) |
| **03 필수(검토)** | [자료 한계·개선 과제](03_Busan_CMAQ_Limitations_and_Improvements.md) | 한계·개선 | CAMS에 없는 물질, OMI·해양 자료, 끈 과학 옵션, 배출 물질 대응, MCIP 시작 시각에 대한 처리와 CMAQ 내부 처리, 개선 과제 14개 | 작성 (2026-12-11) |

## 현재 작업 재개 위치

- **완료(2026-12-10~11):** 부산 `TEST_20260901` 27 → 09 → 03 → 01KM CCTM 2일 실행. 4개 도메인 모두 프로세서 로그 8/8 정상 종료, NaN 없음, 계산 시간 합계 약 12시간 50분(4코어)([02 §5~7](02_Busan_CMAQ_Case_Run_Guide.md)). 목적은 시스템이 끝까지 오류 없이 도는지 확인하는 것이며 관측 비교는 하지 않았다.
- **202601 진행 기록(2026-12-30):** 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. [현재 상태](../operations/CMAQ_CASE_STATUS.md).
- **다음:** 2026년 월별 계산 — CCTM 첫날 01 UTC 시작 확정, 2일차 00 UTC 경계·재시작 검증, OMI 갱신, 스핀업·월 경계 연결·디스크 관리, 연속 실행 자동화([03 §7](03_Busan_CMAQ_Limitations_and_Improvements.md)). CMAQ-ISAM 빌드는 Phase 7.
- **파일:** [files/](files/)에 벤치마크 실행 스크립트 패치, CAMS 다운로드(`download_cams.py`)·변환(`cams2cmaq_icbc.py`), 해양 DMS 추가(`add_dms_to_ocean.py`)와 원본 해양 파일(`ocean/orig/`), 실행 스크립트 생성기(`mk_cctm.py`, `mk_icbc.py`)와 BCON 보조 스크립트(`bcon_add_00z.py`)가 있다. MD5는 [`files/md5sum.txt`](files/md5sum.txt).

> 번호는 **읽는 순서**를 의미하며 모델 실행의 Phase 번호와는 별개입니다. `files/`는 설치·실행용 파일이므로 문서 순서에 포함하지 않습니다.
