# Air Quality Modeling System

> **2026-12-31 202601 첫날 시험:** 2026-12-31 제공 서버 기록: 2025-12-20 01 UTC~12-21 00 UTC 27KM PX CCTM 정상 종료(23시간, PE 4개, 9,674초). 기존 연결 실행은 미생성 MEDIA_CONC를 필수 검사하여 중단됐으며, 사용자 수정판에서 기존 출력 검사 통과. 09·03·01KM 연결, 2일차 재시작 및 추가 보완판의 서버 실행은 미검증. [실행·재개 절차](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).

> **2026-12-30 202601 모델링 진행 기록:** 신규 CMAQ 5.5 운영 표준은 OBSGRID·PX 기상장과 CMAQ 날림먼지를 필수 구성으로 채택한다. 2026년 전체 기간을 월별 CASE로 나누어 계산하고 기존 운영 CMAQ 4.7.1 및 관측자료와 비교한다. OBSGRID·window_obs 설치, 1월 지상관측 176/176 시각 및 WPS met_em 704개 생성, OBSGRID d01~d04 완료, PX real.exe 정상 종료(2026-12-17), PX wrf.exe 1050시간 정상 종료(재시작 1회), MCIP 4개 도메인 정상 종료(2026-12-24). MCIP stamp `2025122001`; 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. 이 표준은 FNL 과거 재현 CASE용이며 GFS 예보 체계는 기존 Noah를 유지한다. 절차는 [WRF 통합 가이드 §12](docs/wrf/WRF_WPS_Installation_Guide.md#obsgrid-install) 및 [§15~21](docs/wrf/WRF_WPS_Installation_Guide.md#px-case-run)을 따른다.

> **2026-12-11 구축 현황 갱신:** 서버 실행 기록(2026-12-10~11) 기준, `TEST_20260901` 27→09→03→01KM CCTM 4개 도메인 × 2일(47시간, 48개 시각 기록) 정상 종료(32/32 프로세서 로그, NaN 없음). 27KM은 CAMS 초기·경계조건, 하위는 공식 ICON·BCON regrid, 국내외 병합 배출·inline 점오염원·MEGAN 3.2·해양 DMS 입력 연계 시험 완료. 관측 비교, 실제 식생배출량 정량 진단, 스핀업 및 장기 운영 검증은 미완료. 실행 절차는 [CMAQ 02](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md), 설치·공용 입력은 [CMAQ 01 §9](docs/cmaq/01_CCTM_Installation_Guide.md#cams-tools), 자료 한계와 개선 과제는 [CMAQ 03](docs/cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md), 실행 스크립트·원본 해양 파일은 [`docs/cmaq/files/`](docs/cmaq/files/)에 있다.

## 운영 문서 바로가기 — 설치와 Case 실행 분리 (2026-11-16)

> **새 컴퓨터에 재설치하는 경우**와 **설치된 모델에서 Case를 다시 수행하는 경우**를 분리했습니다. 기존 상세 매뉴얼·실행 스크립트는 보존하고, 실행에 필요한 변경값과 원문 명령 위치를 별도 운영 목차로 안내합니다. 이번 문서 정리는 모델 재실행/추가 검증을 의미하지 않습니다.

- **Case별 반복 실행 시작:** [CMAQ 운영 문서 목차](docs/operations/README.md)
- **신규 시스템 설치·컴파일:** [설치 전용 목차](docs/operations/INSTALLATION_INDEX.md)
- **기상장 생성:** [WRF/WPS/OBSGRID Case](docs/operations/WRF_WPS_CASE_RUN.md) → [MCIP Case](docs/operations/MCIP_CASE_RUN.md)
- **배출량 생성:** [CAPSS·HTAP·MEGAN Case 실행](docs/operations/EMISSIONS_CASE_RUN.md)
- **CMAQ 실행:** [부산 CMAQ CASE 실행 가이드](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md) (4개 도메인 검증 완료, 2026-12-11), 남은 단계는 [CMAQ 실행 상태](docs/operations/CMAQ_CASE_STATUS.md)

---


대기질 모델링 시스템의 설치, 환경 구성, 실행 스크립트 및 기술 문서를 관리하는 저장소입니다.

## 다음 구축·실행 때 따라 할 문서

아래 링크의 순서대로 기존 문서를 따른다. 입력파일 생성과 설치 명령을 설명만으로 생략하지 않고 각 문서 안에 기록한다.

1. [Linux 설치·네트워크·필수 도구](docs/linux/Rocky_Linux_Installation_Guide.md)
2. [GNU Compiler·SSH·MPI 테스트 파일 생성과 실행](docs/compiler/GNU_Compiler_OpenMPI_Installation_Guide.md)
3. [소스 다운로드부터 HDF5·netCDF·I/O API 설치](docs/libraries/Common_Libraries_Installation_Guide.md#library-start)
4. [WRF/WPS/OBSGRID 표준 설치](docs/wrf/WRF_WPS_Installation_Guide.md) → [입력자료 및 월별 PX CASE 실행](docs/wrf/WRF_WPS_Installation_Guide.md#case-run) → [OBSGRID 실행](docs/wrf/WRF_WPS_Installation_Guide.md#obsgrid-run)
5. [CMAQ 5.5 소스·config_cmaq.csh·MCIP 컴파일, 격자 결정과 MCIP 사례 실행](docs/mcip/MCIP_Installation_Guide.md#case-run)
6. [SMOKE 5.3 소스·포인터 수정·컴파일·공식 예제 검증](docs/smoke/01_SMOKE_Installation_Guide.md)
7. [부산 배출량 개선 계획: CAPSS 2023·HTAP_v3.2·신규 시나리오](docs/smoke/03_SMOKE_Emission_Improvement_Plan.md)
8. [부산 국내 CAPSS 2023 실행 가이드 — 4부문·4도메인 완료 기록](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md)
9. [국외 HTAP_v3.2 처리·재현 가이드](docs/smoke/05_HTAP_v32_Reproduction_Checklist.md) — 2020년 0.1° 자료, 남한 제외·탄소 처리·8개 묶음, 27·09·03KM 완료 및 01KM 제외 기준
10. [부문 병합(Mrggrid) 가이드](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) — 국내·국외 지면 배출 공식 SMOKE 병합, 4개 도메인 × 2일 완료, 예제 대비 수정 사항 정리
11. [MEGAN 3.2 입력 전처리 가이드](docs/megan/01_MEGAN32_Input_Preprocessing_Guide.md) — 부산 4개 도메인의 CCTM 인라인 MEGAN 입력 생성·검증
12. [CMAQ 5.5 CCTM 빌드·EPA 벤치마크 검증](docs/cmaq/01_CCTM_Installation_Guide.md) — `cb6r5_ae7_aq`·`m3dry` 빌드, 공식 벤치마크 2일 실행과 참조 결과 비교, ICON·BCON 빌드, CAMS 다운로드·변환 도구와 해양 파일 준비(§9)
13. [부산 CMAQ CASE 실행 가이드](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md) — CAMS → 27KM 초기·경계, 공식 스크립트 사본으로 27 → 09 → 03 → 01KM CCTM 실행·확인
14. [CMAQ 자료 한계·개선 과제](docs/cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md) — 자료가 없는 부분의 처리와 CMAQ 내부 처리, 개선 과제

기존 CAPSS 2017 입력 준비 문서는 현행 목록에서 제외했다. 2023에도 필요한 공통 설정·검증 절차는 [부산 실행 가이드 §8](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md)에 통합했으며, 과거 원문은 Git 이력에서 확인할 수 있다.

새 시스템 프로젝트 폴더 생성은 Master Plan §4.3을 따른다. 현재 성공 기록, 재구축용 보완 명령, 향후 계획을 각 문서에서 구분한다. 사용자 제공 `SCRIPTS/download_fnl.sh` 원문·생성·호출·기간별 파일 검사 명령은 [WRF/WPS §15.2](docs/wrf/WRF_WPS_Installation_Guide.md#fnl-download)에 통합했다. WPS는 CASE별 `WPS/namelist.wps`를 기준으로 설치본 실행파일을 절대경로로 호출하며, `GEOGRID.TBL`/`METGRID.TBL`은 `namelist.wps`의 절대경로 옵션으로 직접 참조한다. WRF runtime 자료는 `WRFV4.5.1/run/` 전체를 링크하지 않고, 과거 Noah 시험에서 확인한 기본 7개(`LANDUSE.TBL`, `VEGPARM.TBL`, `SOILPARM.TBL`, `GENPARM.TBL`, `RRTM_DATA`, `RRTM_DATA_DBL`, `CAMtr_volume_mixing_ratio`)만 CASE/WRF에 심볼릭 링크하는 방식으로 정리했다. 202601 PX real.exe 및 1050시간 wrf.exe 정상 종료 기록을 확보했다(2026-12-24). 다른 물리옵션·CASE의 추가 runtime 필요 여부는 별도 확인한다.

## Documentation

### Project Planning

- [CMAQ Project Master Plan](docs/planning/00_CMAQ_Project_Master_Plan.md)

### Linux

- [Rocky Linux Installation Guide](docs/linux/Rocky_Linux_Installation_Guide.md)

### Compiler / MPI

- [GNU Compiler & OpenMPI Installation Guide](docs/compiler/GNU_Compiler_OpenMPI_Installation_Guide.md)

### Libraries

- [Common Libraries Installation (zlib / HDF5 / netCDF-C / netCDF-Fortran / I/O API)](docs/libraries/Common_Libraries_Installation_Guide.md)

### WRF / WPS / OBSGRID

- [WRF/WPS/OBSGRID 통합 구축 가이드](docs/wrf/WRF_WPS_Installation_Guide.md) — §1~14 표준 설치, §15~21 자료 준비·WPS·OBSGRID·PX WRF·MCIP 연계, 부록 B 과거 Noah 검증
- [OBSGRID 수정 소스 및 2026년 1월 설정 파일](docs/wrf/files/obsgrid/)

### MCIP

- [MCIP 구축 가이드](docs/mcip/MCIP_Installation_Guide.md)

### SMOKE

**[00. SMOKE 문서 읽는 순서 및 재작업 시작점](docs/smoke/00_README_First.md)** — 01 설치 → 02 기존 체계 분석 → 03 개선 계획 → 04 부산 실제 실행, 90 오류 수정 참고자료.

- [SMOKE 5.3 설치·컴파일 및 공식 예제 실행 가이드](docs/smoke/01_SMOKE_Installation_Guide.md)
- [procar2pt.f 포인터 초기화 수정 기록](docs/smoke/90_SMOKE_procar2pt_Fix.md)
- [기존 SMOKE 2.7 배출량 산정체계 분석 (신규 5.3 전환 참고)](docs/smoke/02_Legacy_SMOKE27_Emission_Processing.md)
- [SMOKE 부산 배출량 개선 계획: CAPSS 2023 / HTAP_v3.2 전환 기준](docs/smoke/03_SMOKE_Emission_Improvement_Plan.md)
- [SMOKE 부산 실제사례 실행 가이드: 국내 CAPSS 2023 4부문·4도메인 완료 기록](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md)
- [SMOKE 부산 부문 병합(Mrggrid) 가이드: 국내·국외 병합 → CMAQ 입력](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)

### CMAQ

**[00. CMAQ 문서 읽는 순서 및 재작업 시작점](docs/cmaq/00_README_First.md)** — 01 설치(CCTM 빌드·벤치마크·공용 입력) → 02 부산 CASE 실행 → 03 자료 한계·개선 과제.

- [CMAQ 5.5 CCTM 구축 가이드 (빌드·벤치마크·공용 입력)](docs/cmaq/01_CCTM_Installation_Guide.md)
- [부산 CMAQ CASE 실행 가이드 (27·09·03·01KM)](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md)
- [부산 CMAQ 자료 한계·개선 과제](docs/cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md)

### MEGAN

- [MEGAN 문서 읽는 순서](docs/megan/00_README_First.md)
- [MEGAN 3.2 입력 전처리 가이드](docs/megan/01_MEGAN32_Input_Preprocessing_Guide.md)

### Master Plan과 현재 문서의 대응

Master Plan §22의 구축 단계는 그대로 적용한다. §23의 산출물명은 계획 당시 명칭이며, 현재 저장소에서는 아래 경로를 사용한다.

| 구축 단계 | 계획 당시 산출물명 | 현재 문서 |
|---|---|---|
| Phase 1. Linux workstation 구축 | `01_Linux_Workstation_Setup.md` | [Rocky Linux 설치](docs/linux/Rocky_Linux_Installation_Guide.md) |
| Phase 2. Compiler 및 공통 library | `02_GNU_Compiler_MPI_Setup.md` | [GNU Compiler / OpenMPI](docs/compiler/GNU_Compiler_OpenMPI_Installation_Guide.md) |
| Phase 2. Compiler 및 공통 library | `03_NetCDF_HDF5_IOAPI_Setup.md` | [공통 라이브러리](docs/libraries/Common_Libraries_Installation_Guide.md) |
| Phase 3. WRF/WPS | `04_WRF_WPS_Install.md` | [WRF/WPS 설치](docs/wrf/WRF_WPS_Installation_Guide.md) |
| Phase 4. MCIP | `06_MCIP_Install_Run.md` | [MCIP 구축](docs/mcip/MCIP_Installation_Guide.md) |
| Phase 5. SMOKE | `07_SMOKE_Install.md` | [SMOKE 5.3 구축](docs/smoke/01_SMOKE_Installation_Guide.md) |
| Phase 6. CMAQ CCTM 생물성 입력 | MEGAN 전처리 | [MEGAN 3.2 입력 전처리 가이드](docs/megan/01_MEGAN32_Input_Preprocessing_Guide.md) |
| Phase 6. CMAQ CCTM | CCTM 빌드·벤치마크 | [CCTM 구축 가이드](docs/cmaq/01_CCTM_Installation_Guide.md) |

### 구축 진행 현황 (2026-12-31 기준)

| Phase | 구성요소 | 검증된 진행 상태 | 다음 확인 사항 |
|---|---|---|---|
| Phase 1 | Rocky Linux 및 기본 환경 | OS 설치, SFTP 등 기본 환경 설정 완료 | 필요 시 운영환경 유지관리 |
| Phase 2 | GNU Compiler / OpenMPI / 공통 라이브러리 | GCC/GFortran 11.5.0, OpenMPI, HDF5, netCDF, I/O API 설치·테스트 완료 | 개별 모델과의 호환성 지속 확인 |
| Phase 3 | WRF 4.5.1 / WPS 4.5 | 반복 사례 `TEST_20260901_REPEAT`에서 WPS, `real.exe`, WRF dmpar 4코어 실행 완료 | 실제 대기질 사례의 입력·출력 QA |
| Phase 3 표준 구성 (202601) | OBSGRID / PX | OBSGRID d01~d04, PX real.exe 및 WRF 1050시간 정상 종료(12-24), 도메인별 1051개 시각 누락·중복 없음 | 관측 대비 기상 성능평가 및 다음 월 CASE 검증 |
| Phase 4 | MCIP 5.5 | 과거 `TEST_20260901` 격자 일치 확인; 신규 `202601` PX 4도메인 정상 종료(12-24, stamp `2025122001`) | PX CCTM 입력 호환성·물리량 상세 QA |
| Phase 5 | SMOKE 5.3 | 공식 예제, 국내 CAPSS 2023 4부문·4도메인, 국외 HTAP_v3.2(27·09·03KM), [공식 병합](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) 4도메인 × 2일 완료(부문 합계 일치) | 과거 CCTM 시험 연계 완료; 202601 연도 분할 국내·HTAP·병합 176개 QA 완료(12-27); 정량 평가 필요 |
| Phase 6 | CMAQ CCTM | `cb6r5_ae7_aq` 빌드·[EPA 12NE3 벤치마크 2일 정상 종료·gcc 참조 비교](docs/cmaq/01_CCTM_Installation_Guide.md#7-벤치마크-결과-비교-epa-gcc-참조-결과) 완료, 메커니즘 확정([03 §7.3](docs/smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism), 2026-11-25). ICON·BCON 빌드(2026-12-08), 부산 27KM용 CAMS 자료 다운로드 완료(2026-12-09, [CMAQ 02](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md)), 부산 4개 도메인 47시간 시험 실행 완료(2026-12-10~11) | 202601 27KM CAMS ICBC·PX CCTM 1시간(12-30) 및 첫날 23시간(12-31 기록) 완료; 하위 도메인 연결·2일차 재시작·날림먼지 실제 배출 검증 및 관측 비교 |
| Phase 7 | CMAQ-ISAM | 미수행 | benchmark 및 배출원 기여도 분석 |

CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함). [202601 실행 기록](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).

WRF 반복 검증에서는 `rsl.error.0000`의 `SUCCESS COMPLETE WRF` 메시지와 d01~d04의 요청 종료시각(`2026-09-02_00:00:00`) 도달을 확인했다. MCIP는 네 영역 모두 `NORMAL TERMINATION`으로 종료되었고, GRIDDESC(27KM/09KM/03KM/01KM)가 기존 운영체계 격자와 일치했다.

**SMOKE 공식 예제 검증 완료(2026-10-19).** 면오염원·점오염원·도로이동·BEIS4 및 최종 병합 완료 기록은 사용자 제공 문서에 근거한다. 부산 사례의 **기존 CAPSS 2017 기준선**은 `TEST_20260901/EMIS/` 폴더·공통 입력 5종 및 국내 면 FF10·공간/시간/종분배·실행 스크립트 준비까지 사용자 기록상 완료했으나 이는 2017 기준선의 과거 작업 기록이다. 현재 국내 CAPSS 2023은 4부문·4도메인 실행 완료(사용자 기록 기준)이며 CMAQ 연계 및 시험 실행은 완료되었다(2026-12-10~11). [부산 사례 실행 가이드](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md)를 따른다. [설치·예제 가이드](docs/smoke/01_SMOKE_Installation_Guide.md), [procar2pt 수정 기록](docs/smoke/90_SMOKE_procar2pt_Fix.md)을 참고한다. 재설치에 쓰는 수정본 4개는 [`docs/smoke/files/`](docs/smoke/files/)에 보관했다.

재설치할 때 필요한 수정과 적용 순서는 다음과 같다. 수정본은 모두 [`docs/smoke/files/`](docs/smoke/files/)에 있다.

| 적용 단계 | 파일 | 변경 내용 |
|---|---|---|
| 컴파일 전 | `Makeinclude` | GNU Fortran 옵션, netCDF 라이브러리 경로·rpath 지정 |
| 컴파일 전 | `procar2pt.f` | 지역 포인터 15개 초기화 |
| 예제 실행 전 | `directory_definitions.csh` | 예제·SMOKE 실행파일·I/O API 경로 지정 |
| 최종 병합 전 | `sectorlist_2022he_cb6_22m_withbeis_withrwc` | 교육 서버 경로를 실제 예제 경로로 변경 |

적용 위치와 원본·수정본 md5는 [설치 가이드 §6·§10.3](docs/smoke/01_SMOKE_Installation_Guide.md)에 있다. 예제의 `afdust_adj` 보조 실행파일은 EPA 제공 Intel 빌드를 사용했으므로 전체 GNU 빌드 검증 완료를 의미하지 않는다. 해당 보조 프로그램의 GNU 빌드·대체 방법 확인은 남아 있다. 부산 [06 공식 병합](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)은 완료했고, CMAQ 입력 연결 및 시험 실행도 완료했다(2026-12-10~11). 상세 QA는 후속 과제이다.

**검증 범위:** 완료 표시는 사용자 제공 실행 화면·로그와 기존 문서에 기록된 종료 메시지·시간·격자 확인 결과에 근거한다. 이번 GitHub 문서 수정 과정에서 Linux 서버의 원본 로그·netCDF 파일을 직접 열거나 모델을 재실행하지 않았다. CMAQ CCTM은 부산 4개 도메인 시험 실행까지 확인했다(2026-12-10~11, 34층 기상·배출·IC/BC 연결, [CMAQ 02](docs/cmaq/02_Busan_CMAQ_Case_Run_Guide.md)). 입력 결측값·물리량의 상세 QA와 관측 비교는 아직 하지 않았다.

SMOKE 하위 문서는 재작업 시 읽는 순서를 드러내기 위해 `00_` 안내 → `01_` 설치 → `02_` 기존 체계 분석 → `03_` 배출량 개선 → `04_` 실제 실행으로 번호를 붙였다. `90_`은 오류 수정용 참고자료다. 공통 라이브러리 문서의 기존 `01_common_libraries_installation.md`는 `Common_Libraries_Installation_Guide.md`로 변경했다. 기본계획의 `00_`와 향후 산출물 번호는 계획 문서 체계로 유지한다.

현재 확인된 버전은 HDF5 1.14.6, netCDF-C 4.9.3, netCDF-Fortran 4.6.2, I/O API 3.2-20200828이다. I/O API 산출물은 `/home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/Linux2_x86_64gfort10`, include 파일은 같은 소스 루트의 `ioapi/fixed_src`에 있다.

**2026-11-11 생물성 배출량 결정:** 기존 운영체계는 27·9km MEGAN v2.04, 3·1km BEIS 3.12로 처리했음을 확인했다. 새 체계는 SMOKE 생물성 부문 없이 **CMAQ 5.5 CCTM 인라인 MEGAN 3.2를 4개 도메인에 공통 적용**하고, 토양 NO는 YL95를 쓴다(2026-09 시험 CASE의 WRF 지표모델 Noah; 신규 운영 표준 PX WRF·MCIP는 완료, PX CCTM 27KM 입력 읽기 1시간 시험 성공, 장기 연계는 검증 예정, YL95 유지). 근거·CCTM 설정·후속 결정 사항은 [03 배출량 개선 계획 §9](docs/smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-inline-megan)에 있다. 부산 4개 도메인의 CT3·EFMAP·LDF를 생성했다. 수정된 LDF는 2026-11-16 사용자 제공 서버 로그에서 4개 도메인 × 4변수의 EFP CSV/NetCDF 일치 및 0~1 범위를 확인했고, 운영 폴더 LDF와 사례 LDF의 MD5·`cmp` 일치도 확인했다. **운영 LDF 확인 및 CCTM 시험 실행은 완료되었으며 실제 식생배출량의 정량 검증은 남아 있다.** 절차는 [MEGAN 3.2 입력 전처리 가이드](docs/megan/01_MEGAN32_Input_Preprocessing_Guide.md)에서 확인할 수 있다.

**2026-11-11 국외배출량 최종 갱신:** [05 국외 HTAP_v3.2 처리 가이드](docs/smoke/05_HTAP_v32_Reproduction_Checklist.md)에 원자료 준비부터 입력 생성·SMOKE 소스 패치·재컴파일·8개 부문 실행·검증까지 통합했다. 27·09·03KM 각 8개 묶음 완료, 01KM은 시험상 배출 0으로 제외한다. 다른 시스템에서는 05 §8.4의 출력파일 존재 및 전체 배출종 0 여부를 재확인한다. 국내 처리는 [04 국내 가이드](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md), `smkinven.f` 패치는 [91 수정 이력](docs/smoke/91_SMOKE_smkinven_Fix.md)을 따른다. 부산 [06 공식 병합](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)은 2026-11-24~25에 4개 도메인 × 2일 완료했다. CCTM 연결과 시험 모의는 완료되었다(2026-12-10~11).

**2026-10-30 CAPSS 2023 실행 갱신:** 국내 CAPSS 2023 점·면·이동·바다 4개 부문 × 27·09·03·01KM 완료(사용자 제공 2026-10-23~29 Linux 실행 기록 기준). 점 인벤토리 보고서 합계와 면·이동·바다 NOx 격자 합계 일치. 국외 HTAP_v3.2는 2026-11-11 현재 27·09·03KM에서 각 8개 묶음 완료, 01KM은 영역 내 국외 배출량 0으로 제외(사용자 시험 기록 기준). 최신 병합 상태는 [06 공식 병합](docs/smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)을 따른다. [04 부산 실행 가이드](docs/smoke/04_SMOKE_Busan_Case_Run_Guide.md) §7.1의 genagmat.f 패치를 적용하며 기존 sizgmat.f 패치는 폐기한다. 입력·설치 스크립트는 [2023capss/](docs/smoke/files/busan/2023capss/)에 보관한다. 신규 환경의 전체 재현 검증은 별도이다.

### 모델 버전 기준

모델 버전은 CMAQ를 먼저 확정하고 나머지를 CMAQ 호환성에 맞춘다(Master Plan §3.5).

| 구성요소 | 버전 | 상태 |
|---|---|---|
| CMAQ | 5.5 (`CMAQv5.5.0.3_11Jul2025`) | 기준 태그 5.5.0.3으로 CCTM 빌드 및 [EPA 벤치마크 참조 비교](docs/cmaq/01_CCTM_Installation_Guide.md) 완료. ICON·BCON 빌드 완료(2026-12-08), 부산 4개 도메인 47시간 시험 실행 완료(2026-12-10~11) |
| MCIP | 5.5 (CMAQ 저장소 `PREP/mcip`) | **Phase 4 완료.** `TEST_20260901` d01~d04 정상 변환, 이전 운영체계 GRIDDESC와 격자 일치. 제공 기록의 설치 커밋은 `9bd3734`이며 `PREP/mcip` 소스는 5.5.0.3·5.5.0.4 태그와 동일함을 확인. CCTM은 5.5.0.3 태그로 빌드·검증 완료([MCIP 가이드 §3, §5.2](docs/mcip/MCIP_Installation_Guide.md)) |
| WRF / WPS | 4.5.1 / 4.5 | **Phase 3 완료.** `TEST_20260901_REPEAT`에서 WPS, `real.exe`, WRF dmpar 4코어 정상 완료. `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인 |
| I/O API | 3.2-20200828 | 설치 완료 |
| SMOKE | 5.3 (`SMOKEv5.3_June2026`) | 설치·컴파일 및 공식 SMOKE-ExampleCase-v3 검증 완료(2026-10-19, 사용자 제공 문서 기준). 최종 병합 31개·굴뚝/inline 파일 1,032개 생성 기록. 부산 국내 CAPSS 2023 4부문·4도메인 완료(사용자 기록 기준), 국외 HTAP_v3.2 27·09·03KM 완료. 부산 공식 병합 4개 도메인 × 2일 완료, CCTM 시험 연계 완료. 생물성은 SMOKE 대신 CMAQ 인라인 MEGAN 3.2 |

### 구축 디렉터리와 자료·사례 사용 경로 (2026-10-08 문서 정리)

```text
/home/woogon/CMAQ_MODEL/
├── libs/                    # 공통 라이브러리, netCDF-WRF, grib2
├── src/                     # 원본 압축파일·라이브러리 소스·CMAQ_REPO
├── WRFV4.5.1/               # 컴파일된 WRF 본체
├── WPS-4.5/                 # 컴파일된 WPS 본체
├── CMAQv5.5/                # CMAQ 프로젝트 폴더(bldit_project.csh로 생성), MCIP 포함
├── DATA/
│   ├── WPS_GEOG/            # 정적 지형자료
│   ├── MET/FNL/YYYY/MM/     # ds083.2 1도 GRIB2, 6시간 간격
│   └── CAMS/EASTASIA/YYYY/MM/  # CAMS 전지구 예보(27KM 경계·초기조건용) GRIB
├── CASES/BUSAN/TEST_20260901/
│   ├── WPS/
│   ├── WRF/
│   ├── MCIP/
│   ├── EMIS/
│   ├── CMAQ/
│   ├── POST/
│   └── LOG/
└── SCRIPTS/
    ├── download_fnl.sh
    └── download_cams.py     # CAMS 다운로드 (원본: docs/cmaq/files/)
```

`src/`에는 원본 소스·압축파일 및 라이브러리 빌드용 소스를 보관한다. 실제 컴파일된 모델 본체는 프로젝트 루트의 버전별 폴더에 둔다. 라이브러리 설치 결과는 `libs/`에 두며, I/O API는 이 아래에서 직접 빌드한 기존 구성을 유지한다. 지형·기상자료와 사례별 실행폴더는 모델 설치폴더와 분리한다. 실제 경로와 케이스 변경 기준은 [WRF/WPS 설치·실행 가이드](docs/wrf/WRF_WPS_Installation_Guide.md)을 기준으로 한다.

CASE 실행 시 `namelist.wps`는 `/home/woogon/CMAQ_MODEL/CASES/<REGION>/<CASE>/WPS/`에, `namelist.input`은 같은 CASE의 `WRF/`에 둔다. WPS 설치 디렉터리에 CASE용 namelist를 두지 않는다. `GEOGRID.TBL`과 `METGRID.TBL`은 CASE에 별도 링크하지 않고 `namelist.wps`의 `opt_geogrid_tbl_path` / `opt_metgrid_tbl_path`로 설치본을 직접 참조한다.

### 설치 시 확인한 사항

- `landread.c.dist` 대체는 현재 basic nesting에서 허용한다. 향후 moving nest 사용 시 RPC/TIRPC와 원본 `landread.c` 사용 여부를 재검토한다.
- WRF warning 103건은 실행파일 생성에 영향을 주지 않았고 fatal/link 오류는 확인되지 않았다. 최종 동작 여부는 실제 테스트 case 실행으로 검증한다.
- WPS serial 빌드는 `LC_ALL=C MPI_LIB= ./compile`로 수행했다. `MPI_LIB=`는 해당 명령에만 적용하며 OpenMPI 환경을 전역으로 해제하지 않는다.

상세 원인·명령·로그는 [WRF/WPS 설치 가이드](docs/wrf/WRF_WPS_Installation_Guide.md) §10.3, §10.7, §11.5를 기준으로 한다.

## Repository structure

```text
docs/
  planning/   # master plan
  linux/
  compiler/
  libraries/
  wrf/        # 설치·실행·GHG 오류를 하나의 문서에 통합
  mcip/       # CMAQ 소스·config_cmaq.csh·MCIP 컴파일·격자 결정·사례 실행
  smoke/      # SMOKE 5.3 설치·예제 검증, 기존 2.7 분석, CAPSS 2023 개선 계획, 부산 사례 실행 기록
  megan/      # CCTM 인라인 MEGAN 3.2 입력 전처리
```

`scripts/`, `config/`, `examples/`, `tests/`는 향후 저장소 구성 계획이다. 서버의 `SCRIPTS/download_fnl.sh`와 GitHub에 등록된 파일을 구분한다. 서버의 `SCRIPTS/download_cams.py`는 `docs/cmaq/files/download_cams.py`에서 받아 설치한다.

현재 저장소는 과거 Noah 시험 실행과 202601 FNL/PX WRF·MCIP·SMOKE 완료 및 27KM CCTM 1시간 시험 이후 월별 CCTM 연계 검증 단계이며, Linux 환경설정, compiler/MPI, 공통 라이브러리, WRF/WPS/OBSGRID, MCIP, SMOKE, CMAQ 및 후처리 문서를 같은 체계로 관리합니다.
