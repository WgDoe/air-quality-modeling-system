# 부산 CMAQ CASE 실행 가이드 (기존 상세 절차 및 2026-12-11 시험 완료 기록)

> **시험 완료 기록:** 2026-12-11 제공된 v2 실행 기록 기준: `TEST_20260901` 27→09→03→01KM, 2026-08-31 01 UTC~09-02 00 UTC(47시간, 48개 시각 기록), 34층, 4코어(2×2). 27KM CAMS IC/BC, 하위 공식 ICON·BCON regrid, 국내외 병합 배출·점오염원 inline·MEGAN 3.2·해양 DMS 입력 연계. 32/32 프로세서 로그 정상 종료, NaN 없음, 계산시간 46,060초, 출력 63.2GB(문서 기록). 관측 비교 및 스핀업 검증 미완료. 상세 v2 파일의 전체 반영은 별도 필요.

> **문서 순서:** 00 목차 → 01 설치 → **02 부산 CASE 실행(이 문서)**. [CMAQ 문서 목차](00_README_First.md)를 확인하세요.
>
> **이 문서는 CASE 실행 문서다.** CASE(기간·지역)가 바뀔 때마다 반복한다. 실제로 실행·확인한 단계만 순서대로 추가한다. 기존 저장소의 상세 명령은 1장(27KM 경계·초기조건용 CAMS 자료 다운로드, 2026-12-09 완료)까지 수록되어 있다. 2026-12-11 시험 실행은 완료했으나, 첨부 v2의 상세 명령·실행 코드·원본 자료 전체를 아직 이 저장소에 반영하지 못했다.

## 0. 진행 순서와 현재 위치

```text
1장  CAMS 전지구 자료 다운로드 (27KM ICON·BCON 원자료)        ← 작성
  ↓
2장  CAMS → CMAQ 27KM ICON·BCON 변환                           (작성 예정)
  ↓
3장  27KM CCTM 실행
  ↓
4장  09 → 03 → 01KM: 상위 도메인 CCTM 결과로 ICON·BCON 생성 후 실행
```

27KM(가장 바깥 도메인)의 초기·경계조건은 전지구 모델 자료(CAMS)로 만든다. 09·03·01KM의 경계는 바로 바깥 도메인의 CCTM 결과에서 만들므로 CAMS가 필요하지 않다. CAMS를 쓰는 이유는 동아시아 장거리 수송을 시간·위치별 실제 농도로 경계에 반영하기 위해서이며, CMAQ 기본 연직 프로파일(시공간 고정값)은 쓰지 않기로 했다(2026-12-08).

## 1. CAMS 전지구 자료 다운로드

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

이 데이터셋에는 **NH3가 없다.** 경계의 NH3 처리는 2장(변환)에서 정한다.

### 1.2 필요한 기간

CAMS 다운로드 기간은 **CMAQ 실행 기간(스핀업 포함)과 같고, 마지막 날 다음 날 00 UTC까지** 포함한다. CMAQ는 하루를 00 UTC부터 다음 날 00 UTC까지 계산하며 하루치 경계에 시작과 끝 시각이 모두 필요하기 때문이다. WRF·MCIP 기간과도 같아야 한다.

| CMAQ 실행 날짜 (UTC) | 스크립트 인자 | CAMS 필요 시각 |
|---|---|---|
| 2026-08-31 ~ 09-01 (현재 CASE) | `20260831 20260901` | 2026-08-31 00 ~ 09-02 00 UTC |
| 2027-01-01 ~ 01-05 | `20270101 20270105` | 2027-01-01 00 ~ 01-06 00 UTC |
| 위 기간 + 스핀업 7일 | `20261225 20270105` | 2026-12-25 00 ~ 2027-01-06 00 UTC |

날짜를 한국 시간으로 잡으면 UTC로 9시간 앞당겨 계산한다(1월 1일 00시 KST = 12월 31일 15시 UTC).

### 1.3 사전 준비 (계정·API 토큰·파이썬 모듈)

1. https://ads.atmosphere.copernicus.eu 에 가입·로그인한다.
2. 데이터셋 페이지(CAMS global atmospheric composition forecasts)의 Download 탭 아래쪽에서 라이선스에 동의한다.
3. 프로필의 API Token을 복사해 서버에 `~/.cdsapirc`를 만든다. 토큰은 본인만 다룬다.

```bash
cat > ~/.cdsapirc << 'EOF'
url: https://ads.atmosphere.copernicus.eu/api
key: <복사한 토큰>
EOF
chmod 600 ~/.cdsapirc
```

4. 파이썬 모듈을 사용자 계정에 설치한다(sudo 불필요). `cfgrib`·`xarray`는 2장 변환에서 쓴다.

```bash
python3 -m pip install --user cdsapi eccodes cfgrib xarray
python3 -c 'import cdsapi, eccodes; print("eccodes", eccodes.codes_get_api_version())'
```

정상 결과(2026-12-08, 192.168.1.138): `eccodes 2.43.0`.

### 1.4 다운로드 스크립트 설치

스크립트 원본은 [`files/download_cams.py`](files/download_cams.py)다. `download_fnl.sh`와 같은 `SCRIPTS/` 폴더에 둔다.

```bash
(
set -euo pipefail
REF=main # 재현 기록에는 실제 커밋 SHA를 남긴다.
mkdir -p /home/woogon/CMAQ_MODEL/SCRIPTS
curl -fsSL -o /home/woogon/CMAQ_MODEL/SCRIPTS/download_cams.py "https://raw.githubusercontent.com/WgDoe/air-quality-modeling-system/$REF/docs/cmaq/files/download_cams.py"
chmod +x /home/woogon/CMAQ_MODEL/SCRIPTS/download_cams.py
python3 -m py_compile /home/woogon/CMAQ_MODEL/SCRIPTS/download_cams.py
md5sum /home/woogon/CMAQ_MODEL/SCRIPTS/download_cams.py
)
```

정상 결과: MD5 `74d8f19a3a6abeca02bf1c9e7fe402b6`.

### 1.5 실행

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

### 1.6 저장 위치와 파일 이름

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

### 1.7 요청 방식과 ADS 제한

- **요청 한도:** 요청 하나에 10,000 필드(변수 × 층 × 시각)까지다. ADS의 비용 확인 기능(`/costing`, 작업 제출 없음)으로 확인했다: 변수 1개 × 98층 × 8시각 = 784, 한도 `10000.0`. 스크립트는 9,800 필드 안에서 변수를 최대한 묶는다(98층 × 8시각이면 변수 12개).
- **순차 요청:** ECMWF는 요청을 병렬이나 대량 묶음이 아니라 순서대로 보내도록 안내하며, 규정 위반으로 보이는 계정은 일시 정지될 수 있다([ECMWF 포럼, 2026-10-22 공지](https://forum.ecmwf.int/t/data-stores-service-protection-measures-affecting-data-downloads-and-account-access-cds-ads-ewds-ecds/15481)). 스크립트는 요청을 하나씩 보내고 사이에 30초 쉰다. **같은 스크립트를 여러 개 동시에 실행하지 않는다.**
- **대기 시간:** 파일 크기와 관계없이 ADS 대기열에서 기다리는 시간이 대부분이다. 2026-12-08~09에는 요청 하나가 수 분 ~ 5시간 걸렸다. 그래서 요청 수를 줄이는 것이 핵심이다. 처음에는 변수 1개씩 요청해(하루 31개) 하루가 넘도록 끝나지 않아, 묶음 요청(하루 4개)으로 바꿨다.
- **중단할 때:** 스크립트를 멈춰도 이미 제출한 요청은 ADS에서 취소되지 않고 계속 처리된다(2026-12-09 확인: 중단한 요청 2개가 서버에서 완료됨). 중간에 멈출 때는 ADS 웹사이트 오른쪽 위 **Your requests**에서 남은 요청(Accepted·In progress)도 취소한다. 같은 화면에서 요청 상태(Accepted → In progress → Complete)를 볼 수 있다.
- **끝 시각:** 기간 끝(다음 날 00 UTC)은 따로 요청하지 않고 전날 예보의 24시간째로 받는다. 24시간 예보값이라 같은 시각 다음 날 예보의 0시간(분석) 값과 조금 다를 수 있으나 경계조건 용도로는 문제가 없다.

### 1.8 현재 CASE 기록 (TEST_20260901, 서버 192.168.1.138)

| 날짜 (예보 시작) | 받은 파일 | 방식 | 결과 |
|---|---|---|---|
| 2026-08-31 | 변수별 31개 (`cams_fc_2026083100_*.grib`) | 이전 방식, 2026-12-08 | 완료 |
| 2026-09-01 | 지면기압·가스 7종 변수별 8개 | 이전 방식, 2026-12-08~09 | 완료 |
| 2026-09-01 | `cams_fc_2026090100_ml_01.grib` (12변수 × 98층 × 0~21 h, 9,408 메시지, 372 MB) | 묶음 요청 | 2026-12-09 09:10 완료 (대기 1시간 4분 + 처리 53분) |
| 2026-09-01 | `cams_fc_2026090100_ml_02.grib` (11변수 × 98층 × 0~24 h, 9,702 메시지, 354 MB) | 묶음 요청 | 2026-12-09 17:04 완료 (제출 후 7시간 54분) |
| 2026-09-02 00 UTC | `_f00_` 파일 22개 (이전 방식) + `ml_02`의 24시간째 | 혼합 | 완료 |

완료 확인(2026-12-09 17:34): 로그 끝 `CAMS download completed`, 계획 재확인 결과 `Missing (variable, time) pairs: 0`, `Requests: 0`. 전체 1.8 GB (`DATA/CAMS/EASTASIA/2026/08`, `2026/09`).

## 2. CAMS → CMAQ 27KM ICON·BCON 변환 (시험 완료; 상세 절차 반영 필요)

물질 대응표(CAMS 가스·에어로졸 → `cb6r5_ae7_aq` 화학종, 에어로졸 모드 배분), 수평·연직(기압) 보간, 단위 변환(가스 ppmV, 에어로졸 µg/m³ — MCIP 공기밀도 사용)을 정한 뒤 실행 기록과 함께 작성한다. ICON·BCON 실행파일은 서버에서 빌드했다(2026-12-08, `PREP/icon/scripts/BLD_ICON_v55_gcc/ICON_v55.exe`, `PREP/bcon/scripts/BLD_BCON_v55_gcc/BCON_v55.exe`, EPA 원본 `bldit_*.csh gcc`). 빌드 절차는 01 문서에 추가한다.
