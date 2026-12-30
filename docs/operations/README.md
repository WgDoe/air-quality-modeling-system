# CMAQ 운영 문서: 설치와 Case 실행 분리

> 문서 기준: 2026-12-31 (202601 PX CCTM 첫날 27KM 시험 기록 반영). **이 페이지는 기존 검증 문서로 이동하는 운영 목차**이다. 실제 프로그램 명령과 파일 내용은 각 원문을 우선한다. 문서 구조 개편 자체는 모델 재실행이나 검증을 뜻하지 않는다.

**SMOKE·CMAQ 공식 스크립트 기반 반복 실행 원칙:** [공식 스크립트 CASE 재현 가이드](OFFICIAL_SCRIPT_CASE_WORKFLOW.md) — 기존 Python 병합 결과와 공식 SMOKE 병합은 구분합니다. CMAQ CCTM·ICON·BCON은 공식 스크립트의 CASE 사본으로 실행하며, 확정된 명령은 [CMAQ 02](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md)에 있습니다(27KM CAMS 변환만 공식 도구가 없어 별도 프로그램).

## 1. 어느 문서부터 읽어야 하나?

| 목적 | 읽을 문서 | 실행 시점 |
|---|---|---|
| 새 Linux 장비에 재구축 | [설치·컴파일 안내](INSTALLATION_INDEX.md) | 최초 구축, 버전·라이브러리·패치 변경 시 |
| 기상 Case 변경 | [WRF/WPS/OBSGRID 반복 실행](WRF_WPS_CASE_RUN.md) | 새 기간·격자·기상 설정 |
| 표준 OBSGRID·PX CASE | [OBSGRID·PX 실제 CASE 가이드 §15~21](../wrf/WRF_WPS_Installation_Guide.md#px-case-run) | 관측·WPS·OBSGRID·PX WRF·MCIP 완료(12-24), 후속 CCTM 날림먼지 검증 예정 |
| CMAQ 기상장 생성 | [MCIP 반복 실행](MCIP_CASE_RUN.md) | WRF 출력·기간·영역 변화 |
| 국내/국외/식생 배출량 | [배출량 반복 실행](EMISSIONS_CASE_RUN.md) | 배출 인벤토리·기간·영역·시나리오 변경 |
| CCTM 수행 | [부산 CMAQ CASE 실행 가이드](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md) | 기간·기상·배출·IC/BC 변경 (과거 Noah 4개 도메인 시험 완료, 2026-12-11; 202601 PX 27KM 1시간 성공, 4도메인 연계 미검증). ISAM은 [CMAQ 실행 상태](CMAQ_CASE_STATUS.md) |

**설치·컴파일된 공통 바이너리는 Case마다 다시 빌드하지 않는다.** 다만 소스 패치, 빌드 설정·화학기작·라이브러리 ABI를 바꿨다면 적절한 범위의 재컴파일과 검증이 필요하다.

## 2. 현재 확인된 진행상태 (원문 기록 기준)

| 구성 요소 | 상태 | 근거 |
|---|---|---|
| WRF 4.5.1 / WPS 4.5 | 부산 4도메인 반복 실행 완료 기록 | [과거 Noah 검증 부록 B](../wrf/WRF_WPS_Installation_Guide.md#legacy-noah-case) |
| 표준 OBSGRID / PX (12-24 완료) | 설치·1월 지상관측 176/176·WPS 704개·OBSGRID d01~d04·PX real.exe·WRF 1050시간 완료. GFS 예보는 Noah 유지 | [WRF §12](../wrf/WRF_WPS_Installation_Guide.md#obsgrid-install), [§15~21](../wrf/WRF_WPS_Installation_Guide.md#px-case-run) |
| MCIP 5.5 | 과거 Noah 4격자 일치 확인; `202601` PX 4도메인 NORMAL TERMINATION(12-24), stamp `2025122001` | [MCIP §10.9](../mcip/MCIP_Installation_Guide.md#px-mcip-case) |
| SMOKE 5.3 | 공식 예제 성공; CAPSS 2023 점·면·이동·바다 × 4도메인 완료(과거 시험 기록); 202601 국내·HTAP·병합 완료(12-27, 176개 QA) | [SMOKE 04 §9](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |
| 국외 HTAP_v3.2 | 2020 연간 flux, 27·09·03KM에서 각 8묶음 실행 완료(기존 사용자 기록); 01KM 제외 | [SMOKE 05](../smoke/05_HTAP_v32_Reproduction_Checklist.md) |
| MEGAN 3.2 | 부산 4도메인 CT3·EFMAP·LDF 입력 생성 및 재현 확인 기록; CCTM inline 연결·실행 완료(2026-12-10) | [MEGAN §7–9](../megan/01_MEGAN32_Input_Preprocessing_Guide.md) |
| CMAQ 5.5 CCTM | `cb6r5_ae7_aq` 빌드·EPA 12NE3 벤치마크 2일 정상 종료·gcc 참조 비교 완료. 부산 `TEST_20260901` 27·09·03·01KM × 2일 정상 종료(2026-12-10~11, 27KM CAMS 초기·경계, 하위 도메인 공식 regrid); 신규 202601 CAMS ICBC·PX 27KM 1시간 성공(12-30), 첫날 23시간 정상 종료(12-31 제공 기록); 하위 연결·2일차·실제 날림먼지 검증 예정 | [CCTM 구축 가이드](../cmaq/01_CCTM_Installation_Guide.md), [부산 CASE 실행](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), [자료 한계·개선 과제](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md) |
| 국내외 배출량 병합 | SMOKE 5.3 공식 병합(`mrggrid`) 4도메인 × 2일 완료, 부문 합계 일치(2026-11-24~25). CCTM 메커니즘 `cb6r5_ae7_aq` 확정 | [SMOKE 06](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md), [03 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism) |
| ISAM | 미완료/미검증 | [저장소 README](../../README.md) |

'완료'는 **기존 문서와 제공된 실행기록의 상태 표시**이며 이번 개편에서 실행 서버의 로그나 netCDF를 독립 재검증한 뜻이 아니다.

## 3. Case 변경 시 재실행 결정

1. **변경 입력 확인**: 기간(UTC), WRF domain/grid, 기상자료, 배출원·기준연도, 시간·화학종 프로파일, MEGAN 입력, CCTM 화학기작·IC/BC·태그를 기록한다.
2. **입력 의존성 확인**: 기존 산출물의 날짜·영역·수직층·화학종·파일 내용이 새 Case와 동일하면 재사용할 수 있다. 단순 파일 존재만으로 재사용 판정하지 않는다.
3. **최초 영향 단계부터 재실행**: 기상변경은 필요한 WPS/OBSGRID/WRF → MCIP, 그 기상자료에 의존하는 SMOKE/MEGAN 처리 → CCTM; 배출량만 변경한 경우 해당 부문 전처리 → 병합 → CCTM. 태깅·IC/BC 변경 시 관련 CCTM/ISAM 입력을 다시 만든다.
4. **이전 결과 격리**: 실행 전 기존 결과·로그를 백업해 새 실행과 섞이지 않게 한다. 원문에서 삭제 명령을 실행하기 전 반드시 Case 경로 확인.
5. **완료 검사**: 정상 종료 메시지, 요청 시각 범위, GRID/ROWS/COLS/LAYS, 배출 종 및 단위, 합계·음수/결측·중복 계상 여부를 검증한다.

| 무엇을 바꿨나 | 가장 앞서 확인할 실행 단계 | 참고 |
|---|---|---|
| 분석 날짜만 바뀜 | 필요한 FNL/WPS/WRF 데이터 확보부터; 기존 기상파일이 해당 기간을 완전히 포함하면 재사용 검토 | 기간만 바뀌었다고 무조건 WRF 재실행하지 않음 |
| WRF 물리 설정·입력기상 변경 | WRF, 필요 시 WPS·OBSGRID → MCIP → 기상 의존 배출 전처리 → CCTM | physics 옵션에 따라 추가 runtime 테이블 필요 |
| 도메인·격자 변경 | WPS geogrid부터 재검토 → WRF/MCIP → 공간할당·MEGAN 입력 → CCTM | 모든 GRIDDESC 일치 확인 |
| CAPSS 원자료·배출계수 변경 | 국내 입력 생성/SMOKE 해당 부문부터 → 병합(06 §6) | 다른 부문은 입력 불변이면 유지 |
| 종분배 프로파일 변경 | 해당 부문 SMOKE 전체 재실행 → 병합 | 예: 2026-11-25 국내 `SOAALK` tracer 추가 후 국내 4부문 × 4도메인 재실행(04 부록 A) |
| HTAP 원자료·마스킹·프로파일 변경 | 국외 생성기/해당 8묶음부터 | smkinven 재컴파일([§6.1](../smoke/05_HTAP_v32_Reproduction_Checklist.md#htap-install-once))은 설치·소스 교체 때만; 새 CASE 폴더에는 [§6.2](../smoke/05_HTAP_v32_Reproduction_Checklist.md#htap-case-install) 필수 |
| MEGAN CT3·EFMAP·LDF 변경 | MEGAN 입력 생성부터 | 현재 CASE의 CCTM 시험 연계 완료; 변경된 입력은 재검증 |
| 후처리 코드만 변경 | 후처리만 | 모델 산출물 불변 전제 |

## 4. 변경 기록용 Case 체크리스트

- Case ID, 작업일, 기준 저장소 커밋:
- 시작/종료 UTC 및 spin-up:
- 도메인 및 GRIDDESC:
- 기상 원천 / WPS·WRF namelist:
- MCIP 스크립트/버전:
- 국내 CAPSS 기준연도·원본 체크섬:
- 국외 HTAP 버전·원자료 체크섬·남한 마스크:
- 화학기작/종분배/시간배분:
- MEGAN CT3·EFMAP·LDF 및 CCTM inline 옵션:
- 실행한 단계 / 재사용한 단계와 판단 근거:
- 각 출력 파일 목록·로그 경로·정상종료·QA 결과:
- 미완료 및 후속 작업:

## 5. 원칙

- 원래 매뉴얼은 보존한다. 이 폴더는 **설치/Case를 가르는 바로가기와 실행 의사결정 계층**이다.
- 검증되지 않은 CCTM·ISAM 명령은 성공한 실행문서처럼 작성하지 않는다.
- 단계별 실제 명령어는 연결된 원문의 코드 블록을 그대로 확인한다.
