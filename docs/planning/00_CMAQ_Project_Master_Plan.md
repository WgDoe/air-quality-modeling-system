# CMAQ 통합 대기질 모델링 시스템 구축 기본계획 및 요구사항

작성일: 2026-09-23  
수정일: 2026-12-31 (202601 PX CCTM 첫날 27KM 시험 및 연결 스크립트 보완 기록 반영)
문서 성격: 프로젝트 기본계획 / 요구사항 정의 / 공식 참고자료 인덱스  
적용 대상: Linux Desktop 기반 CMAQ 독립 운영환경 구축

---

# 1. 프로젝트 개요

## 1.1 프로젝트명

**Linux 기반 CMAQ 통합 대기질 모델링 시스템 구축**

## 1.2 구축 목적

보유 중인 Linux 데스크톱을 기반으로 WRF, WPS, OBSGRID, MCIP, SMOKE, CMAQ 및 CMAQ-ISAM 등을 직접 설치·컴파일하고,  
국내외 기상·배출량 자료를 가공하여 사용자가 원하는 기간·영역·배출 시나리오별로 반복적으로 대기질 모델링을 수행할 수 있는 독립 운영체계를 구축한다.

최종 시스템은 단순한 CMAQ 실행 환경이 아니라 다음 기능을 포함하는 것을 목표로 한다.

- Linux 기반 모델링 서버/워크스테이션 구축
- Fortran/C/C++ compiler 및 MPI 병렬환경 구축
- netCDF, HDF5, I/O API 등 공통 라이브러리 구축
- 과거 재현: FNL·지상관측 → WPS/OBSGRID → WRF(PX/ACM2) → MCIP → CMAQ 날림먼지 포함
- 예보: GFS → WPS → 기존 WRF(Noah) → MCIP → CMAQ 날림먼지 비활성화
- MCIP 기반 CMAQ용 기상자료 생산
- SMOKE 기반 배출량 전처리
- 국내 배출량(CAPSS 등) 처리
- 국외 인위배출량(HTAP_v3.2) 처리
- 4개 도메인의 생물성 배출(CMAQ 5.5 CCTM 인라인 MEGAN 3.2, 토양 NO YL95) 처리
- 해염은 표준 적용, 날림먼지는 FNL/PX 과거 재현 표준으로 적용(실행 검증 예정); GFS/Noah 예보에는 미적용. 산불·번개 NOx는 별도 필요성·입력 검토
- CMAQ CCTM 실행
- CMAQ-ISAM 기반 지역별·배출원별 기여도 분석
- 필요 시 DDM-3D 기반 민감도 분석
- 관측자료와 모델 결과 비교 및 성능평가
- R/Python/VERDI 등을 활용한 후처리
- 사례별(case-based) 자동 또는 반자동 실행체계 구축
- 모든 설치환경·버전·설정·오류·해결과정 문서화

---

# 2. 최종 구축 목표

최종적으로 다음과 같은 흐름을 사용자가 직접 운영할 수 있도록 한다.

```text
[과거 재현] FNL + 지상관측             [예보] GFS
 FNL → WPS ──────┐                         │
 관측 → window_obs ┴→ OBSGRID                WPS
          metoa_em / wrfsfdda                │
                   ↓                         ↓
             real.exe → WRF(PX/ACM2)     real.exe → WRF(Noah)
                   ↓                         ↓
               wrfout                     wrfout
                   └─────────┬───────────────┘
                             ↓
                            MCIP (CASE별 별도 입력)
        │
        ├───────────────────────────────┐
        │                               │
        ▼                               ▼
 CMAQ용 기상입력                 배출량 처리용 기상정보


[국내 인위배출]
CAPSS / 자체 인벤토리
        │
        ▼
 전처리 / SMOKE
        │
        ▼
 CMAQ-ready emissions


[국외 인위배출]
HTAP_v3.2 (27·09·03KM, 01KM 제외)
        │
        ▼
 단위변환 / 좌표변환 / 재격자화
        │
        ▼
 시간할당 / 화학종 분배
        │
        ▼
 CMAQ-ready emissions


[기타 자연배출]
Sea Salt (표준)
Windblown Dust (FNL/PX 재현 Y, GFS/Noah 예보 N)
Fire / Lightning NOx (별도 검토)
        │
        ▼
 CMAQ-ready 또는 CMAQ inline emissions


        국내·국외 인위 배출 병합 + 필요한 기타 자연배출 입력
                 │
                 ▼
              CMAQ CCTM (인라인 MEGAN 3.2 / 토양 NO YL95)
              재현 PX_VERSION Y, NOAH_VERSION N, CTM_WB_DUST Y
              예보 PX_VERSION N, NOAH_VERSION Y, CTM_WB_DUST N
                 │
         ┌───────┴────────┐
         ▼                ▼
       ISAM             DDM-3D
         │
         ▼
 지역별 / 배출원별 / 부문별 기여도

                 │
                 ▼
       R / Python / VERDI
                 │
                 ▼
       후처리 / 통계 / 검증 / 시각화
```

---

# 3. 구축 기본 원칙

## 3.1 공식 문서 우선

설치와 설정은 블로그나 개인 자료보다 다음 출처를 우선한다.

1. USEPA CMAQ 공식 문서
2. CMAQ 공식 GitHub
3. NCAR/MMM WRF 공식 문서
4. CMAS Center
5. SMOKE 공식 매뉴얼
6. Unidata netCDF 공식 문서
7. OpenMPI 공식 문서
8. Intel/GNU compiler 공식 문서

비공식 자료는 공식 문서로 해결되지 않는 호환성 문제나 사례 확인용으로만 사용한다.

## 3.2 재현성 확보

모든 설치 및 실행 과정에서 다음을 기록한다.

- OS 버전
- kernel 버전
- compiler 버전
- MPI 버전
- netCDF-C 버전
- netCDF-Fortran 버전
- HDF5 버전
- I/O API 버전
- WRF/WPS 버전
- MCIP 버전
- SMOKE 버전
- CMAQ 버전
- 사용 화학기작
- domain 정보
- 배출량 자료 및 버전
- 실행 스크립트
- 환경변수
- compile option
- 오류 메시지와 해결방법

## 3.3 Benchmark 우선

CMAQ 실제 국내·동아시아 base run에 앞서 공식 benchmark를 수행한다. WRF/MCIP 입력 준비 사례와 CMAQ benchmark의 완료 여부는 별도로 기록한다.

권장 검증 순서(의존성에 따라 조정 가능):

```text
Library test
→ WPS test
→ WRF test
→ MCIP test
→ SMOKE example
→ CMAQ benchmark
→ ISAM benchmark
→ 실제 동아시아 domain
```

## 3.4 Compiler 계열 통일

다음 라이브러리와 모델은 동일한 compiler family를 사용하는 것을 원칙으로 한다.

- MPI
- netCDF-C
- netCDF-Fortran
- HDF5
- I/O API
- WRF
- CMAQ

초기 구축은 **GNU gcc/g++/gfortran + OpenMPI**를 기준선으로 한다.

Intel oneAPI(ifx)는 안정화 이후 성능 비교 또는 기존 시스템 호환 목적일 때 검토한다.

## 3.5 모델 버전 결정 기준 (CMAQ 우선)

### 3.5.1 원칙

모델 버전은 개별 프로그램의 최신 버전이 아니라 **최종 목적 모델인 CMAQ의 버전을 먼저 확정**하고, 나머지 구성요소를 CMAQ와의 호환성에 맞춰 결정한다.

```text
CMAQ 버전 확정
  ↓
CMAQ에 포함된 MCIP 버전 결정
  ↓
MCIP/CMAQ가 처리 가능한 WRF/WPS 버전 결정
  ↓
공통 라이브러리 호환성 확인
```

근거:

- MCIP는 CMAQ 저장소(`PREP/mcip`)에 포함되어 CMAQ와 함께 배포되므로, 처리 가능한 WRF 출력 형식은 CMAQ 버전에 종속된다.
- 과거 CMAQ v5.3 이전(MCIP v5.0 이전)은 WRF 3.9부터 도입된 hybrid 연직좌표를 처리하지 못한 사례가 있다.
- Pleim-Xiu LSM, ACM2 PBL 등 CMAQ와 짝을 이루는 WRF 물리옵션이 버전에 따라 달라진다.
- 결합형 WRF-CMAQ는 지원하는 WRF 버전 범위가 명시되어 있다(CMAQ 5.5 기준 WRF 4.4~4.5.1).

### 3.5.2 확정 버전 (2026-10-03)

| 구성요소 | 확정 버전 | 비고 |
|---|---|---|
| CMAQ | 5.5 (태그 `CMAQv5.5.0.3_11Jul2025`) | 5.5.0.3으로 CCTM 빌드·EPA 벤치마크 참조 비교 완료. 부산 4개 도메인 47시간 시험 실행 완료(2026-12-10~11). [CCTM 구축 가이드](../cmaq/01_CCTM_Installation_Guide.md) |
| MCIP | 5.5 (`MCIP V5.5 FROZEN 09/19/2024`) | **Phase 4 완료.** 설치 기록은 `main` 커밋 `9bd3734`; 해당 `PREP/mcip` 소스는 5.5.0.3·5.5.0.4 태그와 동일. 실행파일·결과의 동일성을 뜻하지 않음 |
| ICON/BCON 등 전처리 | CMAQ 5.5.0.3 포함 버전 | `PREP/` |
| WRF | 4.5.1 (태그 `v4.5.1`) | WRF-CMAQv5.5 결합 호환범위(4.4~4.5.1)의 상한. **설치·컴파일·반복 사례 실행 검증 완료.** `TEST_20260901_REPEAT`에서 WRF dmpar 4코어가 `SUCCESS COMPLETE WRF`로 종료되고 d01~d04가 `2026-09-02_00:00:00`까지 도달함 |
| WPS | 4.5 (태그 `v4.5`) | WRF 4.5.x와 짝을 이루는 버전. **설치·컴파일·반복 사례 실행 검증 완료.** `TEST_20260901_REPEAT`에서 geogrid→ungrib→metgrid 정상 완료 |
| I/O API | 3.2-20200828 | CMAQ v5.5 공식 문서에서 tested/stable version으로 제시되는 버전. 설치 완료 |
| netCDF-C / netCDF-Fortran | 4.9.3 / 4.6.2 | 설치 완료. CMAQ 5.5는 C/Fortran 경로를 별도 변수로 지정 가능 |
| HDF5 | 1.14.6 | 설치 완료 |
| Compiler / MPI | GNU 11.5.0 / OpenMPI | 설치 완료 |
| SMOKE | 5.3 (태그 `SMOKEv5.3_June2026`, 커밋 `f29374bbffe7425973376c3091da634d1a718a62`) | 설치·컴파일 및 공식 SMOKE-ExampleCase-v3 검증 완료(2026-10-19, 사용자 제공 문서 기준). 최종 병합 31개·굴뚝/inline 파일 1,032개 생성 기록. 부산 CAPSS 2023은 4개 도메인, HTAP_v3.2는 27·09·03KM 처리 완료(사용자 실행 기록 기준). 01KM 국외 제외. [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) 4개 도메인 × 2일 완료(부문 합계 일치). 운영 LDF와 사례 수정본의 일치 확인 및 인라인 MEGAN의 CCTM 연결·시험 실행은 완료되었다(2026-12-10~11). 실제 식생배출량의 정량적 적정성은 별도 검증이 필요하다. [SMOKE 가이드](../smoke/01_SMOKE_Installation_Guide.md) |

WRF 4.5.1을 선택한 이유:

- 분리 실행(WRF → MCIP → CMAQ)에서 CMAQ 5.5 MCIP로 처리 가능하다.
- EPA가 WRF-CMAQv5.5를 시험한 범위 안에 있어 향후 결합 실행(에어로졸-기상 피드백 등)으로 확장할 때 WRF를 재설치할 필요가 없다.
- WRF 4.6 이상은 분리 실행에는 사용할 수 있으나 결합형 WRF-CMAQv5.5 지원 범위를 벗어난다.

### 3.5.3 CMAQ 5.5 설치 시 연계 사항

- CMAQ 5.5의 `config_cmaq.csh`는 `NETCDF_LIB_DIR`/`NETCDF_INCL_DIR`(netCDF-C)와 `NETCDFF_LIB_DIR`/`NETCDFF_INCL_DIR`(netCDF-Fortran)를 따로 지정할 수 있다. 실제 MCIP 구축 시 CMAQ 프로젝트의 C/Fortran 변수는 모두 `libs/netCDF-WRF/lib` 및 `libs/netCDF-WRF/include`를 사용했다. 원본 라이브러리는 별도 설치 경로에 유지하고 통합 폴더에서 심볼릭 링크로 참조한다([MCIP 가이드 §6](../mcip/MCIP_Installation_Guide.md)).
- I/O API 경로는 다음과 같이 지정한다.

```text
IOAPI_INCL_DIR = /home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/ioapi/fixed_src
IOAPI_LIB_DIR  = /home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/Linux2_x86_64gfort10
```

- 재현성을 위해 CMAQ는 `main` 브랜치가 아니라 확정 태그로 내려받는다.

```bash
git clone -b CMAQv5.5.0.3_11Jul2025 https://github.com/USEPA/CMAQ.git CMAQ_REPO
```

이번 MCIP 구축의 소스 다운로드 기록은 `main` 커밋 `9bd3734176479c2e49139fea98e1d5e8a16170e3`이다. 위 clone은 재구축 예시이며 실제 수행 기록과 구분한다. 태그 소스·프로젝트 준비는 [MCIP 가이드 §5.2](../mcip/MCIP_Installation_Guide.md)에 따라 별도 소스·프로젝트 경로에서 수행한다.

### 3.5.4 재검토 조건

다음의 경우 버전 기준을 재검토하고 이 절을 갱신한다.

- 기존 운영 시스템 조사(Phase 0)에서 결과 연속성 확보가 필요한 CMAQ/WRF 버전이 확인된 경우
- CMAQ 차기 주요 버전이 공개되어 benchmark 자료와 문서가 갱신된 경우
- CMAQ 5.5 계열에 연구 결과에 영향을 주는 버그수정 태그가 추가된 경우

---

2026-10-09 검토: [5.5.0.4 릴리스](https://github.com/USEPA/CMAQ/releases/tag/CMAQv5.5.0.4_08Oct2026)는 2026-10-08 21:09 UTC(한국시간 10-09 06:09)에 공개되었으며 `pre-release`이다. HONIT AERO_DATA 오타, STAGE 수은 양방향 flux, CASTNET QA 처리 수정이 포함된다. CCTM 빌드와 EPA 벤치마크에 5.5.0.3을 사용했다. 5.5.0.4는 검토 후보로 남아 있다. [CCTM 구축 가이드](../cmaq/01_CCTM_Installation_Guide.md)

# 4. 하드웨어 및 운영체제 요구사항

## 4.1 대상 시스템

기본 대상:

- x86_64 Linux desktop/workstation
- 다중 CPU core
- 충분한 RAM
- 대용량 SSD 또는 NVMe 저장장치
- 장기자료 보관용 추가 HDD/NAS 선택 가능

## 4.2 현재 구축 디렉터리와 자료 분리 원칙

```text
/home/woogon/CMAQ_MODEL/
├── libs/                    # 공통 라이브러리, netCDF-WRF, grib2
├── src/                     # 원본 압축파일·라이브러리 소스·CMAQ_REPO
├── WRFV4.5.1/               # 컴파일된 WRF 본체
├── WPS-4.5/                 # 컴파일된 WPS 본체
├── OBSGRID/                 # 표준 관측 객관분석 및 window_obs
├── CMAQv5.5/                # MCIP 빌드·실행 프로젝트 및 부산 시험용 CCTM 빌드
├── MEGAN/                   # MEGAN 3.2 전처리기, MEGEFP, txt2ioapi
├── DATA/
│   ├── EMIS/MEGAN/          # 공용 식생·배출계수 원자료
│   ├── WPS_GEOG/            # 정적 지형자료
│   ├── MET/FNL/YYYY/MM/     # ds083.2 1도 GRIB2, 6시간 간격
│   ├── MET/OBS/SFC_LITTLE_R/ # ds461.0 지상관측
│   ├── CAMS/EASTASIA/YYYY/MM/  # CAMS 전지구 예보(27KM 경계·초기조건용) GRIB
│   └── OCEAN_DMS/           # BODC/SOLAS 해수 DMS 월별 기후값(해양 파일 DMS용)
├── CASES/BUSAN/202601/     # 표준 CASE: WPS/OBSGRID/WRF/MCIP/EMIS/CMAQ/POST/LOG
├── CASES/BUSAN/TEST_20260901/ # 과거 Noah 시험
│   ├── WPS/
│   ├── WRF/
│   ├── MCIP/
│   ├── EMIS/
│   │   └── MEGAN/           # 도메인별 전처리 설정·스크립트·산출물
│   ├── CMAQ/                # scripts/ ICBC/ OCEAN/ CCTM/ (CMAQ 02 §0.2)
│   ├── POST/
│   └── LOG/
└── SCRIPTS/
    ├── download_fnl.sh
    ├── download_sfcobs.sh
    ├── download_cams.py     # CAMS 다운로드 (원본: docs/cmaq/files/)
    └── CAMS/cams2cmaq_icbc.py  # CAMS → 27KM ICON·BCON 변환 (원본: docs/cmaq/files/)
```

위 구조는 2026-10-08 사용자 제공 경로와 2026-11-15 서버에서 확인한 MEGAN 배치를 반영한다. `src/`는 원본 보관, 모델 본체는 프로젝트 루트, 라이브러리는 `libs/`, 공유 자료는 `DATA/`, 실행 결과는 CASE별로 분리한다. 자세한 역할과 현재/계획 구조는 [WRF/WPS 가이드 §2](../wrf/WRF_WPS_Installation_Guide.md)를 따른다.

부산 MEGAN 전처리의 기준 경로는 사례의 `EMIS/MEGAN/`이다. 재현용 `run_megan_domain.sh`는 프로젝트 루트의 `MEGAN/MEGAN32_Prep_Code_Jan_2022/`에서 전처리 실행 파일을 찾고, 공용 입력은 `DATA/EMIS/MEGAN/`에서 읽는다. `WRF_START`와 `MCIP_STAMP`로 사례의 WRF·MCIP 입력 파일을 지정한다. 도메인별 중간 산출물은 사례의 `EMIS/MEGAN/`, 수행 로그는 사례의 `LOG/`에 저장한다.

설치, 변환기 수정 및 도메인별 재현 절차는 [MEGAN 3.2 입력 전처리 가이드](../megan/01_MEGAN32_Input_Preprocessing_Guide.md)에서 확인한다. 격자별 CCTM 입력 파일은 `DATA/EMIS/MEGAN/GRID/EASTASIA_<도메인>/`에 보관한다.

기존 경로 호환을 위해 프로젝트의 `EMIS/MEGAN`은 `../DATA/EMIS/MEGAN`으로, 사례 바로 아래의 `MEGAN`은 `EMIS/MEGAN`으로 연결하는 심볼릭 링크를 둔다. 새 설정과 문서에는 이동 후 경로를 사용한다.
---

## 4.3 새 시스템 프로젝트 폴더 생성

OS 설치 및 일반 사용자 woogon 로그인 후 실행한다. 모델 설치·자료·CASE는 같은 루트 아래에서 역할을 분리한다.

```bash
mkdir -p /home/woogon/CMAQ_MODEL/{libs,src,DATA/WPS_GEOG,DATA/MET/FNL,DATA/MET/OBS/SFC_LITTLE_R,DATA/EMIS/MEGAN,SCRIPTS,logs/system,logs/ioapi,tests/compiler_mpi}
mkdir -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/{WPS,OBSGRID,WRF,MCIP,EMIS/MEGAN,CMAQ,POST,LOG}
find /home/woogon/CMAQ_MODEL -maxdepth 3 -type d | sort
df -h /home/woogon/CMAQ_MODEL
```

설치 폴더 WRFV4.5.1/WPS-4.5/OBSGRID는 WRF 문서의 소스 압축 해제 단계에서 생성한다. 위 mkdir는 모델을 설치하거나 download_fnl.sh를 생성하지 않는다. libs/src만 있던 예전 구조와 DATA/CASES/SCRIPTS 운영 구조를 구분한다.

## 4.4 재구축 때 읽을 순서

| 단계 | 실제 명령·입력파일 위치 |
|---|---|
| Linux 설치·네트워크·사전 도구 | [Linux 설치 가이드](../linux/Rocky_Linux_Installation_Guide.md) §3~17 |
| Compiler 설치·SSH·MPI 소스 생성 및 실행 | [Compiler/MPI 가이드](../compiler/GNU_Compiler_OpenMPI_Installation_Guide.md) §3~10 |
| HDF5/netCDF 원본 다운로드·빌드·I/O API | [공통 라이브러리](../libraries/Common_Libraries_Installation_Guide.md) §2.1~9 |
| WRF/WPS/OBSGRID 빌드와 표준 CASE 실행 | [WRF/WPS 가이드](../wrf/WRF_WPS_Installation_Guide.md) §4~21 |
| CMAQ 소스·설정·MCIP 빌드·격자·사례 실행 | [MCIP 가이드](../mcip/MCIP_Installation_Guide.md) §5~10 |

이미 설치된 프로그램은 새 CASE에서 재사용한다. 기존 `txt2ioapi`로 만든 LDF는 가이드의 수정된 `setup_megan32.sh`로 변환기를 다시 빌드하고 교체한다. MCIP는 제공 기록 기준 완료이며 SMOKE는 설치·컴파일 및 공식 예제 검증을 완료했다(2026-10-19). 부산 CAPSS 2023은 4개 도메인, HTAP_v3.2는 27·09·03KM 처리 완료(사용자 실행 기록 기준). 01KM 국외 제외. [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)과 운영 LDF 일치 확인은 완료됐다. 과거 Noah CCTM 시험 실행은 2026-12-11 완료했다. 202601 PX WRF·MCIP는 2026-12-24 완료했으며, 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. ISAM·자동화는 후속 검증 단계이다. 실제로 성공한 명령이 확보되는 즉시 해당 기존 문서 체계에 기록한다. FNL 다운로드 스크립트 원문·파일 생성·시작/종료 UTC 인자·기간별 검사 명령은 [WRF/WPS §15.2](../wrf/WRF_WPS_Installation_Guide.md#fnl-download)에 통합했다.

# 5. Linux 기본 환경

## 5.1 권장 Linux

1차 후보:

- Ubuntu 24.04 LTS
- Rocky Linux 9 계열

선정 시 기존 운영 시스템의 OS 및 compiler compatibility를 우선 확인한다.

## 5.2 기본 개발도구

필수 또는 권장 패키지:

- gcc
- g++
- gfortran
- make
- cmake
- m4
- perl
- bash
- csh / tcsh
- git
- wget
- curl
- awk
- sed
- tar
- gzip
- bzip2
- flex
- bison
- environment-modules 또는 Lmod

---

# 6. Compiler 및 병렬환경

## 6.1 GNU

초기 기준:

- gcc
- g++
- gfortran

장점:

- 무료
- WRF/CMAQ 공식 문서 지원
- 사용 사례가 많음
- 개인 workstation 구축에 적합

## 6.2 Intel oneAPI

필요 시 별도 설치 검토.

주의:

- 과거 ifort 기반 시스템과 최신 ifx 시스템의 옵션 차이를 확인
- 기존 CMAQ/SMOKE/WRF 운영 스크립트가 Intel compiler에 의존하는지 확인

## 6.3 MPI

기본:

- OpenMPI

필수 확인:

```bash
which mpicc
which mpif90
which mpirun
mpirun --version
```

WRF dmpar 및 CMAQ 병렬 실행에 사용한다.

---

# 7. 공통 라이브러리

## 7.1 기본 구성

권장 설치 순서:

```text
zlib
→ HDF5
→ netCDF-C
→ netCDF-Fortran
→ I/O API
```

필요에 따라:

- libpng
- JasPer
- curl
- compression library

를 포함한다.

## 7.2 netCDF

WRF와 CMAQ에서 공통으로 사용하는 핵심 라이브러리.

필수:

- netCDF-C
- netCDF-Fortran

확인 명령:

```bash
nc-config --all
nf-config --all
```

## 7.3 I/O API

CMAQ 및 SMOKE 모델링 체계의 핵심 입출력 라이브러리.

주요 역할:

- Models-3 파일 입출력
- 날짜/시간 처리
- grid descriptor
- 자료 변환
- QA utility

---

# 8. WRF/WPS/OBSGRID 표준 구축 요구사항

## 8.1 목적

기상 입력자료를 사용하여 CMAQ domain에 대응하는 3차원 기상장을 생산한다.

## 8.2 입력자료 후보

- NCEP FNL
- GFS
- ERA5
- 기존 운영시스템 자료

2026-12-17 표준 결정: 과거 재현에는 FNL(ds083.2)과 NCEP ADP 지상관측(ds461.0, little_r)을 사용하고 OBSGRID 및 window_obs를 필수 구성으로 채택한다. GFS 예보는 기존 Noah 체계를 유지한다. ERA5 등 기타 후보와 예보 PX 적용은 별도 검토한다.

## 8.3 WPS 처리

```text
geogrid.exe
→ ungrib.exe
→ metgrid.exe
→ OBSGRID (지상관측 반영; metoa_em, wrfsfdda 생성)
```

## 8.4 WRF 처리

```text
real.exe (metoa_em)
→ wrf.exe (PX/ACM2, wrfsfdda 토양 조정)
→ MCIP → CMAQ (CTM_WB_DUST=Y)
```

결과:

```text
wrfout_d01_*
wrfout_d02_*
...
```

## 8.5 확인 항목

- projection
- domain nesting
- horizontal resolution
- vertical layers
- physics options
- PBL scheme
- land surface model
- microphysics
- radiation
- cumulus scheme
- SST 처리
- soil initialization
- nudging 여부

기존 운영 시스템 namelist를 확보하면 우선 비교분석한다.

## 8.6 버전 및 빌드 확인사항

- 버전: WRF 4.5.1, WPS 4.5 (§3.5 CMAQ 5.5 기준)
- WRF용 `NETCDF`는 별도 설치된 C/Fortran 라이브러리를 묶은 `libs/netCDF-WRF` 통합 링크 디렉터리로 구성 완료했다. 이번 CMAQ 프로젝트 설정도 §3.5.3의 통합 링크 경로를 사용한다.
- WPS GRIB2 라이브러리 libpng 1.2.50, JasPer 1.900.1은 `libs/grib2`에 설치 완료했다. 현재 FNL GRIB2 입력을 사용한 ungrib·metgrid 성공이 확인되었다.
- 빌드 스크립트용 `tcsh`(csh)를 설치하고 `perl`, `m4`를 확인했다.
- 표준 구성은 WRF PX LSM·ACM2 PBL, OBSGRID 및 CMAQ 날림먼지이다. 202601 namelist와 WRF·MCIP 실행은 검증 기록을 확보했으며, 27KM CCTM 1시간 시험은 성공했으며, 전체 연결은 별도 검증이 필요하므로, [표준 가이드 §15~21](../wrf/WRF_WPS_Installation_Guide.md#case-run)을 따른다.

현재 상태: **과거 Noah 기반 WRF/WPS 재현 검증 완료.** `TEST_20260901_REPEAT`에서 WPS→real.exe→WRF dmpar 4코어가 정상 종료했고 `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00`을 확인했다. 이는 [WRF/WPS 가이드 부록 B](../wrf/WRF_WPS_Installation_Guide.md#legacy-noah-case)에 기록된 검증이며 공식 benchmark 완료를 뜻하지 않는다. Phase 4 MCIP 완료 입력은 별도 CASE `TEST_20260901`이다.

표준 OBSGRID·window_obs 설치, 1월 관측 176/176 시각·WPS met_em 704개·OBSGRID d01~d04·PX real.exe 완료. 2026-12-24 PX WRF 1050시간 정상 종료(재시작 1회), 도메인별 1051개 시각 연속성 및 MCIP 4개 도메인 정상 종료 기록을 확보했다. CMAQ 날림먼지 연계·성능 검증은 예정이며 FNL 과거 재현 CASE용이다. GFS 예보 체계는 기존 Noah를 유지한다.

설치 시 확인한 중요 사항(상세 기록: [WRF/WPS 설치 가이드](../wrf/WRF_WPS_Installation_Guide.md)):

- §10.3: `landread.c.dist` 대체는 현재 basic nesting에서 허용하며, 향후 moving nest 사용 시 RPC/TIRPC 및 원본 `landread.c` 사용 여부를 재검토한다.
- §10.7: WRF warning 103건은 실행파일 생성에 영향을 주지 않았고 fatal/link 오류는 확인되지 않았다. 최종 동작 여부는 실제 테스트 case 실행으로 검증한다.
- §11.5: OpenMPI module의 `MPI_LIB`가 WPS 링크 명령과 충돌하여 `LC_ALL=C MPI_LIB= ./compile`로 해결했다. `MPI_LIB=`는 WPS compile 명령에만 적용하고 전역 MPI 환경은 유지한다.

---

# 9. MCIP 구축 요구사항

## 9.1 목적

WRF 결과를 CMAQ 및 배출처리에 사용할 수 있는 기상 입력파일로 변환한다.

흐름:

```text
wrfout
→ MCIP
→ METCRO2D
→ METCRO3D
→ GRIDCRO2D
→ GRIDDOT2D
→ 기타 CMAQ 입력
```

## 9.2 확인 항목

- WRF와 CMAQ horizontal grid 일치
- 연직층 수: MCIP 5.x는 layer collapsing 기능이 없어 이번 CASE는 WRF 34층 사용
- land-use mapping
- time zone
- 시작/종료시간
- MCIP 버전: 5.5, 설치 소스 기록은 `main` 커밋 `9bd3734`의 `PREP/mcip`
- CMAQ 입력 호환성: MCIP 정상 변환 및 수평 격자 일치 확인. CCTM 읽기·실행은 Phase 6에서 검증

현재 **Phase 4 완료** 기록은 [MCIP 구축 가이드](../mcip/MCIP_Installation_Guide.md) §10.6을 따른다. `TEST_20260901`의 d01~d04가 모두 `NORMAL TERMINATION`, 34층·48개 시간 기록(47시간 구간) 출력 및 이전 GRIDDESC 일치로 기록되었다. 수평 격자 일치는 기존 15층 배출량·IC/BC를 그대로 사용할 수 있다는 뜻이 아니다.

---

# 10. SMOKE 구축 요구사항

## 10.1 목적

배출량 인벤토리를 CMAQ용 공간·시간·화학종 해상도로 변환한다.

기본 처리:

```text
Emission Inventory
→ Spatial Allocation
→ Temporal Allocation
→ Chemical Speciation
→ Elevated Point Source Processing
→ Merge
→ CMAQ-ready Emissions
```

## 10.2 초기 구축

1. SMOKE 5.3 최초 설치·컴파일 완료(2026-10-10), 포인터 초기화 수정 후 재구축·공식 예제 검증 완료(2026-10-19). 실행파일 36개·내부 라이브러리 3개; [설치 가이드](../smoke/01_SMOKE_Installation_Guide.md)
2. SMOKE 공식 ExampleCase-v3 실행·결과 검증 완료(2026-10-19, 사용자 제공 문서 기준)
3. 기존 국내 배출량 처리방식 분석
4. 국내 CAPSS 처리
5. 국외 HTAP_v3.2 처리(27·09·03KM)
6. 국내외 인위 배출 병합 및 CCTM 입력 확인
7. 부산 사례의 최종 merge·부문 합계 QA 및 CMAQ 입력 시험 연계 완료; 상세 물리량 QA는 후속 과제

재구축 시 컴파일 전에 `Makeinclude`의 GNU 옵션·netCDF 경로·rpath와 `procar2pt.f` 지역 포인터 15개 초기화를 적용한다. 예제 실행 전 `directory_definitions.csh`의 설치·실행파일·I/O API 경로를 수정하고, 최종 병합 전 `sectorlist_2022he_cb6_22m_withbeis_withrwc`의 교육 서버 경로를 실제 경로로 변경한다. 절차는 [설치 가이드 §6·§10.3](../smoke/01_SMOKE_Installation_Guide.md), 소스 수정 근거는 [포인터 초기화 기록](../smoke/90_SMOKE_procar2pt_Fix.md)을 따른다.

수정본 4개는 `docs/smoke/files/`에 보관했다. 예제 `afdust_adj`는 EPA 제공 Intel 보조 실행파일을 사용했으며, 부산 적용 전 GNU 빌드 또는 대체 방법을 확인한다. 기존 설치본·입력·로그·결과는 백업하며, 오류 검색 0건만으로 성공 판정하지 않고 종료 상태·단계별 정상 종료·산출물 날짜·격자·화학종·단위·수치 QA를 함께 확인한다.

---

# 11. 국내 인위배출량 처리 요구사항

대상:

- CAPSS
- 자체 구축 인벤토리
- 필요 시 지자체 상세 배출자료

처리 항목:

- 점오염원
- 면오염원
- 이동오염원
- 도로이동오염원
- 비도로이동오염원
- 산업
- 발전
- 농업
- 선박
- 항공 등

검토사항:

- 기준연도
- 좌표계
- SCC 또는 source category 체계
- 시간분배 profile
- 공간 surrogate
- chemical speciation
- 배출량 단위
- 수직분배
- plume rise

---

# 12. 국외 인위배출량 처리 요구사항

부산 사례는 HTAP_v3.2를 적용한다. 27·09·03KM 처리 완료 및 01KM 제외 판단은 [05 국외 처리 가이드](../smoke/05_HTAP_v32_Reproduction_Checklist.md) §8.4·§9를 따른다. 아래 REAS 절차는 검토 당시의 후보 자료 처리 요구사항이다.

## 12.1 대상

주요 후보:

- REAS
- 기타 동아시아 배출 inventory
- 필요 시 중국/일본/국제 선박 배출 inventory

## 12.2 REAS 처리 시 요구사항

확인 항목:

- 버전
- base year
- spatial resolution
- temporal resolution
- species
- units
- projection
- longitude/latitude grid
- vertical information

처리 절차 예:

```text
REAS 원자료
→ 변수/단위 확인
→ domain subset
→ 좌표 및 grid 변환
→ CMAQ grid 재격자화
→ temporal allocation
→ chemical speciation
→ CMAQ mechanism species mapping
→ I/O API 또는 CMAQ-ready netCDF 변환
→ 국내 배출과 merge
```

## 12.3 중복 처리 검토

특히 다음 영역의 중복 여부를 반드시 확인한다.

- 대한민국 영역
- 선박
- 항공
- 국경지역
- point source
- biomass burning

---

# 13. 자연배출량 처리 요구사항

## 13.1 식생배출

**결정(2026-11-11):** 기존 운영방식(27·9km MEGAN v2.04, 3·1km BEIS 3.12)을 확인했고, 새 체계는 **CMAQ 5.5 CCTM 인라인 MEGAN 3.2를 4개 도메인에 공통 적용**한다. 토양 NO는 YL95를 쓰며(과거 시험 Noah, 표준 PX에서도 YL95 유지), SMOKE에서는 생물성 부문을 처리하지 않는다. 근거·설정·후속 결정 사항은 [배출량 개선 계획 §9](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-inline-megan)를 따른다. 부산 4개 도메인의 CT3·EFMAP·LDF를 생성했다. 수정한 변환기로 별도 시험에서 4개 도메인의 LDF가 원본 EFP CSV와 일치함을 확인했다. 운영 LDF와 사례 수정본의 일치 확인 및 인라인 MEGAN의 CCTM 연결·시험 실행은 완료되었다(2026-12-10~11). 실제 식생배출량의 정량적 적정성은 별도 검증이 필요하다. 전처리 경로와 절차는 §4.2 및 [MEGAN 3.2 입력 전처리 가이드](../megan/01_MEGAN32_Input_Preprocessing_Guide.md)에서 확인한다.

후보(검토 당시):

- MEGAN
- BEIS

확인 항목(입력 생성·CCTM 설정 시 기록):

- emission factor
- plant functional type
- land cover
- LAI
- light dependence
- temperature dependence
- YL95 토양 NO 및 날짜별 재시작 상태

## 13.2 기타 자연배출

표준 포함: Sea salt(공통), Windblown dust(FNL/PX 재현 `CTM_WB_DUST=Y`, GFS/Noah 예보 `N`; PX MCIP 완료, 27KM PX CCTM 1시간·모듈 초기화 성공, 실제 배출 검증 예정).

추가 필요 시 포함:
- Wildfire / biomass burning
- Lightning NOx
- Marine gas

토양 NO는 §13.1의 MEGAN YL95에서 계산한다.

중복 입력을 방지하기 위해 CMAQ inline emission과 외부 SMOKE emission을 동시에 사용할 때 설정을 명확히 확인한다.
---

# 14. CMAQ 구축 요구사항

## 14.1 핵심 모델

- CMAQ CCTM

## 14.2 주요 설정항목

- CMAQ version: 5.5 (`CMAQv5.5.0.3_11Jul2025`, §3.5)
- chemical mechanism
- aerosol module
- photolysis
- deposition
- emission streams
- IC/BC
- vertical layers
- domain
- start/end date
- restart
- MPI processor layout

## 14.3 초기 검증

공식 benchmark 수행 후 reference result와 비교한다.

CMAQ 5.5 공식 benchmark:

- 사례: 2018년 7월 1~2일, 2일 모의
- 영역: 미국 북동부 12 km(12NE3), 100 × 105 격자, 35층
- 화학기작: `cb6r5_ae7_aq`, 건성침적 `m3dry`
- 입력자료: `CMAQv5.4_2018_12NE3_Benchmark_2Day_Input.tar.gz`
- 비교용 출력: `output_CCTM_v55_gcc_Bench_2018_12NE3_cb6r5_ae7_aq_m3dry.tar.gz`
- 출처: CMAS Center Data Warehouse(AWS S3, `v5_5/`)

benchmark 입력에는 MCIP 기상자료, 배출량, IC/BC가 포함되어 있으므로 WRF/SMOKE 구축 이전에도 수행할 수 있다.

---

# 15. CMAQ-ISAM 구축 요구사항

## 15.1 목적

다음 항목의 기여도를 정량화한다.

- 지역별
- 국가별
- 배출부문별
- source sector별
- 특정 배출원별

## 15.2 적용 목표

예시:

```text
한국
중국
일본
북한
해상
기타 동아시아
```

또는

```text
산업
발전
도로이동
비도로
선박
농업
주거
자연배출
```

등으로 source tagging 체계를 구축한다.

기존 CAMx PSAT/OSAT 분석체계와 비교·연계할 수 있도록 설계한다.

---

# 16. CMAQ-DDM-3D

필요 시 구축.

ISAM이 source contribution을 계산하는 데 비해 DDM-3D는 배출량 변화에 대한 농도 민감도 분석에 활용한다.

초기 구축 우선순위는 ISAM보다 낮게 둔다.

---

# 17. 초기 및 경계조건(IC/BC)

검토 대상:

- global model 기반 BC
- nested CMAQ
- profile 기반 IC/BC
- 기존 시스템 방식

확인 항목:

- 외부 모델
- chemical species mapping
- time interpolation
- vertical interpolation
- domain boundary processing

---

# 18. 후처리 및 검증

## 18.1 도구

- R
- Python
- VERDI
- NCO
- CDO
- netCDF utilities

## 18.2 모델 평가

필요한 통계:

- MB
- MNB
- MNE
- NMB
- NME
- RMSE
- correlation
- IOA
- 시간별/일별 비교
- 공간분포 비교

## 18.3 관측자료

후보:

- 도시대기측정망
- 국가대기측정망
- 기상관측망
- 위성자료
- 별도 연구자료

---

# 19. Case 기반 운영체계

최종 시스템은 프로그램별 설치폴더와 사례별 실행폴더를 분리한다.

현재 실행 사례는 `/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901`이다. 내부 폴더는 `WPS`, `WRF`, `MCIP`, `EMIS`, `CMAQ`, `POST`, `LOG`이며, `config`와 `ISAM`은 향후 확장 계획이다. 실행은 CASE 폴더에서 모델 실행파일의 절대경로를 직접 호출한다. [실행 기준](../wrf/WRF_WPS_Installation_Guide.md)을 따른다.

case별 변경항목:

- 기간
- domain
- 기상자료
- 배출량
- 배출 시나리오
- chemical mechanism
- IC/BC
- source tag
- processor 수

공통 프로그램은 다시 compile하지 않는다.

---

# 20. 자동화 목표

현재 운영은 CASE 폴더에서 WPS/WRF 실행파일을 절대경로로 직접 호출한다. `run_case.sh`는 아직 구현되지 않은 장기 자동화 목표이며 다음 호출은 계획 예시이다.

예:

```bash
./run_case.sh BUSAN/TEST_20260901
```

또는

```bash
./run_case.sh   --start 2023-07-01   --end 2023-07-10   --domain BUSAN_D03   --met FNL   --emis CAPSS_HTAP   --cmaq 5.5   --isam yes
```

단계별 성공 여부를 log로 기록하도록 한다. 아래 `OK`는 향후 성공 로그의 형식 예시이며 현재 실행 상태가 아니다. WRF 재현 검증·MCIP 정상 변환과 SMOKE 설치·컴파일·공식 예제 검증(2026-10-19)은 제공 기록 기준 완료이며, 부산 국내·국외 부문 처리 현황은 §22 Phase 5를 따른다. [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)과 운영 LDF 일치 확인은 완료됐다. CMAQ CCTM 시험 실행은 완료되었으며 ISAM 실행은 미완료이다.

```text
01_WPS      OK
02_WRF      OK
03_MCIP     OK
04_SMOKE    OK
05_CMAQ     OK
06_ISAM     OK
07_POST     OK
```

---

# 21. 기존 운영시스템 분석 계획

현재 운영 중인 시스템을 신규 Linux desktop에 재현하기 위해 다음 자료를 순차적으로 분석한다.

## 21.1 시스템 정보

- OS
- compiler
- MPI
- netCDF
- I/O API
- WRF
- WPS
- SMOKE
- CMAQ
- MCIP
- 관련 라이브러리

## 21.2 디렉터리 구조

권장 확인:

```bash
tree -L 2
```

또는

```bash
find . -maxdepth 2 -type d
```

## 21.3 주요 실행 스크립트

우선순위:

1. CMAQ CCTM run script
2. 전체 workflow script
3. MCIP script
4. SMOKE script
5. HTAP_v3.2 처리 스크립트
6. 도메인별 MEGAN 입력 생성 절차는 [MEGAN 3.2 입력 전처리 가이드](../megan/01_MEGAN32_Input_Preprocessing_Guide.md)에 정리했다. 운영 LDF와 사례 수정본의 일치 확인 및 인라인 MEGAN의 CCTM 연결·시험 실행은 완료되었다(2026-12-10~11). 실제 식생배출량의 정량적 적정성은 별도 검증이 필요하다.
7. WRF/WPS namelist
8. 후처리 script

## 21.4 입력파일 header 확인

예:

```bash
ncdump -h filename.nc
```

이를 통해 다음 정보를 확인한다.

- dimension
- species
- units
- grid
- time structure
- vertical layers
- metadata

---

# 22. 단계별 구축 계획

## 현재 진행상황 (2026-12-31 기준)

실제 설치 명령과 확인 결과는 [공통 라이브러리 구축 기록](../libraries/Common_Libraries_Installation_Guide.md) 및 [WRF/WPS 설치 가이드](../wrf/WRF_WPS_Installation_Guide.md)을 기준으로 한다.

- **Phase 2 완료**: GNU GCC/GFortran 11.5.0 및 OpenMPI 설치·동작 확인, 시스템 zlib 확인, HDF5 1.14.6, netCDF-C 4.9.3, netCDF-Fortran 4.6.2 설치·검증 완료.
- **I/O API 3.2-20200828 완료**: `Linux2_x86_64gfort10`, `nocpl`, OpenMP 미사용 구성으로 라이브러리·모듈·M3TOOLS 빌드와 링크·실행 테스트 완료. 환경변수 등록 및 경로 확인 완료.
- I/O API 라이브러리·모듈·실행파일: `/home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/Linux2_x86_64gfort10`.
- I/O API include: `/home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/ioapi/fixed_src`.
- **모델 버전 확정 (2026-10-03)**: CMAQ 5.5(`CMAQv5.5.0.3_11Jul2025`)를 기준으로 MCIP(CMAQ 포함), WRF 4.5.1, WPS 4.5로 결정. 상세 기준은 §3.5.
- **Phase 3 WRF/WPS 재현 검증 완료**: `TEST_20260901_REPEAT`에서 WPS·real.exe·WRF dmpar 4코어 정상 종료. `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인. 원본 CASE `TEST_20260901`의 MCIP 변환 기록과 구분한다.
- **Phase 3 표준 FNL/PX (2026-12-24 완료)**: OBSGRID·window_obs 설치, 지상관측 176/176, met_em 704개, OBSGRID d01~d04 및 PX real.exe·wrf.exe 정상 종료(1050시간, restart 1회). 도메인별 1051개 시각 연속성 확인; [WRF §20](../wrf/WRF_WPS_Installation_Guide.md#wrf-run).
- **Phase 4 MCIP 과거 Noah 시험 완료 (2026-10-09)**: CMAQ 5.5 저장소(`src/CMAQ_REPO`)와 프로젝트 폴더(`CMAQv5.5`) 생성, `config_cmaq.csh` gcc 경로 설정, MCIP gfortran 컴파일 완료. `TEST_20260901` d01~d04를 이전 운영체계 격자(EASTASIA 27KM/09KM/03KM/01KM)로 변환해 GRIDDESC 일치, 34층, 48개 시간 기록(47시간 구간) 출력 확인. 상세는 [MCIP 구축 가이드](../mcip/MCIP_Installation_Guide.md).
- **Phase 4 표준 PX MCIP (2026-12-24 완료)**: `202601` 4도메인 NORMAL TERMINATION, PX 인식, stamp `2025122001`(2025-12-20 01 UTC~2026-02-01 18 UTC, 1050개 시각). 물리량 상세 QA와 PX CCTM 입력 호환성은 별도 검증; [MCIP §10.9](../mcip/MCIP_Installation_Guide.md#px-mcip-case).
- **소스 기준**: MCIP 설치에는 당시 `main`을 사용했다. CCTM은 `CMAQv5.5.0.3_11Jul2025` 태그로 빌드·벤치마크를 마쳤다. 2026-10-08 UTC(한국시간 10-09) 공개된 `CMAQv5.5.0.4_08Oct2026`은 §3.5.4 재검토 대상이다.
- **Phase 5 SMOKE 공식 예제 검증 완료 (2026-10-19)**: 설치·컴파일 및 공식 SMOKE-ExampleCase-v3 검증 완료(2026-10-19, 사용자 제공 문서 기준). 최종 병합 31개·굴뚝/inline 파일 1,032개 생성 기록. 부산 CAPSS 2023은 4개 도메인, HTAP_v3.2는 27·09·03KM 처리 완료(사용자 실행 기록 기준). 01KM 국외 제외. [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) 4개 도메인 × 2일 완료(부문 합계 일치). 운영 LDF와 사례 수정본의 일치 확인 및 인라인 MEGAN의 CCTM 연결·시험 실행은 완료되었다(2026-12-10~11). 실제 식생배출량의 정량적 적정성은 별도 검증이 필요하다. `procar2pt.f` 지역 포인터 초기화 수정 후 전 부문·최종 병합 완료. EPA Intel 보조 실행파일 사용 예외와 수정본 4개(`docs/smoke/files/`)는 [SMOKE 가이드](../smoke/01_SMOKE_Installation_Guide.md)에 기록한다.
- **Phase 6 부산 CCTM 시험 실행 완료 (2026-12-10~11)**: CAMS → 27KM ICON·BCON 변환, 27 → 09 → 03 → 01KM CCTM 2일 정상 종료(병합 배출·점오염원 inline·inline MEGAN·해양 DMS 연결). 절차는 [CMAQ 02](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), 자료 한계와 개선 과제는 [CMAQ 03](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md).
- **202601 후속 진행(12-30)**: 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함). [CMAQ 02 §12](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).
- **202601 첫날 시험(12-31)**: 2026-12-31 제공 서버 기록: 2025-12-20 01 UTC~12-21 00 UTC 27KM PX CCTM 정상 종료(23시간, PE 4개, 9,674초). 기존 연결 실행은 미생성 MEDIA_CONC를 필수 검사하여 중단됐으며, 사용자 수정판에서 기존 출력 검사 통과. 09·03·01KM 연결, 2일차 재시작 및 추가 보완판의 서버 실행은 미검증. [CMAQ 02 §12.4](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).
- **다음 작업**: 1·2일차 연결·재시작·정리 검증 및 2026년 월별 계산, 기존 CMAQ 4.7.1 및 관측 비교. OMI 갱신·월 경계·스핀업·디스크 관리 및 ISAM은 후속 과제.

완료 상태는 사용자 제공 실행 기록과 기존 문서에 기재된 종료 메시지·시간·격자 확인 결과를 근거로 한다. 이번 문서 검토에서는 Linux 서버의 원본 로그·netCDF 파일을 직접 열거나 모델을 재실행하지 않았다. CMAQ CCTM 시험 실행은 제공 기록상 완료되었다. 입력 결측값·물리량의 상세 QA 및 기존 15층 자료를 새 34층 체계에 직접 재사용할 수 있는지는 별도 검증 대상이다.

아래 Phase 목록은 전체 구축 계획이며, 이후 단계의 완료 기록이 아니다.

## Phase 0. 기존 시스템 조사

- 기존 운영 Linux 시스템 정보 수집
- 디렉터리 구조 확인
- 모델 버전 확인
- run script 확보
- 배출자료 처리흐름 파악
- 기존 자료 중 재사용 가능한 항목 확인

## Phase 1. Linux workstation 구축

- OS 설치
- 사용자/디스크 구조 구성
- 개발도구 설치
- shell 환경 설정
- SSH/원격접속 설정
- 저장공간 구성

## Phase 2. Compiler 및 공통 library

- GNU compiler
- OpenMPI
- zlib
- HDF5
- netCDF-C
- netCDF-Fortran
- I/O API

## Phase 3. WRF/WPS/OBSGRID/PX

- 버전: WRF 4.5.1 / WPS 4.5 (§3.5)

| 항목 | 현재 상태 |
|---|---|
| netCDF 통합 링크, libpng 1.2.50, JasPer 1.900.1 | 구성·설치 완료 |
| WRF 4.5.1 | 설치·컴파일·반복 사례 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF 정상 종료 및 d01~d04 종료시각 확인 |
| WPS 4.5 | 설치·컴파일·반복 사례 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF 정상 종료 및 d01~d04 종료시각 확인 |
| WPS_GEOG 및 FNL ds083.2 자료 준비 | 현재 사례 실행에 사용 |
| 과거 Noah `geogrid → ungrib → metgrid → real.exe → wrf.exe` 전체 실행 검증 | `TEST_20260901_REPEAT` 정상 종료, `SUCCESS COMPLETE WRF` 및 d01~d04 최종시각 확인 |
| OBSGRID·window_obs 설치 및 관측/WPS | 완료; 1월 CASE 176 시각, met_em 704개 |
| OBSGRID d01~d04 | 완료; 도메인별 metoa_em 176개, wrfsfdda Time 175 |
| PX real.exe | 완료(2026-12-17) |
| PX wrf.exe | 완료(2026-12-24); 1050시간, 4도메인 각 1051개 시각 연속성 확인 |
| official test | 미완료 |
| 현재 동아시아·부산 4중 격자 사례 | 반복 사례 WRF 및 원본 사례 MCIP 완료(제공 기록 기준); CMAQ base run 시험 완료(2026-12-10~11) |

표준 후속 검증: OBSGRID·window_obs 설치와 1월 관측·WPS·OBSGRID d01~d04·PX real.exe 완료, PX WRF 및 MCIP 4도메인 완료(2026-12-24); CCTM 날림먼지와 기상 성능 검증은 후속 과제. 과거 Noah 반복 검증 CASE는 FNL GRIB2 → FNL:* → met_em → real.exe → WRF 정상 종료까지 완료로 기록되었다. official test는 미완료이며 현재 동아시아·부산 4중 격자 사례 검증과 구분한다.

## Phase 4. MCIP

| 항목 | 현재 상태 |
|---|---|
| compile | 완료. `CMAQv5.5/PREP/mcip/src/mcip.exe` (gfortran) |
| WRF output 변환 | 완료. `TEST_20260901` d01~d04, 2026-08-31 01 UTC ~ 09-02 00 UTC, 34층 |
| PX WRF output 변환 | `202601` 4도메인 정상 종료(2026-12-24), stamp `2025122001`, 도메인별 9개 파일·1050개 시각. 상세 QA 및 CCTM 호환성 검증 예정 |
| 수평 격자 검증 | 완료. 이전 운영체계 GRIDDESC(EASTASIA 27KM/09KM/03KM/01KM)와 원점·셀 수 일치 |

이전 운영체계의 연직층 묶기(`CTMLAYS`, 15층)는 MCIP 5.x에서 삭제된 기능이므로 WRF 34층을 그대로 사용한다. 실행 절차는 [MCIP 구축 가이드](../mcip/MCIP_Installation_Guide.md) §10을 따른다.

## Phase 5. SMOKE

**설치·컴파일 및 공식 예제 검증 완료(2026-10-19). 부산 국내 CAPSS 2023 4개 도메인 및 국외 HTAP_v3.2 27·09·03KM 처리 완료(사용자 실행 기록 기준), 01KM 국외 제외. 부산 공식 병합(4개 도메인 × 2일)과 부문 합계 확인 완료. CMAQ 시험 연계 완료.** [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) 참조. 상세는 [SMOKE 구축 가이드](../smoke/01_SMOKE_Installation_Guide.md)를 따른다.

- [x] SMOKE 5.3 소스 태그 확정·설치, 실행파일 36개 및 내부 라이브러리 3개 컴파일, `ldd` 확인
- [x] 공식 SMOKE-ExampleCase-v3 실행·결과 검증(2026-10-19, 사용자 제공 문서 기준)
- [x] 수정본 4개 저장소 보관·md5 대조 (`docs/smoke/files/`: `Makeinclude`, `procar2pt.f`, `directory_definitions.csh`, `sectorlist_2022he_cb6_22m_withbeis_withrwc`)
- [ ] `afdust_adj` 보조 실행파일의 GNU 빌드·대체 방법 확인 및 결과 비교(예제는 EPA Intel 빌드 사용)
- [x] CAPSS 2023 국내 4부문·4개 도메인 처리 완료(사용자 실행 기록 기준)
- [x] HTAP_v3.2 27·09·03KM 시험 완료(사용자 실행 기록 기준), 01KM 제외
- [x] 국내외 인위 배출 병합 및 CCTM 입력 시험 연계
- [x] [06 공식 병합](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) 및 부문 합계 QA, CCTM 메커니즘 `cb6r5_ae7_aq` 확정과 배출종·단위 대응 확인([03 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism))
- [x] 실제 CCTM 입력 연결 및 실행 검증 (2026-12-10~11, [CMAQ 02](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md))
- [x] 202601 2025/2026 연도별 배출량 처리·병합 및 날짜별 QA(176개 통과, 12-27)

## Phase 6. CMAQ

CCTM `cb6r5_ae7_aq`·`m3dry` 빌드와 EPA 12NE3 벤치마크 2일 정상 종료와 gcc 참조 결과 비교를 확인했다([CCTM 구축 가이드](../cmaq/01_CCTM_Installation_Guide.md)). ICON·BCON 빌드(2026-12-08)와 27KM용 CAMS 자료 다운로드(2026-12-09)를 마쳤다. CAMS → ICON·BCON 변환, 인라인 MEGAN 연결, 27 → 09 → 03 → 01KM CCTM 2일 연속 실행을 검증했다(2026-12-10~11, [CMAQ 02](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md), 한계·개선 과제는 [CMAQ 03](../cmaq/03_Busan_CMAQ_Limitations_and_Improvements.md)). 생물성 실행 설정은 §13.1을 따른다.

- 버전: CMAQ 5.5 (`CMAQv5.5.0.3_11Jul2025`)
- compile
- official benchmark
- 실제 domain base run
- 표준 날림먼지 `CTM_WB_DUST=Y` 및 PX MCIP 입력 27KM 1시간 시험 성공(12-30); 하위·장기 연계 및 실제 배출 검증 예정

## Phase 7. ISAM

미완료. 아래는 예정 작업이다.

- benchmark
- 국가별 tagging
- 배출부문별 tagging
- real case

## Phase 8. 자동화 및 후처리

미완료. 아래는 예정 작업이다.

- case manager
- batch scripts
- logging
- R/Python postprocessing
- 관측자료 검증

---

# 23. 프로젝트 산출물

아래 목록은 계획 당시 산출물명이다. 현재 작성된 설치 가이드는 번호 없는 설명형 파일명을 사용하며, 향후 문서명은 작성 시 확정한다.

| 계획 당시 산출물명 | 현재 저장소 문서 |
|---|---|
| `01_Linux_Workstation_Setup.md` | [Rocky Linux 설치 가이드](../linux/Rocky_Linux_Installation_Guide.md) |
| `02_GNU_Compiler_MPI_Setup.md` | [GNU Compiler 및 OpenMPI 설치 가이드](../compiler/GNU_Compiler_OpenMPI_Installation_Guide.md) |
| `03_NetCDF_HDF5_IOAPI_Setup.md` | [공통 라이브러리 구축 기록](../libraries/Common_Libraries_Installation_Guide.md) |
| `04_WRF_WPS_Install.md` | [WRF/WPS 설치 가이드](../wrf/WRF_WPS_Installation_Guide.md) |
| `05_WRF_Case_Run.md` | 별도 파일 대신 WRF/WPS 통합 가이드 §15~21에 통합 |
| `06_MCIP_Install_Run.md` | [MCIP 구축 가이드](../mcip/MCIP_Installation_Guide.md) |

계획 당시 전체 산출물 목록:

```text
00_CMAQ_Project_Master_Plan.md

01_Linux_Workstation_Setup.md
02_GNU_Compiler_MPI_Setup.md
03_NetCDF_HDF5_IOAPI_Setup.md

04_WRF_WPS_Install.md
05_WRF_Case_Run.md

06_MCIP_Install_Run.md

07_SMOKE_Install.md  → 실제 저장소: docs/smoke/SMOKE_Installation_Guide.md
08_CAPSS_Processing.md
09_REAS_Processing.md
10_Biogenic_Emissions.md

11_CMAQ_Install_Benchmark.md
12_CMAQ_Real_Case.md
13_CMAQ_ISAM.md
14_CMAQ_DDM.md

15_IC_BC_Processing.md
16_PostProcessing_Evaluation.md

17_Case_Automation.md
18_Troubleshooting_Log.md
19_System_Version_Record.md
20_Existing_System_Analysis.md
```

---

# 24. 공식 참고 페이지

## CMAQ

EPA CMAQ:
https://www.epa.gov/cmaq

CMAQ Documentation:
https://www.epa.gov/cmaq/cmaq-documentation

USEPA CMAQ GitHub:
https://github.com/USEPA/CMAQ

CMAS CMAQ:
https://www.cmascenter.org/cmaq/

CMAQ Linux environment:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/Tutorials/CMAQ_UG_tutorial_configure_linux_environment.md

CMAQ compute environment:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch03_preparing_compute_environment.md

CMAQ model inputs:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch04_model_inputs.md

CMAQ simulation:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch05_running_a_simulation.md

CMAQ configuration:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch06_model_configuration_options.md

CMAQ benchmark:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/Tutorials/CMAQ_UG_tutorial_benchmark.md

CMAQ ISAM:
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/Tutorials/CMAQ_UG_tutorial_ISAM.md

WRF-CMAQ (호환 WRF 버전):
https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch13_WRF-CMAQ.md

CMAQ releases / tags:
https://github.com/USEPA/CMAQ/releases

CMAQ benchmark data (v5.5):
https://cmaq-release-benchmark-data-for-easy-download.s3.amazonaws.com/index.html#v5_5/

---

## WRF / WPS

WRF Users Page:
https://www2.mmm.ucar.edu/wrf/users/

WRF User Guide:
https://www2.mmm.ucar.edu/wrf/users/wrf_users_guide/build/html/

WRF compilation:
https://www2.mmm.ucar.edu/wrf/users/wrf_users_guide/build/html/compiling.html

WRF online compilation tutorial:
https://www2.mmm.ucar.edu/wrf/OnLineTutorial/compilation_tutorial.php

WRF GitHub:
https://github.com/wrf-model/WRF

WPS GitHub:
https://github.com/wrf-model/WPS

---

## SMOKE

SMOKE official:
https://www.cmascenter.org/smoke/

SMOKE documentation:
https://www.cmascenter.org/smoke/documentation/5.3/html/

SMOKE Concepts:
https://www.cmascenter.org/smoke/documentation/5.3/html/ch02.html

CMAS Training:
https://www.cmascenter.org/training/classes.cfm

CMAS Forum:
https://forum.cmascenter.org/

---

## CMAS / I/O API

CMAS Center:
https://www.cmascenter.org/

I/O API:
https://cmascenter.org/ioapi/

I/O API GitHub:
https://github.com/cjcoats/ioapi-3.2

---

## netCDF

netCDF-C:
https://docs.unidata.ucar.edu/netcdf-c/current/

netCDF-Fortran:
https://docs.unidata.ucar.edu/netcdf-fortran/current/

---

## OpenMPI

OpenMPI Documentation:
https://docs.open-mpi.org/en/main/

OpenMPI Installation:
https://docs.open-mpi.org/en/main/installing-open-mpi/quickstart.html

---

## GNU Compiler

GCC:
https://gcc.gnu.org/

GNU Fortran:
https://gcc.gnu.org/fortran/

GNU Fortran manual:
https://gcc.gnu.org/onlinedocs/gfortran/

---

## Intel oneAPI

Intel Fortran:
https://www.intel.com/content/www/us/en/developer/tools/oneapi/fortran-compiler.html

Intel oneAPI:
https://www.intel.com/content/www/us/en/developer/tools/oneapi/oneapi-toolkit.html

---

## REAS

NIES REAS:
https://www.nies.go.jp/REAS/

REAS는 버전별 자료기간, species, grid, format이 다를 수 있으므로 실제 사용자료를 확인한 뒤 별도 문서에서 처리방법을 기록한다.

---

# 25. 향후 추가 조사 대상

다음 항목은 기존 운영 시스템 확인 후 확정한다.

- 기존 운영 시스템의 실제 Linux 배포판 및 compiler family(신규 구축 환경은 Rocky Linux 9.8, GNU 11.5.0으로 확인됨)
- WRF version (신규 구축은 4.5.1로 확정, §3.5. 기존 시스템 버전은 비교용으로 확인)
- CMAQ version (신규 구축은 5.5로 확정, §3.5. 기존 시스템 버전은 비교용으로 확인)
- SMOKE version
- chemical mechanism
- aerosol module
- meteorological input
- 현재 사례는 FNL ds083.2 사용; 다른 사례의 GFS/ERA5 변경 여부
- CAPSS 기준연도
- HTAP v3.2(2020년) 적용 확정; REAS는 대안 자료로 검토
- MEGAN/BEIS 사용 여부 (확인: 27·9km MEGAN v2.04, 3·1km BEIS 3.12 — [배출량 개선 계획 §9.1](../smoke/03_SMOKE_Emission_Improvement_Plan.md#legacy-biogenic))
- 화재배출 처리 여부
- 선박 배출원
- sea salt 처리
- windblown dust 처리
- IC/BC 생성방법
- CMAQ nesting 여부
- ISAM tag 체계
- 후처리 도구
- 자동화 방식
- 저장공간 및 backup 체계

---

# 26. 성공 기준

본 프로젝트는 다음 조건을 만족할 때 기본 구축이 완료된 것으로 본다.

1. Linux 시스템에서 WRF/WPS/OBSGRID를 정상 compile하고 PX 기상장 및 CMAQ 날림먼지 연계를 검증할 수 있다.
2. WRF 결과를 MCIP로 정상 변환할 수 있다.
3. SMOKE 5.3 설치·컴파일 및 공식 example case 검증은 완료(2026-10-19, 사용자 제공 문서 기준)이다. 부산 실제 배출량·CMAQ 연계 검증은 별도이며, 종료 상태·정상 종료 기록·날짜·격자·종·단위·수치 QA를 함께 확인한다.
4. CMAQ official benchmark를 reference 수준으로 재현할 수 있다.
5. 실제 동아시아/부산 domain의 WRF-CMAQ base case를 실행할 수 있다.
6. CAPSS 국내 배출량을 CMAQ input으로 사용할 수 있다.
7. HTAP_v3.2 국외 인위 배출량을 해당 도메인의 CMAQ 입력으로 사용할 수 있다.
8. 식생배출을 정상 반영할 수 있다.
9. ISAM을 이용해 지역/배출원 기여도를 계산할 수 있다.
10. 관측자료와 모델 결과를 비교할 수 있다.
11. case별 반복 실행이 가능한 구조를 갖춘다.
12. 전체 설치·실행·오류·수정 이력이 문서화되어 있다.

---

# 27. 프로젝트 운영 원칙

이 문서는 프로젝트의 최상위 기준 문서로 사용한다.

세부 설치 및 분석이 진행되면 다음 사항을 지속적으로 업데이트한다.

- 확정된 버전(§3.5)
- 실제 사용 명령어
- 실제 directory path
- 실제 compiler option
- 기존 시스템에서 확인된 설정
- 변경한 설정
- benchmark 결과
- 오류와 해결방법
- 실제 case run 결과

기존 운영 시스템의 스크립트와 자료는 가능한 한 그대로 분석하되,
단순 복사보다는 각 단계의 역할과 의존성을 이해하여 신규 시스템에 재현 가능한 형태로 정리한다.
