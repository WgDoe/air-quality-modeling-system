# 부산 CMAQ 표준 CASE 운영 및 과거 시험 실행 가이드

> **2026-12-17 표준 운영 결정:** 신규 FNL 과거 재현 CASE에는 [OBSGRID→WRF(PX)→MCIP](../wrf/WRF_WPS_Installation_Guide.md#case-run)를 적용하고 CCTM의 `PX_VERSION Y`, `NOAH_VERSION N`, `CTM_WB_DUST Y`를 표준 목표로 한다. `BDSNP_MEGAN N` 및 YL95 토양 NO는 유지한다. 아래 2026-09 Noah 시험의 스크립트·옵션과 성공 이력은 재현용이며 그대로 표준 CASE에 적용하지 않는다. PX 기반 MCIP 입력의 호환성, 날림먼지 관련 입력·배출량·농도·경계 유입 중복 여부 및 정상 종료를 검증한 뒤 표준 실행 스크립트를 확정한다. `files/mk_cctm.py`는 Noah 시험용으로 보존하고 신규 PX CASE는 [mk_cctm_px.py](files/mk_cctm_px.py)를 사용한다(27KM 1시간 성공; 장기 및 하위 연계 검증 예정). 이 표준은 FNL 과거 재현 CASE용이며, GFS 예보 체계는 Noah 설정을 유지한다([WRF §1.3](../wrf/WRF_WPS_Installation_Guide.md#scope-forecast)).

> **문서 순서:** 00 목차 → 01 설치 → **02 부산 CASE 실행(이 문서)** → 03 자료 한계·개선 과제. [CMAQ 문서 목차](00_README_First.md)를 확인하세요.
>
> **이 문서는 CASE 실행 문서다.** CASE(기간·지역)가 바뀔 때마다 반복한다. 새 시스템에서 한 번만 하는 준비(CCTM·ICON·BCON 빌드, ADS 계정과 CAMS 다운로드·변환 도구 설치, 해양 파일 생성)는 [01 문서](01_CCTM_Installation_Guide.md) 8·9장에 있다. 실제로 실행·확인한 명령과 결과만 기록했다(서버 192.168.1.138, 2026-12-08~11).

<a id="standard-cmaq-case"></a>

## 표준 CASE 운영 (FNL 재현 / GFS 예보, 2026-12-17)

아래 표는 운영 목표이며 FNL/PX CCTM 27KM 1시간 시험은 성공했다. 4도메인 일별 연계와 실제 먼지 배출은 검증 전이다. 기존 TEST_20260901 시험용 스크립트·입력·MD5는 그대로 보존한다. 기존 Noah 시험은 GFS 예보 자체의 검증 완료를 뜻하지 않는다.

**202601 최신 상태(2026-12-31):** PX WRF·MCIP 완료(12-24), SMOKE 국내·HTAP·병합 완료(12-27, 합계 검사 176개 통과),
27KM CAMS ICON·BCON 생성(12-30), PX CCTM 생성기(`mk_cctm_px.py`)로 27KM 1시간 시험 통과(12-30).
CCTM 시작 2025-12-20 01 UTC로 확정, 계획 종료 경계 2026-02-01 00 UTC(43일자). 하루 단위 연결 실행(`run_daily_chain.sh`)의 2026-12-31 제공 서버 기록: 2025-12-20 01 UTC~12-21 00 UTC 27KM PX CCTM 정상 종료(23시간, PE 4개, 9,674초). 기존 연결 실행은 미생성 MEDIA_CONC를 필수 검사하여 중단됐으며, 사용자 수정판에서 기존 출력 검사 통과. 09·03·01KM 연결, 2일차 재시작 및 추가 보완판의 서버 실행은 미검증.

| 항목 | FNL 과거 재현 표준 | GFS 예보 표준 |
|---|---|---|
| 기상 | FNL + 지상관측 → WPS/OBSGRID → WRF(PX/ACM2) | GFS → WPS → 기존 WRF(Noah) |
| MCIP | PX WRF에서 생성, [PX 확인 절차](../mcip/MCIP_Installation_Guide.md#px-mcip-case) | Noah WRF에서 생성 |
| PX_VERSION / NOAH_VERSION | Y / N | N / Y |
| CTM_WB_DUST | Y (27KM 초기화·1시간 시험 성공, 실제 배출 검증 예정) | N |
| MEGAN 및 토양 NO | 인라인 MEGAN 3.2 / YL95, BDSNP_MEGAN N | 동일 |
| IC/BC | 27KM CAMS, 하위 공식 ICON·BCON regrid | 같은 입력 생성 원칙, 예보 자료 가용성 별도 확인 |

### 신규 CASE 실행 순서 및 중단 기준

1. `202601` WRF·[MCIP](../operations/MCIP_CASE_RUN.md) 정상 종료 기록을 확인했다. CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함). 입력 필드·격자·층·시각 상세 QA는 유지한다.
2. `MCIPSTAMP=2025122001`, `CASE_START=2025-12-20`, `CASE_END=2026-01-31` 및 MCIP TFLAG를 기준으로 일별 시각을 맞춘다. 하위 도메인 2일차 이후 BCON의 00 UTC 기록은 `bcon_add_00z.py`로 보완할 계획이며 TFLAG·전날 경계값 일치 검증이 필요하다.
3. SMOKE 2025/2026 연도 분할·병합 및 27KM CAMS ICON·BCON 생성 완료. MEGAN 고정 지도 및 해양 입력의 27KM 1시간 읽기 확인. 날짜·TFLAG·격자·연도 경계 재시작 파일의 연속성을 확인한다.
4. PX CASE는 [`mk_cctm_px.py`](files/mk_cctm_px.py)로 공식 스크립트 사본을 만든다(`mk_cctm.py`는 Noah TEST용으로 보존).
   생성 결과 diff 243줄, 1시간 시험 통과(§12.3).
5. PX 기반 MCIP의 토양수분·온도·토양유형·토지이용·풍속 등 날림먼지 요구 필드와 CCTM 빌드 호환성을 확인한다. 설치 소스/스크립트에서 필요한 파일·변수·단위를 확인하고, 실제 생성 스크립트 diff 및 시작 로그로 PX/Noah/날림먼지 설정을 대조한다. 옵션 불일치 시 중단한다.
6. 27KM부터 정상 종료 및 날림먼지 배출 진단을 확인한 뒤 하위 09→03→01KM을 연계한다. CAMS의 도메인 외부 유입과 도메인 내부 날림먼지 배출은 구분하여 중복 여부, 공간분포, 단위, 음수·결측 및 황사일 PM10 재현성을 점검한다. 실제 검증 전 완료로 표시하지 않는다.

---

## 0. 과거 Noah 시험 진행 순서와 확인 기록

```text
[설치, 한 번]  01 §8.1 ICON·BCON 빌드 / §9.1 CAMS 도구 / §9.2 변환 프로그램 / §9.3 해양 파일
                ↓
[CASE마다]
1장  CAMS 전지구 자료 다운로드 (27KM 초기·경계 원자료)
  ↓
2장  CAMS → 27KM ICON·BCON 변환
  ↓
3장  해양 파일 확인 (실행 날짜의 달)
  ↓
4장  실행 스크립트 만들기 (공식 스크립트 → CASE 사본: CCTM, ICON, BCON)
  ↓
5장  27KM CCTM 실행
  ↓
6장  09 → 03 → 01KM: 상위 도메인 CCTM 결과로 ICON·BCON 생성 → CCTM 실행 (도메인마다 반복)
  ↓
7장  결과 확인 (4개 도메인)
  ↓
8장  출력 크기와 디스크 관리

[장기 반복 실행 전]
9장  추가 확인사항 (입력 파일 선택, BCON 00시 보완, 생성기 고정값)
```

**과거 Noah 시험 상태(2026-12-11):** 1~7장 모두 실행·확인했다. 8장은 이번 CASE의 출력 크기 기록이고, 9장은 다른 기간·장기 계산으로 반복하기 전에 확인할 사항이다. 4개 도메인 × 2일이 모두 정상 종료했다(`PROGRAM COMPLETED SUCCESSFULLY`). 이번 CASE의 목적은 구축한 시스템이 끝까지 오류 없이 돌아가는지 확인하는 것이다. 스핀업이 없고 이틀뿐이라 관측값과의 정확도 평가는 하지 않았다. 자료가 없는 부분의 처리와 개선 과제는 [03 문서](03_Busan_CMAQ_Limitations_and_Improvements.md)에 있다.

27KM(가장 바깥 도메인)의 초기·경계조건은 전지구 모델 자료(CAMS)로 만든다. 09·03·01KM의 경계는 바로 바깥 도메인의 CCTM 결과에서 만들므로 CAMS가 필요하지 않다. CAMS를 쓰는 이유는 동아시아 장거리 수송을 시간·위치별 실제 농도로 경계에 반영하기 위해서이며, CMAQ 기본 연직 프로파일(시공간 고정값)은 쓰지 않기로 했다(2026-12-08).

### 0.1 이번 CASE 기준값

| 항목 | 값 |
|---|---|
| CASE 폴더 | `/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901` (아래에서 `$C`) |
| 계산 기간 | 2026-08-31 01 UTC ~ 2026-09-02 00 UTC (1일차 23시간, 2일차 24시간) |
| 1일차가 01시에 시작하는 이유 | WRF가 08-31 00 UTC에 시작하고, MCIP는 WRF 시작 시각을 빼고 01 UTC부터 만들었다(`mcip_start = 2026-08-31-01:00`). CCTM 기간은 MCIP 기간 안이어야 한다 |
| 도메인 | 27KM(174×128) → 09KM(67×82) → 03KM(83×83) → 01KM(78×70), 모두 34층, LCC(30, 60, 126) |
| 메커니즘·빌드 | `cb6r5_ae7_aq`, `m3dry`, `BLD_CCTM_v55_gcc_cb6r5_ae7_aq_m3dry/CCTM_v55.exe` |
| 프로세서 | 4코어, `NPCOL × NPROW = 2 × 2` |
| 배출 | SMOKE 병합 지면 배출 1개 + 국내 점오염원 inline 1개([SMOKE 06](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md)), 생물성은 CCTM inline MEGAN 3.2([MEGAN 01](../megan/01_MEGAN32_Input_Preprocessing_Guide.md)) |
| 초기·경계 | 27KM: CAMS 변환(`ICON_cams_*`, `BCON_cams_*`), 09·03·01KM: 상위 도메인 CCTM 결과(`ICON_regrid_*`, `BCON_regrid_*`) |

### 0.2 CASE 폴더 구조 (CMAQ 부분)

```text
$C/CMAQ/
├── scripts/                       # 실행 스크립트 (4장)
│   ├── mk_cctm.py, mk_icbc.py     #   생성기 (GitHub files/)
│   ├── bcon_add_00z.py            #   BCON 00시 기록 보완 (6.1)
│   ├── run_cctm_busan.csh (+.diff)  #   생성된 CASE 사본과 공식 원본 대비 변경 기록
│   ├── run_icon_busan.csh (+.diff)
│   └── run_bcon_busan.csh (+.diff)
├── ICBC/<GRID>/                   # 초기·경계조건과 생성 로그 (2장, 6장)
├── OCEAN/orig, OCEAN/<GRID>/      # 해양 파일 (01 §9.3)
└── CCTM/<GRID>/                   # CCTM 출력, LOGS/ (5장, 6장)
    run_cctm_<GRID>.log            # 도메인별 실행 화면 기록
```

## 1. CAMS 전지구 자료 다운로드

ADS 계정·API 토큰, 파이썬 모듈, 다운로드 스크립트 설치는 [01 §9.1](01_CCTM_Installation_Guide.md#cams-tools)에서 한 번만 한다. 이 장은 기간마다 반복하는 다운로드다.

### 1.1 사용 자료

| 항목 | 값 |
|---|---|
| 데이터셋 | ECMWF Atmosphere Data Store(ADS) `cams-global-atmospheric-composition-forecasts` |
| 수평 해상도 | 0.4° × 0.4° (받은 격자 181 × 93) |
| 시간 | 매일 00 UTC 예보의 0~21시간, 3시간 간격 (기간 끝 시각은 전날 예보 24시간) |
| 연직 | 모델층 40~137 (98층, 지면 ~ 약 28 hPa). CMAQ 상단 100 hPa는 약 60층 |
| 영역 | N 55, W 90, S 18, E 162 (27KM `EASTASIA` 영역 위도 19.9~53.9°, 경도 91.7~160.3°에 1° 이상 여유) |
| 형식 | GRIB. 혼합층 계수(`pv`)가 메시지에 들어 있어 연직 보간에 별도 표가 필요 없다 |
| 단위 | 질량 혼합비 kg/kg (지면기압 Pa) |

장기 재분석(EAC4)은 공개 시점이 늦어 최근 기간을 덮지 못하므로 운영 예보 자료를 쓴다.

받는 변수(GRIB `shortName`은 2026-08-31 자료에서 확인):

| 구분 | ADS 변수 → GRIB shortName |
|---|---|
| 지면 | `surface_pressure` → `sp` |
| 가스 14종 | `ozone` → `go3`, `carbon_monoxide` → `co`, `nitrogen_monoxide` → `no`, `nitrogen_dioxide` → `no2`, `nitric_acid` → `hno3`, `sulphur_dioxide` → `so2`, `formaldehyde` → `hcho`, `hydrogen_peroxide` → `h2o2`, `peroxyacetyl_nitrate` → `pan`, `ethane` → `c2h6`, `propane` → `c3h8`, `isoprene` → `c5h8`, `methane` → `ch4_c`, `hydrogen_chloride` → `hcl` |
| 에어로졸 16종 | 황산염 `aermr11`, 질산염 미세·조대 `aermr16`·`aermr17`, 암모늄 `aermr18`, 유기물 친수·소수 `aermr07`·`aermr08`, 블랙카본 친수·소수 `aermr09`·`aermr10`, 생물·인위 SOA `aermr19`·`aermr20`, 황사 3구간 `aermr04`~`aermr06`, 해염 3구간 `aermr01`~`aermr03` |

이 데이터셋에는 **NH3가 없다.** 경계의 NH3는 EPA 기본 프로파일 값으로 채운다(2장, [03 문서](03_Busan_CMAQ_Limitations_and_Improvements.md)).

### 1.2 필요한 기간

CAMS 다운로드 기간은 **CMAQ 실행 기간(스핀업 포함)과 같고, 마지막 날 다음 날 00 UTC까지** 포함한다. CMAQ는 하루를 00 UTC부터 다음 날 00 UTC까지 계산하며 하루치 경계에 시작과 끝 시각이 모두 필요하기 때문이다. WRF·MCIP 기간과도 같아야 한다.

| CMAQ 실행 날짜 (UTC) | 스크립트 인자 | CAMS 필요 시각 |
|---|---|---|
| 2026-08-31 ~ 09-01 (현재 CASE) | `20260831 20260901` | 2026-08-31 00 ~ 09-02 00 UTC |
| 2027-01-01 ~ 01-05 | `20270101 20270105` | 2027-01-01 00 ~ 01-06 00 UTC |
| 위 기간 + 스핀업 7일 | `20261225 20270105` | 2026-12-25 00 ~ 2027-01-06 00 UTC |

날짜를 한국 시간으로 잡으면 UTC로 9시간 앞당겨 계산한다(1월 1일 00시 KST = 12월 31일 15시 UTC).

### 1.3 실행

먼저 요청 계획만 확인한다(`CAMS_DRYRUN=1`: ADS에 요청하지 않음).

```bash
cd /home/woogon/CMAQ_MODEL/SCRIPTS
CAMS_DRYRUN=1 ./download_cams.py 20260831 20260901
```

아무것도 받지 않은 상태의 현재 CASE 계획은 요청 8개다(날짜별 모델층 3개 + 지면기압 1개).

```text
 Missing (variable, time) pairs: 527
 Requests: 8
   2026-08-31 00 UTC run, ml, lead 0-21 h (8), 12 var
   2026-08-31 00 UTC run, ml, lead 0-21 h (8), 12 var
   2026-08-31 00 UTC run, ml, lead 0-21 h (8), 6 var
   2026-09-01 00 UTC run, ml, lead 0-24 h (9), 11 var
   2026-09-01 00 UTC run, ml, lead 0-24 h (9), 11 var
   2026-09-01 00 UTC run, ml, lead 0-24 h (9), 8 var
   2026-08-31 00 UTC run, sfc, lead 0-21 h (8), 1 var
   2026-09-01 00 UTC run, sfc, lead 0-24 h (9), 1 var
```

실제 다운로드는 터미널을 닫아도 계속되도록 `nohup`으로 실행하고, 로그는 `DATA/CAMS/EASTASIA/logs/`에 남긴다.

```bash
mkdir -p /home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/logs
cd /home/woogon/CMAQ_MODEL/SCRIPTS
nohup ./download_cams.py 20260831 20260901 > /home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/logs/download_20260831_20260901.log 2>&1 &
```

진행상황 확인:

```bash
pgrep -fa '[d]ownload_cams'                                                        # 실행 중인지
tail -4 /home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/logs/download_20260831_20260901.log   # 최근 요청·완료
```

로그에서 `request i/N -> 파일명`은 제출, `done … MB, … messages, … min  OK`는 완료다. `OK`는 받은 GRIB 메시지 수가 요청한 수(변수 × 98층 × 시각)와 같다는 뜻이다. 대기 중에는 로그가 바뀌지 않으며 이것이 정상이다.

완료 확인: 같은 기간으로 계획만 다시 보면 빠진 자료가 0이어야 한다.

```bash
CAMS_DRYRUN=1 /home/woogon/CMAQ_MODEL/SCRIPTS/download_cams.py 20260831 20260901 | grep -E 'Missing|Requests'
```

정상 결과: `Missing (variable, time) pairs: 0`, `Requests: 0`.

중간에 실패하거나 멈추면 같은 명령을 다시 실행한다. 스크립트가 이미 받은 파일을 읽어 (변수, 시각) 단위로 확인하고 빠진 것만 요청한다.

### 1.4 저장 위치와 파일 이름

```text
/home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/
├── YYYY/MM/                              # 예보 시작 날짜 기준
│   ├── cams_fc_YYYYMMDD00_sfc.grib       # 지면기압
│   └── cams_fc_YYYYMMDD00_ml_NN.grib     # 모델층 변수 묶음 (NN = 01, 02, ...)
└── logs/download_<시작일>_<종료일>.log
```

- `EASTASIA`는 27KM 격자의 좌표계 이름이다. 이 영역으로 잘라 받은 자료라 폴더 이름에 넣는다.
- 날짜별로 저장하므로 기간이 겹치는 다른 CASE에서 그대로 다시 쓴다.
- 2026-12-08 처음 받은 자료는 이전 방식 이름(`cams_fc_YYYYMMDD00[_f00]_<gas|aer>_<ADS 변수명>.grib`, 변수 1개씩)이다. 새 스크립트도 이 파일들을 읽어 받은 것으로 인식한다.

### 1.5 요청 방식과 ADS 제한

- **요청 한도:** 요청 하나에 10,000 필드(변수 × 층 × 시각)까지다. ADS의 비용 확인 기능(`/costing`, 작업 제출 없음)으로 확인했다: 변수 1개 × 98층 × 8시각 = 784, 한도 `10000.0`. 스크립트는 9,800 필드 안에서 변수를 최대한 묶는다(98층 × 8시각이면 변수 12개).
- **순차 요청:** ECMWF는 요청을 병렬이나 대량 묶음이 아니라 순서대로 보내도록 안내하며, 규정 위반으로 보이는 계정은 일시 정지될 수 있다([ECMWF 포럼, 2026-10-22 공지](https://forum.ecmwf.int/t/data-stores-service-protection-measures-affecting-data-downloads-and-account-access-cds-ads-ewds-ecds/15481)). 스크립트는 요청을 하나씩 보내고 사이에 30초 쉰다. **같은 스크립트를 여러 개 동시에 실행하지 않는다.**
- **대기 시간:** 파일 크기와 관계없이 ADS 대기열에서 기다리는 시간이 대부분이다. 2026-12-08~09에는 요청 하나가 수 분 ~ 5시간 걸렸다. 그래서 요청 수를 줄이는 것이 핵심이다. 처음에는 변수 1개씩 요청해(하루 31개) 하루가 넘도록 끝나지 않아, 묶음 요청(하루 4개)으로 바꿨다.
- **중단할 때:** 스크립트를 멈춰도 이미 제출한 요청은 ADS에서 취소되지 않고 계속 처리된다(2026-12-09 확인: 중단한 요청 2개가 서버에서 완료됨). 중간에 멈출 때는 ADS 웹사이트 오른쪽 위 **Your requests**에서 남은 요청(Accepted·In progress)도 취소한다. 같은 화면에서 요청 상태(Accepted → In progress → Complete)를 볼 수 있다.
- **끝 시각:** 기간 끝(다음 날 00 UTC)은 따로 요청하지 않고 전날 예보의 24시간째로 받는다. 24시간 예보값이라 같은 시각 다음 날 예보의 0시간(분석) 값과 조금 다를 수 있으나 경계조건에 사용했으며 예보 시간 차이에 따른 영향은 별도 평가하지 않았다.

### 1.6 현재 CASE 기록 (TEST_20260901, 서버 192.168.1.138)

| 날짜 (예보 시작) | 받은 파일 | 방식 | 결과 |
|---|---|---|---|
| 2026-08-31 | 변수별 31개 (`cams_fc_2026083100_*.grib`) | 이전 방식, 2026-12-08 | 완료 |
| 2026-09-01 | 지면기압·가스 7종 변수별 8개 | 이전 방식, 2026-12-08~09 | 완료 |
| 2026-09-01 | `cams_fc_2026090100_ml_01.grib` (12변수 × 98층 × 0~21 h, 9,408 메시지, 372 MB) | 묶음 요청 | 2026-12-09 09:10 완료 (대기 1시간 4분 + 처리 53분) |
| 2026-09-01 | `cams_fc_2026090100_ml_02.grib` (11변수 × 98층 × 0~24 h, 9,702 메시지, 354 MB) | 묶음 요청 | 2026-12-09 17:04 완료 (제출 후 7시간 54분) |
| 2026-09-02 00 UTC | `_f00_` 파일 22개 (이전 방식) + `ml_02`의 24시간째 | 혼합 | 완료 |

완료 확인(2026-12-09 17:34): 로그 끝 `CAMS download completed`, 계획 재확인 결과 `Missing (variable, time) pairs: 0`, `Requests: 0`. 전체 1.8 GB (`DATA/CAMS/EASTASIA/2026/08`, `2026/09`).

<a id="cams2cmaq"></a>
## 2. CAMS → CMAQ 27KM ICON·BCON 변환

변환 프로그램 `SCRIPTS/CAMS/cams2cmaq_icbc.py`의 설치는 [01 §9.2](01_CCTM_Installation_Guide.md#cams2cmaq-install)에 있다. CMAQ에는 CAMS를 ICON·BCON으로 바꾸는 공식 도구가 없다(공식 ICON·BCON은 CMAQ 결과 또는 기본 프로파일만 받음). 그래서 이 단계만 공식 프로그램 대신 이 변환 프로그램을 쓴다.

### 2.1 입력과 출력

| 구분 | 파일 |
|---|---|
| 입력: 기상 | `$C/MCIP/27KM/{METBDY3D,METCRO3D,GRIDBDY2D,GRIDCRO2D}_27KM.2026083100.nc` (기간·연직층·기압·공기밀도) |
| 입력: CAMS | `DATA/CAMS/EASTASIA/2026/{08,09}/cams_fc_*.grib` (1장) |
| 입력: 기본 프로파일 | `src/CMAQ_REPO/PREP/bcon/src/profile/avprofile_cb6r3m_ae7_kmtbr_hemi2016_v53beta2_m3dry_col051_row068.csv` (CAMS에 없는 가스) |
| 출력 | `$C/CMAQ/ICBC/27KM/ICON_cams_27KM_2026083101.nc` (MCIP 첫 시각), `BCON_cams_27KM_20260831.nc`, `BCON_cams_27KM_20260901.nc` (UTC 날짜별) |

### 2.2 변환 방법

| 항목 | 방법 |
|---|---|
| 수평 | CAMS 0.4° 격자 → CMAQ 격자 중심 위경도, 쌍선형 보간 |
| 연직 | CAMS 모델층 기압(`a + b × 지면기압`) → MCIP 기압, 로그 기압 선형 보간(범위 밖은 끝값) |
| 시간 | CAMS 3시간 → 1시간 선형 보간. 같은 시각 자료가 여럿이면 예보 시간이 짧은 것 |
| 가스 단위 | kg/kg → ppmV (공기 28.9628 g/mol). CAMS 가스 13종 사용(O3, CO, NO, NO2, HNO3, SO2, HCHO→FORM, H2O2, PAN, C2H6→ETHA, C3H8→PRPA, C5H8→ISOP, HCl). 메탄은 쓰지 않음(CB6은 고정값 사용) |
| 에어로졸 단위 | kg/kg × MCIP 공기밀도(kg/m³) × 10⁹ → µg/m³ |
| 유기물 | OM/OC = 1.8 (`APOC = OM/1.8`, `APNCOM = OM − APOC`), 인위 SOA → `AOLGAJ`, 생물 SOA → `AOLGBJ` |
| 해염 | CAMS 값은 상대습도 80% 질량이라 4.3으로 나눠 건조 질량으로. 1구간 J, 2구간 J 40%·K 60%, 3구간 K |
| 황사 | 1·2구간 J, 3구간 J 11%·K 89% (CAMS 자체 PM2.5 계산의 구간 비율). 성분비는 CMAQ `AERO_DATA.F` 값 |
| 황산염·암모늄·EC | Aitken(I) 1%, 축적(J) 99% |
| CAMS에 없는 물질 | 가스: EPA 기본 프로파일(기압 기준 연직 보간). 에어로졸: 기본 0, 단 황사 성분 분배로 일부 화학종에 질량 할당 |
| 입자 수·표면적 | `NUM*`, `SRF*` = 0 → CCTM이 질량과 기본 모드 크기로 다시 계산 |
| 파일 형식 | MCIP 파일의 격자·연직 속성을 그대로 쓰는 I/O API 파일(ICON GRID3D, BCON BNDY3D 둘레 608칸). 단위 표기 `ppmV`, `ug m-3`, `m-3`, `m2 m-3` |

### 2.3 실행

```bash
C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901
mkdir -p $C/CMAQ/ICBC/27KM
cd /home/woogon/CMAQ_MODEL/SCRIPTS/CAMS
python3 cams2cmaq_icbc.py $C 27KM 2>&1 | tee $C/CMAQ/ICBC/27KM/cams2cmaq_icbc_27KM.log
```

약 2분 30초, 메모리 최대 약 5 GB. 정상 결과(화면과 로그):

```text
MCIP 27KM: 2026-08-31 01 ~ 2026-09-02 00 UTC, 48 h, 34 layers, perimeter 608
CAMS: 2026-08-31 00 ~ 2026-09-02 00 UTC, 17 times
Gases from CAMS: 13, from EPA profile: 120, zero (not in profile): ['SULRXN', 'ISOPRXN', 'IEPOXP', 'TRPRXN', 'SESQRXN', 'PCSOARXN', 'HGIIAER']
ICON -> .../ICBC/27KM/ICON_cams_27KM_2026083101.nc
BCON -> .../ICBC/27KM/BCON_cams_27KM_20260831.nc (24 h)
BCON -> .../ICBC/27KM/BCON_cams_27KM_20260901.nc (25 h)
DONE
```

위 로그의 `48 h`, `24 h`, `25 h`는 시간 기록 수를 나타내는 기존 코드의 출력 표현이다. 전체 48개 기록은 47시간 구간이며, 날짜별 BCON 기록은 각각 24개·25개(공통 경계시각 포함)이다.

`zero`로 나오는 7종은 반응 계수용 가상 물질이거나 수은 에어로졸로, 프로파일에도 없어 0으로 둔다(03 문서 참고).

### 2.4 확인 (2026-12-10)

| 파일 | 시작 | 시각 수 | 물질 수 | 크기 |
|---|---|---|---|---|
| `ICON_cams_27KM_2026083101.nc` | 2026243:010000 | 1 | 224 | 679 MB |
| `BCON_cams_27KM_20260831.nc` | 2026243:010000 | 24 (01시 ~ 다음 날 00시) | 224 | 445 MB |
| `BCON_cams_27KM_20260901.nc` | 2026244:000000 | 25 (00시 ~ 다음 날 00시) | 224 | 463 MB |

- 격자·연직층(34층)·둘레 칸 수가 MCIP와 같고, NaN·음수가 없다.
- 값 점검: 부산 지표 O3 18.5 ppb, PM2.5 4.4 µg/m³, 베이징 CO 321 ppb, 모델 상단 O3 193 ppb, 서쪽 경계 토양먼지(ASOIL) 10 µg/m³. 범위가 합리적이다.
- 사용자가 터미널에서 같은 명령으로 다시 실행해 같은 결과를 얻었다(2026-12-10).

## 3. 해양 파일 확인

해양 파일(OPEN·SURF + 월별 DMS)은 [01 §9.3](01_CCTM_Installation_Guide.md#ocean-files)에서 4개 도메인 × 12개월을 미리 만들어 둔다. CASE마다 할 일은 실행 기간의 달 파일이 있는지 확인하는 것뿐이다. CCTM 실행 스크립트가 날짜마다 그 달 파일을 고른다(`env LC_ALL=C date +%b`: 이 서버는 한국어 로캘이라 `LC_ALL=C`가 없으면 "8월"이 나온다).

```bash
C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901
for G in 27KM 09KM 03KM 01KM; do ls $C/CMAQ/OCEAN/$G/ocean_${G}_dms_{AUG,SEP}.nc; done
```

같은 격자의 다른 기간 CASE는 해양 폴더를 링크해서 쓴다.

```bash
ln -s /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/OCEAN <새 CASE>/CMAQ/OCEAN
```

<a id="cctm-script"></a>
## 4. 실행 스크립트 만들기 (공식 스크립트 → CASE 사본)

CCTM·ICON·BCON 모두 **설치된 공식 실행 스크립트를 생성기로 고친 CASE 사본**을 쓴다. 생성기는 고칠 줄이 공식 스크립트에서 정확히 한 번씩 일치해야 적용하고, 아니면 멈춘다. 공식 스크립트가 바뀌면 바로 드러난다. 바뀐 줄은 `.diff`로 남긴다.

| 생성기 | 공식 원본 (MD5) | 만드는 CASE 사본 |
|---|---|---|
| [`mk_cctm.py`](files/mk_cctm.py) | `CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh` (`39a30cbf79e5d35a040b829512691110`) | `run_cctm_busan.csh` (65줄 변경) |
| [`mk_icbc.py`](files/mk_icbc.py) | `PREP/icon/scripts/run_icon.csh` (`b11bc6dbeded341698d1ea396b931693`), `PREP/bcon/scripts/run_bcon.csh` (`9351526f453174f0a768bfdb5eaadf11`) | `run_icon_busan.csh` (39줄), `run_bcon_busan.csh` (66줄) |
| [`bcon_add_00z.py`](files/bcon_add_00z.py) | — | `run_bcon_busan.csh`가 부르는 보조 스크립트(6.1) |

### 4.1 생성기 받기

```bash
(
set -euo pipefail
REF=main # 재현 기록에는 실제 커밋 SHA를 남긴다.
RAW=https://raw.githubusercontent.com/WgDoe/air-quality-modeling-system/$REF/docs/cmaq/files
S=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/scripts
mkdir -p $S && cd $S
for f in mk_cctm.py mk_icbc.py bcon_add_00z.py; do curl -fsSL -o $f $RAW/$f; done
chmod +x bcon_add_00z.py
md5sum mk_cctm.py mk_icbc.py bcon_add_00z.py
)
```

정상 결과: `mk_cctm.py` `53f8b4a25bc65f4ab2528200653a2494`, `mk_icbc.py` `ef9b693a7272aff25d4f79df16ef37e3`, `bcon_add_00z.py` `247d2d6c926f40c92257071a5e370d0d`.

### 4.2 CASE 값 (다른 기간·CASE에서 바꿀 곳)

| 생성기 | 바꿀 값 | 이번 CASE |
|---|---|---|
| `mk_cctm.py` | `CASE`, `MCIPSTAMP`, `START_DATE`, `END_DATE`, `DAY1_STTIME`, `DAY1_NSTEPS` | `.../TEST_20260901`, `2026083100`, `2026-08-31`, `2026-09-01`, `010000`, `230000` |
| `mk_icbc.py` | `CASE`, `MCIPSTAMP`, `START_DATE`, `END_DATE`, `DAY1_HH` | 위와 같음, `DAY1_HH = 01` |

MCIP가 첫날 00 UTC부터 있으면 `DAY1_STTIME 000000`, `DAY1_NSTEPS 240000`, `DAY1_HH 00`으로 둔다. 그러면 모든 날이 00시에 시작하고 `bcon_add_00z.py`는 쓰지 않는다.

### 4.3 생성

```bash
M=/home/woogon/CMAQ_MODEL/CMAQv5.5
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/scripts
python3 mk_cctm.py $M/CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh run_cctm_busan.csh
python3 mk_icbc.py $M .
chmod +x run_cctm_busan.csh run_icon_busan.csh run_bcon_busan.csh
csh -n run_cctm_busan.csh && csh -n run_icon_busan.csh && csh -n run_bcon_busan.csh && echo syntax-ok
diff $M/CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh run_cctm_busan.csh > run_cctm_busan.diff
diff $M/PREP/icon/scripts/run_icon.csh run_icon_busan.csh > run_icon_busan.diff
diff $M/PREP/bcon/scripts/run_bcon.csh run_bcon_busan.csh > run_bcon_busan.diff
grep -c '^>' run_cctm_busan.diff run_icon_busan.diff run_bcon_busan.diff
md5sum run_cctm_busan.csh run_icon_busan.csh run_bcon_busan.csh
```

정상 결과: `written run_cctm_busan.csh`, `written run_icon_busan.csh run_bcon_busan.csh`, `syntax-ok`, 변경 줄 65 / 39 / 66, MD5 `c2d1ece30a8981e25c5c700e9df770ca` / `dbfa614bb051fe761fafa58e41783f9f` / `829babc4b67dcff0d26517ce9868befe`(이번 CASE 값일 때).

### 4.4 과거 Noah 시험에서 CCTM 실행 스크립트에서 바꾼 것

| 구분 | 공식 벤치마크 | 과거 TEST_20260901 (Noah) |
|---|---|---|
| 환경 | `compiler intel`, 상대경로 | `gcc`, `CMAQv5.5` 절대경로 |
| 도메인 | `2018_12NE3`, 35층 | 환경변수 `GRID`(27KM·09KM·03KM·01KM, 기본 27KM), `GRIDDESC_<GRID>`, 34층 |
| 폴더 | 벤치마크 자료 | `WORKDIR $C/CMAQ/scripts`, `OUTDIR $C/CMAQ/CCTM/<GRID>`, `APPL BUSAN_<GRID>` |
| 기간 | 2018-07-01~02, 00시 24시간 | 2026-08-31~09-01, **첫날 01시 23시간**, 이후 00시 24시간 |
| 프로세서 | 8 × 4 | 2 × 2 |
| 지표모델 | `PX_VERSION Y` | `PX_VERSION N`, `NOAH_VERSION Y` (WRF Noah) |
| 암모니아 양방향 | `CTM_ABFLUX Y`, 비료 NH3 차감 | `N`, `F` (EPIC 비료 자료 없음) |
| 생물성 | BEIS | `CTM_BIOGEMIS_BE N`, `CTM_BIOGEMIS_MG Y`(MEGAN 3.2), `USE_MEGAN_LAI N`(MCIP LAI), MEGAN 입력 `EMIS/MEGAN/<GRID>/{CT3,EFMAP,LDF}_<GRID>.ncf` |
| 초기·경계 | 벤치마크 파일 | 27KM `ICBC/27KM/{ICON,BCON}_cams_*`, 하위 도메인 `ICBC/<GRID>/{ICON,BCON}_regrid_*` (자동 선택) |
| 기상 | 날짜별 MCIP | 전 기간 MCIP 한 벌 `<파일>_<GRID>.2026083100.nc` |
| 배출 | 지면 2 + 점 10 | 지면 1(`merged_nobeis_norwc/emis_mole_all_<날짜>_<GRID>_…`) + 점 1(`kor_point` 굴뚝·시간별 inline), 지역 마스크 없음 |
| 해양 | 엽록소 포함 월별 파일 | `OCEAN/<GRID>/ocean_<GRID>_dms_<MON>.nc` (실행 날짜의 달) |

과거 Noah 시험에서 공식 값을 그대로 둔 주요 설정: `CTM_OCEAN_CHEM Y`(해염·해양 할로겐·DMS), `CTM_WB_DUST N`(바람 날림 먼지, PX 전용), `CTM_LTNG_NO N`(번개 NOx), `BDSNP_MEGAN N`(PX 전용 토양 NO, MEGAN 기본 토양 NO 사용), `CTM_EMISCHK N`, `CTM_MAXSYNC 300`, CONC 전체 층·전체 물질, ACONC 1층·전체 물질, OMI 파일 `OMI_1979_to_2019.dat`. 2일차부터는 공식 스크립트가 재시작(`NEW_START false`)으로 바꿔 전날 `CCTM_CGRID`(초기농도)와 `CCTM_MSOILOUT`(MEGAN 토양 상태)을 이어받는다.

### 4.5 ICON·BCON 실행 스크립트에서 바꾼 것

| 구분 | 공식 원본 | 부산 CASE |
|---|---|---|
| 환경·도메인 | `intel`, `SE53BENCH` | `gcc`, 환경변수 `GRID`(09KM·03KM·01KM). 상위 도메인 자동 선택(09KM ← 27KM, 03KM ← 09KM, 01KM ← 03KM) |
| 입력 | 예제 경로 | `CTM_CONC_1` = 상위 도메인 `CCTM_CONC_v55_gcc_BUSAN_<상위>_<날짜>.nc`, `MET_CRO_3D_CRS` = 상위 `METCRO3D`, `MET_CRO_3D_FIN`·`MET_BDY_3D_FIN` = 대상 도메인 MCIP |
| 출력 | `data/icon`, `data/bcon` | `$C/CMAQ/ICBC/<GRID>/ICON_regrid_<GRID>_<YYYYMMDDHH>.nc`, `BCON_regrid_<GRID>_<YYYYMMDD>.nc`. 실행마다 기존 파일을 지우고 새로 씀 |
| 시각 | 예제 날짜 하루 | ICON: 첫날 `DAY1_HH`시. BCON: CCTM 기간을 날짜별로 반복하며 `SDATE`·`STIME`·`RUNLEN`을 그날 상위 CONC 파일 범위로 지정 |
| 00시 보완 | — | MCIP가 00시가 아닌 시각에 시작하면 2일차부터 `bcon_add_00z.py` 호출(6.1) |

공식 프로그램의 regrid 계산 방법(소스 `m3_bcout.F`, `m3_vinterp.F`): 대상 격자 중심과 위경도가 가장 가까운 상위 격자를 고르고, MCIP 연직 좌표가 지형을 따르는 혼합 좌표라서 **층 높이(ZH) 기준 선형 보간**을 한다(로그: `Vertical interpolation using ZH from the MET_CRO_3D files`). 그래서 상위·하위 도메인의 지형 높이가 다르면 같은 층 번호라도 값이 조금 달라진다.

## 5. 27KM CCTM 실행

### 5.1 1시간 시험 실행 (새 CASE·새 도메인에서 권장)

입력 파일을 모두 읽는지 몇 분 안에 확인한다. 출력은 따로 `CCTM/<GRID>_test1h`에 쓴다.

```bash
C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ
cd $C/scripts
sed -e 's|^ set END_DATE   = "2026-09-01"| set END_DATE   = "2026-08-31"|' \
    -e 's|^set DAY1_NSTEPS = 230000|set DAY1_NSTEPS = 010000|' \
    -e 's|setenv OUTDIR  ${CASE}/CMAQ/CCTM/${GRID}|setenv OUTDIR  ${CASE}/CMAQ/CCTM/${GRID}_test1h|' \
    run_cctm_busan.csh > run_cctm_busan_test1h.csh
chmod +x run_cctm_busan_test1h.csh
mkdir -p ../CCTM
GRID=27KM nohup ./run_cctm_busan_test1h.csh > ../CCTM/run_cctm_27KM_test1h.log 2>&1 &
```

확인: `run_cctm_27KM_test1h.log` 끝의 `CMAQ TIMING REPORT`, `CCTM/27KM_test1h/LOGS/CTM_LOG_00*` 4개 모두 `PROGRAM COMPLETED SUCCESSFULLY`. 로그에서 입력 파일이 열렸는지 본다.

```bash
grep -h -E '"(INIT_CONC_1|BNDY_CONC_1|GR_EMIS_001|STK_EMIS_001|STK_GRPS_001|MEGAN_CTS|OCEAN_1)" opened' $C/CCTM/27KM_test1h/LOGS/CTM_LOG_000* | sort -u
```

이번 결과(2026-12-10): 1시간 계산 7분 44초, 메모리 15.4 GB. 확인 뒤 시험 출력과 시험 스크립트는 지운다.

```bash
rm -rf $C/CCTM/27KM_test1h $C/CCTM/run_cctm_27KM_test1h.log $C/scripts/run_cctm_busan_test1h.csh
```

### 5.2 전체 실행

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/scripts
GRID=27KM nohup ./run_cctm_busan.csh > ../CCTM/run_cctm_27KM.log 2>&1 &
tail -f ../CCTM/run_cctm_27KM.log
```

- 한 번 실행하면 1일차 → 2일차까지 자동으로 이어진다. 날짜별로 CCTM을 따로 실행하고 출력도 날짜별 파일로 남는다.
- `tail -f` 화면은 `Ctrl+C`로 닫아도 계산은 계속된다.
- 진행 시각만 보려면:

```bash
grep 'Processing Day/Time' /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/CCTM/run_cctm_27KM.log | tail -1
tail -f /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/CCTM/run_cctm_27KM.log | grep --line-buffered -E 'Processing Day/Time|TIMING REPORT|Wall Time|ERROR'
```

### 5.3 결과 (2026-12-10)

| 날짜 | 계산 시간 | 걸린 시간 |
|---|---|---|
| 2026-08-31 | 01시부터 23시간 | 10,045초 (2시간 47분) |
| 2026-09-01 | 00시부터 24시간 | 10,428초 (2시간 54분) |

메모리 약 15.4 GB(4코어). 출력(`CCTM/27KM/`, 날짜별): `CCTM_CONC`(매시 농도, 34층·222종, 하루 16~17 GB), `CCTM_ACONC`(시간 평균, 1층), `CCTM_AELMO`(PM2.5·PM10 등 에어로졸 진단), `CCTM_DRYDEP`, `CCTM_WETDEP1`, `CCTM_CGRID`(다음 날 초기농도), `CCTM_MSOILOUT`(MEGAN 토양 상태), `CCTM_BUDGET_*.txt`, `LOGS/`. 전체 35 GB.

## 6. 하위 도메인 (09 → 03 → 01KM)

도메인마다 **상위 도메인 CCTM이 끝난 뒤** 6.1 → 6.2를 반복한다. 순서: 27KM CCTM → 09KM ICON·BCON → 09KM CCTM → 03KM ICON·BCON → 03KM CCTM → 01KM ICON·BCON → 01KM CCTM.

### 6.1 ICON·BCON 생성 (공식 ICON·BCON, regrid)

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/scripts
G=09KM            # 03KM, 01KM 차례로
mkdir -p ../ICBC/$G
GRID=$G ./run_icon_busan.csh >& ../ICBC/$G/run_icon_$G.log
GRID=$G ./run_bcon_busan.csh >& ../ICBC/$G/run_bcon_$G.log
ls -l ../ICBC/$G
```

걸린 시간: 09KM 약 5분, 03KM·01KM 약 1분. 정상 결과(도메인마다):

| 파일 | 시작 | 시각 수 | 물질 수 |
|---|---|---|---|
| `ICON_regrid_<GRID>_2026083101.nc` | 2026243:010000 | 1 | 222 |
| `BCON_regrid_<GRID>_20260831.nc` | 2026243:010000 | 24 | 222 |
| `BCON_regrid_<GRID>_20260901.nc` | 2026244:000000 | 25 | 222 |

로그 끝에 `ERROR`가 없고, BCON 로그에 2일차 `... now starts 2026244:000000, 25 records`가 있다. 물질 수 222는 상위 CCTM CONC 파일의 변수 수와 같다(물질이 아닌 진단 변수 `W_VEL`이 포함되나 CCTM은 쓰지 않는다).

**00시 보완(`bcon_add_00z.py`)이 필요한 이유:** 공식 BCON은 시작 시각 `STIME = 000000`을 "지정 안 함"으로 보고 기상 파일 시작 시각(이번 CASE 01시)으로 바꾼다(소스 `m3_driver.F`). 그래서 2일차 파일이 01시부터 만들어지고, 00시에 시작하는 2일차 CCTM이 읽을 기록이 빠진다. 같은 시각(09-01 00시)의 값은 1일차 파일의 마지막 기록과 같으므로(같은 상위 농도에서 계산) 그 기록을 2일차 파일 앞에 붙인다. MCIP가 00시에 시작하는 CASE(`DAY1_HH 00`)에서는 이 단계를 건너뛴다.

**확인 (2026-12-11):**
- 2일차 00시 기록이 1일차 마지막 기록과 모든 물질에서 같다.
- 공식 계산 방법(가장 가까운 상위 격자 + ZH 기준 연직 선형 보간)을 따로 다시 계산해 비교했다. 주요 14종(O3, NO2, NO, SO2, CO, FORM, ISOP, HNO3, NH3, ASO4J, ANO3J, AECJ, APOCJ, ASOIL)이 상대 차이 0.1% 안에서 09KM 100%, 03KM 99.6~100% 일치.
- 이전에 같은 공식 실행파일을 직접 부르는 방식으로 만든 파일과 값·시각·헤더가 모두 같다(09KM, 03KM).
- NaN 없음, 격자·연직층이 대상 도메인 MCIP와 같음.

### 6.2 CCTM 실행

27KM와 같은 스크립트를 `GRID`만 바꿔 실행한다. 새 도메인은 5.1처럼 1시간 시험 실행을 먼저 해 보는 것을 권한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ/scripts
G=09KM            # 03KM, 01KM 차례로
GRID=$G nohup ./run_cctm_busan.csh > ../CCTM/run_cctm_$G.log 2>&1 &
tail -f ../CCTM/run_cctm_$G.log
```

| 도메인 | 격자 수 (열×행×층) | 계산 간격 | 1일차 | 2일차 | 합계 | 출력 |
|---|---|---|---|---|---|---|
| 09KM | 186,796 | 5분 | 2,355초 (39분) | 2,221초 (37분) | 1시간 16분 | 8.6 GB |
| 03KM | 234,226 | 3분 | 4,474초 (1시간 15분) | 3,010초 (50분) | 2시간 5분 | 11 GB |
| 01KM | 185,640 | 1분 12초 | 7,989초 (2시간 13분) | 5,538초 (1시간 32분) | 3시간 45분 | 8.6 GB |

격자가 작을수록 CCTM이 계산 간격을 줄여서 격자 수만큼 빨라지지 않는다.

## 7. 결과 확인 (4개 도메인, 2026-12-11)

```bash
C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/CMAQ
for G in 27KM 09KM 03KM 01KM; do
  echo "## $G"
  sed -n '/CMAQ TIMING REPORT/,$p' $C/CCTM/run_cctm_$G.log | grep -E '^0[12] |Total Time'
  for f in $C/CCTM/$G/LOGS/CTM_LOG_00*; do tail -40 $f | grep -q 'COMPLETED SUCCESSFULLY' || echo "NOT OK: $f"; done
done
ls $C/scripts | grep -E '^FLOOR_'
```

| 도메인 | 프로세서 로그 정상 종료 | CONC 시각 수 (1일차 / 2일차) | NaN | 음수 보정 기록 (FLOOR) |
|---|---|---|---|---|
| 27KM | 8 / 8 | 24 / 25 | 없음 | 없음 |
| 09KM | 8 / 8 | 24 / 25 | 없음 | 없음 |
| 03KM | 8 / 8 | 24 / 25 | 없음 | 1건 |
| 01KM | 8 / 8 | 24 / 25 | 없음 | 1건 |

- 4개 도메인 CCTM 계산시간 합계 46,060초(약 12시간 48분, 4코어; 전처리·IC/BC 생성 제외).
- **FLOOR 파일:** CCTM은 음수 농도를 0으로 바꾸면 실행 폴더(`scripts/`)에 `FLOOR_<PE>.…` 파일을 남긴다. 03KM·01KM 각 1건으로, 첫 계산 시각의 에어로졸 수분(`AH2OI`, `AH2OJ`) 한 값이 약 −10⁻⁴⁵(계산 반올림 수준)였다. 수치적으로 극미세하나 영향에 대한 별도 정량 평가는 하지 않았다. 실행 기록으로 도메인 `LOGS/`에 옮겨 둔다.

```bash
for f in $C/scripts/FLOOR_*; do G=$(basename $f | grep -o -E '[0-9]{2}KM'); mv $f $C/CCTM/$G/LOGS/; done
```

- 도메인 간 연결(부산 지점, 9월 1일 일평균):

| 도메인 | PM2.5 (µg/m³) | O3 평균 / 1시간 최고 (ppb) | NO2 (ppb) |
|---|---|---|---|
| 27KM | 8.3 | 15.6 / 30.2 | 15.2 |
| 09KM | 9.5 | 11.2 / 27.0 | 18.5 |
| 03KM | 8.1 | 10.8 / 24.2 | 18.0 |
| 01KM | 8.8 | 9.5 / 22.7 | 19.9 |

고해상도 도메인에서 NO2가 대체로 증가하고 O3가 감소하는 경향을 확인했다. 배출량의 공간분포 및 대기화학 반응 등의 영향으로 추정되나 원인은 미검증이다. 스핀업이 없는 시험이므로 관측 비교와 추가 분석을 통해 적정성을 평가해야 한다(03 문서).

## 8. 출력 크기와 디스크 관리

| 도메인 | CCTM 출력 | 그중 CONC (하루) | ICON·BCON |
|---|---|---|---|
| 27KM | 35 GB | 16~17 GB | 1.5 GB |
| 09KM | 8.6 GB | 약 4 GB | 0.6 GB |
| 03KM | 11 GB | 약 4.7 GB | 0.7 GB |
| 01KM | 8.6 GB | 약 3.7 GB | 0.6 GB |

- 2일 4개 도메인 출력이 약 63 GB다. 실행 뒤 `/home` 여유는 42 GB였다(499 GB 중).
- CONC는 34층·전체 물질을 저장한다. 하위 도메인 BCON을 만드는 데 상위 도메인의 3차원 전체 농도가 필요하기 때문이다. **하위 도메인 ICON·BCON의 생성 및 시간·격자·화학종·농도 검증을 마치고 재분석·재생성 필요성과 백업 정책을 확인한 후에만 상위 CONC 삭제를 검토한다.** ACONC·AELMO·침적·CGRID·MSOILOUT(연속 재시작에 필요)·ICON·BCON·실행 로그는 보존한다. 장기 계산 전 보관 정책을 확정한다(03 문서 개선 과제).


202601 디스크 흐름(499 GB 중 남은 공간): MCIP 후 229 GB → SMOKE 국내 후 168 GB → HTAP 중간 파일 누적으로 0(→ 삭제 후 185 GB)
→ HTAP·병합 후 93 GB → CAMS 37 GB 반입 후 69 GB → 27KM ICBC 20 GB 후 49 GB → CAMS·시험 출력 삭제 후 86 GB(2026-12-30).

## 9. 장기 반복 실행 전 추가 확인사항 (2026-12-11 문서 검토)

- `cams2cmaq_icbc.py`는 MCIP 파일 패턴에 해당하는 파일 중 정렬상 첫 번째 파일을 선택한다. 현재 시험 버전을 보존하되, 새 CASE 실행 전 각 입력 유형의 파일이 하나뿐이고 필요한 전체 기간·격자·연직층을 포함하는지 확인한다. 향후 파일 명시 또는 다중 일치 시 중단 기능을 추가하고 재시험한다.
- `bcon_add_00z.py`는 `run_bcon_busan.csh` 안에서 자동으로 실행되므로 중간에 따로 백업하지 않는다. 스크립트가 다음을 스스로 처리한다.
  - 전날 파일의 마지막 기록이 그날 00시이고 그날 파일이 01시에 시작하는지 확인하고, 아니면 멈춘다.
  - 임시 파일(`*.tmp00z`)에 먼저 쓰고 끝난 뒤 원래 파일과 바꾼다. 중간에 실패해도 원래 파일이 손상되지 않는다.
  - 보완 전 파일(01시 시작)은 상위 도메인 CONC, 기상 입력자료, 실행 스크립트와 환경을 동일하게 보존한 경우 `run_bcon_busan.csh`를 다시 실행해 재생성할 수 있다.

  보완 뒤에는 다음을 확인한다: 그날 파일이 00시에 시작하고 25개 기록인지(`ncdump -h` 결과의 `:STIME = 0`, `TSTEP = UNLIMITED ; // (25 currently)`), 00시 기록이 전날 마지막 기록과 같은지, TFLAG가 1시간 간격으로 이어지는지, 결측값·이상값이 없는지, CCTM이 그날 BCON을 정상으로 읽는지. 202601은 01 UTC로 시작하며 이후 00 UTC 보완을 [§12.4](#px-daily-chain)에서 검증한다. 향후 첫날 00 UTC 시작 방안은 별도 개선 과제다.
- `mk_cctm.py`와 `mk_icbc.py`의 CASE 경로·기간 등 고정값을 새 CASE에 맞게 확인한다. 매개변수화는 별도 개선 버전에서 재시험한다. 다운로드 시 재현성을 위해 검증된 커밋 SHA를 기록한다.

<a id="px-202601"></a>

## 12. 202601 PX CASE 실행 (2026-12-30~31, 서버 제공 실행 기록)

CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함).

### 12.1 CAMS 원자료 (외장 HDD → 서버)

| 항목 | 내용 |
|---|---|
| 기간·파일 | 2025-12-20 ~ 2026-02-01, 하루 4개(`ml_01~03`, `sfc`) = 176개, 하루 약 0.85 GB, 합계 약 37 GB |
| 전송 | 무선랜 서버라 시간당 약 4.4 GB (전체 약 8시간) |
| 점검 | [`cams_check.py`](files/cams_check.py) — 파일마다 GRIB 레코드를 끝까지 읽음. 176개 오류 0 |
| 구성 | 보통 ml_01·02 9,408 레코드/12 변수, ml_03 4,704/6, sfc 8/1, 예보 0~21시간. 6일(12/26 등)은 묶음이 달라 9,702/11, 9,702/11, 7,056/8, 0~24시간이지만 변수 30개는 같아 변환 영향 없음 |
| 주의 | 1/31 BCON 마지막 시각(2/1 00 UTC)과 MCIP 끝(2/1 18 UTC) 때문에 `cams_fc_20260201*` 4개도 필요 |
| 자동 다운로드 | 서버 crontab `13 21 * * * SCRIPTS/cams_prefetch.sh`가 매일 밤 다음 구간(7일 단위, 진행 위치 `logs/prefetch_done_until.txt`)을 이어 받는다(유지 결정). 내려받은 달 폴더는 디스크 사정에 따라 외장 HDD로 옮긴다 |

    cd …/202601/LOG
    nohup python3 cams_check.py …/DATA/CAMS/EASTASIA/2026/01 > cams_check_202601.txt 2>&1 &

### 12.2 27KM ICON·BCON (CAMS 변환, 전체 기간 1회)

    C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/202601
    cd /home/woogon/CMAQ_MODEL/SCRIPTS/CAMS          # cams2cmaq_icbc.py md5 bfd50576… (저장소와 같음)
    nohup python3 cams2cmaq_icbc.py $C 27KM > $C/CMAQ/ICBC/27KM/cams2cmaq_icbc_27KM.log 2>&1 &

결과(2026-12-30 08:51 종료): MCIP 1050시간·34층·경계 608, CAMS 352개 시각. ICON 1개(`ICON_cams_27KM_2025122001`),
BCON 44개(12/20 24시간, 중간 25시간, 2/1 19시간), 224종, 20 GB. 주요 6종 NaN·음수 0.
지표 O3 1~81 ppb, 최상층 O3 평균 370~600 ppb, ICON 지표 CO 최대 4 ppm(화북), 2/1 경계 ASOIL 최대 336 µg/m³.
CAMS는 CCTM이 읽지 않으므로 1시간 시험 통과 뒤 서버 사본을 지웠다(원본 외장 HDD).

### 12.3 PX CCTM 스크립트와 1시간 시험

[`mk_cctm_px.py`](files/mk_cctm_px.py) — `mk_cctm.py`와 다른 점:

| 항목 | 내용 |
|---|---|
| CASE·MCIP | 202601, `MCIPSTAMP 2025122001`, 첫날 01 UTC부터 23시간 |
| 지표모델·먼지 | `PX_VERSION Y`, `NOAH_VERSION N`, `CTM_WB_DUST Y`, `CTM_DUSTEM_DIAG Y` (27KM 시험 설정에서 별도 추가 입력 없이 MCIP LUFRAC·PX 토양 사용 확인; 다른 도메인 호환성 검증 예정) |
| 기간 | 환경변수 `START_DATE`/`END_DATE` (기본 2025-12-20~2026-01-31). CASE 첫날이면 `NEW_START TRUE`·ICON, 그 뒤 날짜로 시작하면 전날 CGRID·MSOILOUT으로 재시작(MEDIA_CONC는 ABFLUX/HGBIDI 사용 시) |
| MPI | `mpirun --mca pml ob1 --mca btl self,vader` |
| 시험 | `TEST1H=1` → 첫날 1시간만 `CCTM/<GRID>_test1h` (sed 사본 불필요) |

    cd $C/CMAQ/scripts
    rsync -a …/TEST_20260901/CMAQ/OCEAN $C/CMAQ/                 # 해양 월별 DMS (DEC·JAN 포함)
    python3 mk_cctm_px.py …/CMAQv5.5/CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh run_cctm_busan.csh
    chmod +x run_cctm_busan.csh
    GRID=27KM TEST1H=1 nohup ./run_cctm_busan.csh > ../CCTM/run_cctm_27KM_test1h.log 2>&1 &

1시간 시험 결과(2026-12-30): 525초, 4개 PE `PROGRAM COMPLETED SUCCESSFULLY`, 생성 스크립트 md5 `1331d6ab8a40cb018ce4d68e08dff162`.
ICON·BCON·병합 배출·점오염원·MEGAN 3종·해양(DEC)·MCIP·LUFRAC 모두 열림. 날림먼지 모듈: “Clay, coarse and fine-medium
sand from PX LSM”, 사막 4,080칸·나지 1,601칸 인식, 첫 1시간 배출 0(마찰속도 최대 0.5 m/s). 이는 초기화 및 실행 성공 기록이며 비영 배출량·공간분포·황사 재현성 검증은 아직 완료되지 않았다. 지표 O3 3~66 ppb,
PM2.5 최대 186 µg/m³. 27KM CONC 시각당 약 0.67 GB.

<a id="px-daily-chain"></a>

### 12.4 하루 단위 연결 실행 (27KM 첫날 완료, 전체 연결 검증 중)

[`mk_icbc_px.py`](files/mk_icbc_px.py)로 `run_icon_busan.csh`·`run_bcon_busan.csh`를 만든다(`mk_icbc.py`의 202601판:
기간 환경변수, 00시 보완을 CASE 첫날이 아닌 모든 날에 전날 BCON으로 수행). [`run_daily_chain.sh`](files/run_daily_chain.sh)
(2026-12-31 보완판, md5 `088c920456cc88020ccc5e5e70189d0e`)가 하루마다 27KM CCTM → 09KM (첫날 ICON) BCON·CCTM → 03KM → 01KM을 돌린다.

**12월 31일 수정 이력:** 2026-12-31 제공 서버 기록: 2025-12-20 01 UTC~12-21 00 UTC 27KM PX CCTM 정상 종료(23시간, PE 4개, 9,674초). 기존 연결 실행은 미생성 MEDIA_CONC를 필수 검사하여 중단됐으며, 사용자 수정판에서 기존 출력 검사 통과. 09·03·01KM 연결, 2일차 재시작 및 추가 보완판의 서버 실행은 미검증. 기존 MD5 `33ba5d7dea6d3da727351651ee6aa845` → 사용자 수정판 `7d5f692c5f28f9e5d10f2bc49b96fdf3` → 현재 보완판 `088c920456cc88020ccc5e5e70189d0e`. 옵션에 들여쓰기·탭·따옴표가 있어도 검사하고, 상위 CONC 시간 범위를 추가 확인한다.

**단계별 확인 (실패 시 중단, 정리 전 검증; 실패 회차 재실행 시 해당 부분 출력은 삭제될 수 있음)**

| 단계 | 확인 |
|---|---|
| 시작 전 | 잠금 파일(`CCTM/chain.lock`, `flock`)로 같은 CASE 중복 실행 방지. 생성 스크립트 3개 실행권한, `bcon_add_00z.py`, `nccopy`(압축 시), python3 netCDF4 확인. `TEST1H` 해제. 단계마다 남은 공간 30 GB 이상 |
| ICON (첫날) | 종료코드 0, 기록 1개, CASE 첫날 01:00 |
| BCON | 종료코드 0. 첫날 24개(01:00 ~ 다음 날 00:00), 이후 25개(00:00 ~ 다음 날 00:00). 이후 날짜는 00:00 기록이 전날 파일 마지막 기록과 모든 변수에서 같은지 확인 |
| CCTM | PE 4개 `PROGRAM COMPLETED SUCCESSFULLY`. CGRID·MSOILOUT 읽기; MEDIA_CONC는 생성된 실행 스크립트에서 `CTM_ABFLUX` 또는 `CTM_HGBIDI`가 Y일 때만 필수(202601 둘 다 N, 제공 기록). ACONC 시간 수(첫날 23, 이후 24)와 첫 시각. AELMO·DUSTEMIS 시간 수(+1 허용). 27/09/03KM CONC 첫날 24개(01~다음 00 UTC), 이후 25개(00~다음 00 UTC), 첫·끝 시각 확인 |
| 하위 IC/BC 실행 전 | 상위 CONC가 완료 기록과 무관하게 실제 존재하고 시각 범위가 맞는지 확인. 없거나 잘못된 경우 중단하고 복구 후 재시도 |
| 압축 | 보관 파일을 netCDF-4로 압축한 뒤 TFLAG·변수 목록·모든 값이 원본과 같을 때만 교체. 다르면 원본 유지 |

**보관과 정리**

| 구분 | 남김 | 정리 (그날 4개 도메인이 모두 끝난 뒤, `KEEP_ALL=0`일 때만) |
|---|---|---|
| 27/09/03KM | ACONC, AELMO, DUSTEMIS(압축), BUDGET, LOGS | 그날 CONC, DRYDEP, WETDEP1 |
| 01KM | ACONC, AELMO, DUSTEMIS, DRYDEP, WETDEP1(압축), BUDGET, LOGS | 그날 CONC |
| 재시작·경계 | 그날 CGRID·MSOILOUT·MEDIA_CONC(생성 시), 그날 하위 BCON | 전날 CGRID·MSOILOUT·MEDIA_CONC(생성 시), 전날 하위 BCON |

- 상위 CONC를 하위 BCON 직후가 아니라 하루가 끝난 뒤 지우므로, 그날 하위 도메인에서 문제가 생겨도 BCON을 다시 만들 수 있다. 대신 하루 동안 4개 도메인 CONC(약 28 GB)가 함께 남는다.
- `KEEP_ALL=1`이면 압축만 하고 아무것도 지우지 않는다. 시험한 날은 확인 뒤 `./run_daily_chain.sh --clean <날짜>`로 정리한다(그날 4개 도메인 완료일 때만 동작, `chain_done.txt`에 `<날짜> ALL clean` 기록).
- 단계마다 `CCTM/chain_done.txt`에 기록해 다시 실행하면 이어서 한다. 완료 기록이 없더라도 CCTM 출력·로그가 검사에 통과하면 재계산 없이 채택한다. 검사 실패 시 해당 도메인·날짜의 부분 출력을 지우고 다시 계산한다(`KEEP_ALL=1`도 이 재실행 삭제를 막지 않는다). 입력이나 과학 옵션이 바뀐 경우는 기존 결과를 자동 재사용하지 않도록 별도 CASE 또는 백업·상태 초기화 후 실행한다.
- 01KM CONC(하루 약 3.7 GB, 43일자 단순 환산 약 159 GB)는 보관하지 않는다. 예상 시간: 하루치 약 6시간 30분(27KM 2시간 50분), 43일자 단순 환산 약 280시간(약 11.6일, 실제 소요 미확정).

**남은 검증 (B단계)**: 새 보완판으로 기존 27KM 출력 채택 및 첫날 하위 3개·2일차 실행에서 위 검사가 통과하는지, 2일차 00 UTC 재시작과 BCON 00시 보완, `--clean` 정리 결과, 압축본 크기, 중단 후 이어 실행.

    cd $C/CMAQ/scripts
    cp …/TEST_20260901/CMAQ/scripts/bcon_add_00z.py .
    python3 mk_icbc_px.py /home/woogon/CMAQ_MODEL/CMAQv5.5 .
    chmod +x run_daily_chain.sh run_cctm_busan.csh run_icon_busan.csh run_bcon_busan.csh
    # 기존 27KM 출력·완료 상태 보존 후 먼저 첫날 이어 실행 (자동 정리 비활성)
    # KEEP_ALL=1이어도 검사 실패한 부분 출력은 재계산 시 삭제 가능: 사전 백업 권장
    KEEP_ALL=1 nohup ./run_daily_chain.sh 2025-12-20 2025-12-20 > ../CCTM/chain_20251220.log 2>&1 &
    # (12/20 확인 뒤) 동시에 실행하면 잠금 파일 때문에 두 번째 실행은 바로 종료된다
    KEEP_ALL=1 nohup ./run_daily_chain.sh 2025-12-21 2025-12-21 > ../CCTM/chain_20251221.log 2>&1 &
    # 확인 뒤 정리하고 나머지 실행
    ./run_daily_chain.sh --clean 2025-12-20 && ./run_daily_chain.sh --clean 2025-12-21
    # nohup ./run_daily_chain.sh > ../CCTM/chain_all.log 2>&1 &

> 12월 30일 준비본은 제공 기록상 가짜 IOAPI 파일로 내장 검사 7종을 시험했다. 12월 31일 사용자 수정판의 기존 27KM 출력 검사 통과는 제공 기록이며, 현재 추가 보완판의 정적 구문 및 모의 분기 검사는 별도 수행했다. 서버 실제 재실행, 전체 1·2일차, 장기 연결 및 정리 동작은 미검증이다.

### 12.5 다음 검증 (B/C 단계)

첫날·2일차 연결, BCON 시각 수와 00 UTC 보완, 재시작 입력 및 DUSTEMIS 변수 단위·배출 격자·최대값, 정리 후 디스크·압축 상태를 확인하고 실제 결과를 기록한다. 전체 실행 후 동일 KST 기간의 기존 CMAQ 4.7.1·AirKorea·ASOS와 비교하며, ACONC 평균 시간과 관측 종료시각의 정의(1시간 오프셋 여부)를 확인한다.
