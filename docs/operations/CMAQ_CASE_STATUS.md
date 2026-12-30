# CMAQ CCTM / ISAM: 현재 Case 실행 상태

> 기준: 2026-12-31. 과거 Noah 시험은 부산 `TEST_20260901` 서버 실행 기록(2026-12-10~11)에 근거한다. 실행 절차와 명령은 [CMAQ 02](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), 설치·공용 입력은 [CMAQ 01 §9](../cmaq/01_CCTM_Installation_Guide.md#cams-tools), 자료 한계와 개선 과제는 [CMAQ 03](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md)에 있다.

## 표준 FNL/PX 진행상황

2026-12-24: `202601` OBSGRID d01~d04·PX real.exe·PX WRF 1050시간 및 MCIP 4개 도메인 정상 종료(stamp `2025122001`, 1050개 시각). FNL 재현은 PX·날림먼지 Y, GFS 예보는 Noah·날림먼지 N, MEGAN 3.2/YL95 공통 유지. 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. [WRF 완료 기록](../wrf/WRF_WPS_Installation_Guide.md#wrf-run-record), [MCIP 후속 검증](MCIP_CASE_RUN.md).

CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함). 2026년 전체 기간은 월별 CASE로 실행하여 기존 CMAQ 4.7.1 및 관측과 비교한다. 2월 이후 완료 상태는 미확인. [CMAQ §12](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).

**첫날 시험:** 2026-12-31 제공 서버 기록: 2025-12-20 01 UTC~12-21 00 UTC 27KM PX CCTM 정상 종료(23시간, PE 4개, 9,674초). 기존 연결 실행은 미생성 MEDIA_CONC를 필수 검사하여 중단됐으며, 사용자 수정판에서 기존 출력 검사 통과. 09·03·01KM 연결, 2일차 재시작 및 추가 보완판의 서버 실행은 미검증. [CMAQ §12.4](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).

## 과거 Noah 시험 완료 항목

- CMAQ 5.5 CCTM `cb6r5_ae7_aq`·`m3dry` 빌드, EPA 12NE3 공식 벤치마크 2일 정상 종료 및 gcc 참조 비교 완료([설치 가이드](../cmaq/01_CCTM_Installation_Guide.md)).
- WRF/WPS, MCIP 4도메인 테스트 완료; 34개 연직층 및 입력 정합성 확인 기록.
- CAPSS 2023 국내 4부문·4도메인, HTAP v3.2 국외 27·09·03KM 각 8개 묶음 및 01KM 제외, 공식 병합 완료([SMOKE 06](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)).
- MEGAN 3.2 CT3·EFMAP·LDF 생성 및 운영 LDF 동일성 확인. 생물성 부문을 SMOKE에서 제외하고 CCTM inline MEGAN 연결·시험 실행 완료. 실제 식생배출량 정량 진단은 별도 필요.
- ICON·BCON 빌드(12-08), CAMS 다운로드(12-09), 27KM CAMS 초기·경계조건 변환, 하위 도메인 공식 ICON·BCON regrid.
- **4개 도메인 CCTM 시험 정상 종료(12-10~11)**: 27→09→03→01KM, 2026-08-31 01 UTC~09-02 00 UTC, 47시간(48개 시각 기록), 4코어(2×2), 32/32 프로세서 로그 정상 종료, NaN 없음. 국내외 병합 배출·점오염원 inline·MEGAN 3.2·해양 DMS 입력 연결. 계산시간 46,060초, 출력 63.2GB([CMAQ 02 §6~8](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md)).

## 남은 작업

- 스핀업 포함 모델링, 관측 비교 및 실제 식생배출량·과학 옵션 정량 평가.
- 첫날 09·03·01KM 및 2일차 4도메인 연결, 00 UTC BCON 및 CCTM 재시작, DUSTEMIS 실제 배출·정량 진단, 자료 보존·삭제·디스크 관리 검증.
- CMAQ-ISAM 빌드·벤치마크·기여지역 및 배출원 태그 설정과 실제 적용.
- 개선 과제 전체 목록과 우선순위: [CMAQ 03 §7](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md).

관련 문서: [전체 진행상태](../../README.md), [CMAQ 문서 목차](../cmaq/00_README_First.md), [부산 실행 가이드](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), [자료 한계·개선 과제](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md), [MEGAN](../megan/01_MEGAN32_Input_Preprocessing_Guide.md).

**시험 정상 종료와 과학적 성능 검증을 구분한다. 검증되지 않은 명령을 성공 절차로 기록하지 않는다.**
