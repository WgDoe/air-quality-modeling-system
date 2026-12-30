# 배출량 Case 반복 실행 가이드 — 국내 CAPSS / 국외 HTAP / MEGAN

> **설치/소스 패치는 별도** [설치 목차](INSTALLATION_INDEX.md). 이 문서에서는 새 Case에서 다시 만들어야 하는 입력과 실행 단계를 안내한다. 전체 실제 명령은 연결된 검증 원문을 사용한다.

2026-12-17 기준 FNL 과거 재현은 OBSGRID·PX 및 날림먼지 Y, GFS 예보는 Noah 및 날림먼지 N이다. 새 CASE의 MCIP 기간과 기상 의존 입력을 다시 연결한다. 202601 PX MCIP는 2026-12-24 완료(stamp `2025122001`, 2025-12-20 01 UTC~2026-02-01 18 UTC). SMOKE는 2025-12-20~31(BASE_YEAR 2025)과 2026-01-01~02-01(BASE_YEAR 2026)로 나누어 처리·병합 완료(2026-12-27, 176개 합계 검사 통과)했으며, 배출 날짜·공휴일·참조 파일과 실제 TFLAG 연속성을 확인한다. BASE_YEAR는 처리 대상 연도이며 CAPSS 2023/HTAP 인벤토리 기준연도를 바꾸었다는 뜻이 아니다. MEGAN 3.2/YL95는 공통 유지하며 날림먼지는 CCTM 내부 과정으로 SMOKE 인위 배출에 별도 중복 추가하지 않는다. [CMAQ 표준 운영](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#standard-cmaq-case).

## 1. 국내 CAPSS 2023 — SMOKE 5.3
**기존 상태:** 4부문(점·면·이동·바다) × 4도메인 27·09·03·01KM 완료(제공 실행기록). 공식 병합은 §4 참조. CCTM 연결·시험 실행 완료(2026-12-11).

| 반복 실행 단계 | 검토 항목 | 명령 원문 |
|---|---|---|
| 원자료 | CAPSS 2023 원본 4부문·코드리스트, 원자료 위치와 수정 여부 | [국내 가이드 §3](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |
| 생성기 | `make_busan_2023_domestic_inputs.py`, 원자료·CASE·출력 경로 | [§6](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |
| 입력 설치 | 패키지의 참조파일과 부문별 실행 스크립트 배치 | [§7](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |
| 부문 실행 | `kor_point`, `kor_area`, `kor_mobile`, `kor_sea` | [§8.1–8.4](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |
| QA | 그리드별 합계·로그·종·시간·단위 | [§8.5, §9](../smoke/04_SMOKE_Busan_Case_Run_Guide.md) |

### 새 CASE에서 바꾸는 값 (같은 도메인·CAPSS 원자료)

- 날짜는 [`mcip_period.py`](../smoke/files/busan/2023capss/EMIS/2023capss_cb6/scripts/utils/mcip_period.py)가 해당 CASE의 MCIP 파일에서 읽는다. 기간을 직접 여러 스크립트에 일괄 하드코딩하지 않는다.
- CASE 경로: [국내 가이드 §5](../smoke/04_SMOKE_Busan_Case_Run_Guide.md)의 `B=`, §8.0의 `C=`·`expected=`, §8.1–8.5의 경로 및 `directory_definitions.csh`의 `INSTALL_DIR`를 새 CASE로 변경·검사한다.
- 2026년 이외 기간의 CASE라면 `smk_dates/<연도>` 파일과 공휴일 참조파일을 먼저 준비하고 실제 연도 범위를 검사한다. **2025년 스핀업·2026년 구간 분할 실행은 202601에서 검증했다([04 §8.6](../smoke/04_SMOKE_Busan_Case_Run_Guide.md#smoke-year-split)). 2025·2026 이외 연도는 공휴일·smk_dates를 먼저 준비한다.**

**주의:** §7.1 genagmat.f 패치는 설치/소스 교체 시 작업이지 Case마다 재컴파일하는 단계가 아니다. §8.0 삭제·초기화 명령은 기존 산출물 보존 후 실제 Case 위치를 검증한다.

## 2. 국외 HTAP v3.2 — SMOKE 5.3
**기존 상태:** 2020년 0.1° 연간 flux를 사용, 남한 CAPSS 셀 제거, 탄소 조정 후 27·09·03KM × 8묶음 완료(제공 실행기록); 01KM 국외 0으로 제외. 이 결과는 새 grid/시나리오에도 01KM을 항상 제외하라는 규칙이 아니다.

| 반복 실행 단계 | 변경값 | 명령 원문 |
|---|---|---|
| 원자료/체크섬 | 9종 HTAP ZIP, 버전·기준연도·sha256 | [국외 가이드 §3.2](../smoke/05_HTAP_v32_Reproduction_Checklist.md) |
| 전처리 | `make_busan_htap_v32_inputs.py`: `--htap`, `--year`, `--capss`, `--example`, `--invtable`, `--final`, `--out` | [§5.2](../smoke/05_HTAP_v32_Reproduction_Checklist.md) |
| CASE별 파일 설치(새 CASE마다 필수) | 설치된 `smkinven` 패치 확인, CASE `ASSIGNS.emf`, `directory_definitions.csh`의 `INSTALL_DIR`, HTAP 실행 스크립트·입력 19개 | [§6.2](../smoke/05_HTAP_v32_Reproduction_Checklist.md#htap-case-install) |
| 국외 8묶음 | INTSHIP, AVIATION, ENERGY, INDUSTRY, TRANSPORT, RESIDENT, WASTE, AGRICULTURE | [§7](../smoke/05_HTAP_v32_Reproduction_Checklist.md) |
| 출력 검사 | 27·09·03KM 파일/로그/배출종, 남한 마스크, 01KM 0 여부, 국내·국외 비율 | [§8](../smoke/05_HTAP_v32_Reproduction_Checklist.md) |

**SMOKE 소스 수정·재컴파일은 최초 설치 또는 소스 교체 때 [§6.1](../smoke/05_HTAP_v32_Reproduction_Checklist.md#htap-install-once)에서만 수행한다.**

**기존 처리 결정과 한계:** FUGITIVE·SOLVENTS의 INDUSTRY 프로파일 대응은 잠정이며, 남한 제거 마스크는 해안·접경 국외 배출도 제거할 수 있다. BC/OC 질량 조정은 국외 문서 §4–5의 원칙을 그대로 따르며 변경 시 검증값을 다시 산정한다. 새로운 CAPSS 원본, 0.1° 격자, grid 또는 HTAP 원자료로 바꾸면 마스크·입력 생성부터 재검토한다.

## 3. MEGAN 3.2 — CMAQ inline 입력
**현재 상태(2026-12-11):** 4도메인 CT3·EFMAP 생성 기록이 있고, 수정된 LDF는 CSV/NetCDF 값 일치 및 운영 파일 MD5·`cmp` 동일성이 사용자 제공 서버 출력에서 확인됐다. **CCTM 연결·시험 실행 완료(2026-12-11); 식생배출량 정량 진단은 미완료.**

- 최초 준비: [MEGAN §5 설치·컴파일](../megan/01_MEGAN32_Input_Preprocessing_Guide.md) — 새 시스템이나 도구 변경 시.
- Case별 재생성: [§6 도메인별 `run_megan_domain.sh` 절차](../megan/01_MEGAN32_Input_Preprocessing_Guide.md) — grid·식생자료·변환 설정 변경 시.
- §6.2 과거 시험 실행 명령의 변경값: `C`(CASE 경로), `WRF_START`(기준값 `2026-08-31_00:00:00`), `MCIP_STAMP`(기준값 `2026083100`). 202601에서 재생성이 필요하면 `C`는 202601 CASE, `WRF_START`는 `2025-12-20_00:00:00`, `MCIP_STAMP`는 `2025122001`을 기준으로 실제 파일과 스크립트 동작을 확인한다. CT3·EFMAP·LDF는 시간 불변형 입력이므로 **기간만 변경하고 도메인·식생자료·설정이 동일**하면 재사용 여부를 먼저 검토한다(새 CASE 재사용은 미검증).
- 파일·격자 검증: [§7](../megan/01_MEGAN32_Input_Preprocessing_Guide.md).
- CCTM inline 연결: [MEGAN §8](../megan/01_MEGAN32_Input_Preprocessing_Guide.md) — 부산 4개 도메인 시험 실행에서 CT3·EFMAP·LDF 열기와 날짜 간 `MEGAN_SOILOUT` → `MEGAN_SOILINP` 연결 확인(2026-12-10~11, 2일차 정상 종료). 실행 설정은 [CMAQ 02 §4.4](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#cctm-script). 식생배출량 진단 출력과 정량 평가는 미수행.

## 4. 병합 및 CMAQ 전달 — 병합 및 CCTM 시험 연계 완료
**병합 상태(2026-11-24):** SMOKE 5.3 공식 병합(`smk_sectormerge_emf.csh` → `mrggrid`)으로 4도메인 × 2일 완료. 27·09·03KM은 국내 면·이동·바다 + HTAP 8묶음, 01KM은 국내 3부문. 점오염원은 inline, 생물성은 CCTM 인라인 MEGAN. 모든 화학종이 부문 합계와 일치.

| 반복 실행 단계 | 검토 항목 | 명령 원문 |
|---|---|---|
| 수정 사항 | 예제 대비 변경 파일·이유·적용 시점 | [병합 가이드 §4](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md#merge-changes) |
| 설치 | 국내 설치 스크립트([04 §7](../smoke/04_SMOKE_Busan_Case_Run_Guide.md))가 병합 파일 설치와 날짜 패치를 자동으로 함. 06 §5는 입력 확인과 기존 CASE용 수동 명령 | [§5](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md#merge-install) |
| 실행 | 09KM 시험 → 27·03·01KM | [§6](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md#merge-run) |
| QA | `check_merge_totals.py` 부문 합계·시간·층·음수 | [§7](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md#merge-verify) |

새 CASE에서 바꾸는 값은 [§4.1](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md#merge-case-settings) (CASE 경로, 연도별 `SMK_PERIOD` 지정; 신규 병합기는 부문 목록 사본의 `sectbaseyr`를 BASE_YEAR로 자동 변경; 실제 배출 날짜 확인). **화학 메커니즘은 `cb6r5_ae7_aq`로 확정했다(2026-11-25, [03 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism)). CCTM 연결 전에 생물성 이중계상 확인([03 §9.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-inline-megan))을 먼저 한다.** 원문에서 미실행으로 기록한 작업을 임의의 성공 명령으로 채우지 않는다.
