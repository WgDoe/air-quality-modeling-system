# CMAQ CCTM / ISAM: 현재 Case 실행 상태

> 기준: 2026-12-11. 사용자 제공 `cmaq_busan_run_docs_20261211_v2.zip`에 기록된 부산 `TEST_20260901` 실행 결과에 근거한다. 저장소에는 기존 상세 실행 절차가 남아 있으며, v2의 상세 문서 및 신규 실행 파일·원본 자료 전체 반영은 별도 필요하다.

## 완료된 항목

- CMAQ 5.5 CCTM `cb6r5_ae7_aq`·`m3dry` 빌드, EPA 12NE3 공식 벤치마크 2일 정상 종료 및 gcc 참조 비교 완료([설치 가이드](../cmaq/01_CCTM_Installation_Guide.md)).
- WRF/WPS, MCIP 4도메인 테스트 완료; 34개 연직층 및 입력 정합성 확인 기록.
- CAPSS 2023 국내 4부문·4도메인, HTAP v3.2 국외 27·09·03KM 각 8개 묶음 및 01KM 제외, 공식 병합 완료([SMOKE 06](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)).
- MEGAN 3.2 CT3·EFMAP·LDF 생성 및 운영 LDF 동일성 확인. 생물성 부문을 SMOKE에서 제외하고 CCTM inline MEGAN 연결·시험 실행 완료. 실제 식생배출량 정량 진단은 별도 필요.
- ICON·BCON 빌드(12-08), CAMS 다운로드(12-09), 27KM CAMS 초기·경계조건 변환, 하위 도메인 공식 ICON·BCON regrid.
- **4개 도메인 CCTM 시험 정상 종료(12-10~11)**: 27→09→03→01KM, 2026-08-31 01 UTC~09-02 00 UTC, 47시간(48개 시각 기록), 4코어(2×2), 32/32 프로세서 로그 정상 종료, NaN 없음. 국내외 병합 배출·점오염원 inline·MEGAN 3.2·해양 DMS 입력 연결. 계산시간 46,060초, 출력 63.2GB(제공 문서 기록). 

## 남은 작업

- 스핀업 포함 모델링, 관측 비교 및 실제 식생배출량·과학 옵션 정량 평가.
- MCIP 00 UTC 시작 및 장기 연속 실행, 자료 보존·삭제 기준, 디스크 관리.
- CMAQ-ISAM 빌드·벤치마크·기여지역 및 배출원 태그 설정과 실제 적용.
- 상세 v2 문서, 실행 성공 버전의 신규 Python 스크립트·체크섬 및 해양 NetCDF 원본의 저장소 전체 반영.

관련 문서: [전체 진행상태](../../README.md), [CMAQ 문서 목차](../cmaq/00_README_First.md), [부산 실행 가이드](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), [MEGAN](../megan/01_MEGAN32_Input_Preprocessing_Guide.md).

**시험 정상 종료와 과학적 성능 검증을 구분한다. 검증되지 않은 명령을 성공 절차로 기록하지 않는다.**
