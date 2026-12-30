# CMAQ 표준 기상 모델링 시스템 구축 및 운영 가이드 (WRF/WPS/OBSGRID/PX)

> **표준 구성 결정 — 2026-12-17:** 개발 중인 CMAQ 5.5 시스템은 OBSGRID와 PX 지표모델을 필수 기상 처리 단계로 채택하고, CMAQ 날림먼지(windblown dust)를 표준으로 포함한다. 기존 Noah 시험은 과거 재현 기록으로만 보존한다. 표준 채택과 실행 검증은 별개이다. 2026-12-24 기준 OBSGRID·window_obs 설치, 1월 관측 176/176, WPS met_em 704개, OBSGRID d01~d04, PX real.exe, **PX wrf.exe 정상 종료(1050시간, 중간 1회 restart)**, MCIP 4개 도메인 정상 종료 기록이 있다. 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. 이 표준은 FNL을 쓰는 과거 재현 CASE에 적용하며, GFS 예보장을 쓰는 예보 체계는 기존 Noah 설정을 유지한다([§1.3](#scope-forecast)).

| 작업 | 본문 |
|---|---|
| 전체 흐름·환경 | §1~3 |
| 최초 설치 | §4~11 WRF/WPS, [§12 OBSGRID](#obsgrid-install), §13 window_obs, §14 확인 |
| 매월 입력자료 준비 | [§15 정적 자료·FNL·지상관측](#case-run) |
| CASE 설정 | §16 |
| 프로그램 실행 | §17 WPS → [§18 OBSGRID](#obsgrid-run) → §19 real.exe → §20 WRF(PX) |
| 후속 연계 | §21 MCIP 및 CMAQ |
| 과거 Noah 시험 | [부록 B](#legacy-noah-case) (표준 아님) |

## 1. 목적 및 표준 모델링 체계

Rocky Linux에서 CMAQ 5.5의 기상 입력을 재현 가능하게 생성하는 표준 설치·실행 가이드이다. 2026년 연간 결과를 기존 운영 CMAQ 4.7.1과 비교하며, 그 목적을 넘어 이후 신규 시스템의 기본 운영 절차로 적용한다.

### 1.1 표준 처리 흐름

```text
정적 지형자료 → geogrid ─────┐
FNL (ds083.2) → ungrib ──────┴→ metgrid → met_em ─┐
지상관측 (ds461.0) → window_obs → little_r ───────┴→ OBSGRID
                                   ├→ metoa_em → real.exe → wrfinput / wrfbdy
                                   └→ wrfsfdda ──────────────┐
                                                               ↓
                                      WRF 4.5.1 (PX / ACM2) → wrfout
                                                               ↓
                                      MCIP 5.5 → CMAQ 5.5 (CTM_WB_DUST=Y)
```

설치 순서는 공통 환경 → WRF → WPS → OBSGRID → window_obs이다. CASE마다 설치하지 않고 입력자료·기간·설정·산출물을 검증한 뒤 다음 단계로 진행한다. 본문의 실행 예는 2026년 1월 부산 4개 도메인(27/9/3/1 km)이다. 확인되지 않은 명령·설정은 검증 전 예시로 표시한다.

### 1.2. PX 지표모델을 도입하는 이유

#### 1.2.1 목적: 황사(지표면 먼지) 재현

기존 운영체계는 황사가 와도 모델 PM 농도가 낮아 재현성이 매우 낮았다. 새 체계는 두 경로로 이를 보완한다.

| 경로 | 내용 | 상태 |
|---|---|---|
| 도메인 밖에서 들어오는 먼지 | 27KM 경계조건을 CAMS로 만들면서 황사를 미세·조대 모드로 넣음 | 적용 완료 ([CMAQ 01 §9](../cmaq/01_CCTM_Installation_Guide.md#cams-tools)) |
| 도메인 안 발원지의 먼지 | CMAQ 날림먼지(windblown dust) 모듈 사용 | **표준 구성으로 채택** — 27KM 1시간 시험 성공, 실제 배출 검증 예정 |

27KM 도메인(북위 19.9~53.9°, 동경 91.7~160.3°) 안에 한반도로 오는 황사의 주요 발원지가 포함된다. MCIP GRIDCRO2D로 확인한 격자 수: 고비사막 약 560, 내몽골·오르도스 약 600, 황토고원 약 280, 만주·커얼친 약 200, 바단지린 약 150. 타클라마칸은 기존 자료에서 도메인 밖으로 판단했으며 외부 유입은 CAMS 경계조건을 활용한다. 정확한 발원지 포함 범위는 격자 마스크로 확인한다.

#### 1.2.2 CMAQ 날림먼지 모듈이 PX를 전제로 하는 이유

- EPA는 CMAQ 5.4부터 날림먼지에 필요한 토지이용 정보를 MCIP·WRF에서 가져오도록 바꾸었고, 날림먼지를 켤 때 WRF 4.1 이상과 PX 지표모델 사용을 강하게 권장한다.
- 날림먼지 모듈은 PX 최상층 토양(1 cm) 수분을 기준으로 만들어졌다. Noah의 최상층은 10 cm로 더 두껍고 습해서, Noah와 함께 쓰면 먼지 배출이 거의 0으로 나올 수 있다고 EPA 개발진이 설명했다. 이 때문에 CMAQ 실행 스크립트에서는 PX가 아니면 이 옵션을 쓰지 않도록 막아 두었다.
- 따라서 과거 시험 설정(Noah)에서는 날림먼지 옵션만 켜는 것이 의미가 없다.

#### 1.2.3 PX와 함께 OBSGRID가 필요한 이유

PX는 계산 중에 모델의 2m 기온·습도를 **지표 분석장**과 비교해, 차이가 나면 토양수분·토양 온도를 조금씩 고치는(soil nudging) 방식으로 설계되었다. 이 지표 분석장 파일(`wrfsfdda`)을 OBSGRID가 지상 관측으로 만든다. 토양 조정이 없으면 한 달을 이어 돌릴 때 토양수분이 실제에서 벗어날 수 있고, 토양수분은 먼지 배출 계산에 직접 들어간다.

#### 1.2.4 기대와 한계

- 기대: 황사의 도착 시점·공간 분포 재현, 황사일 PM10 상승 반영
- 한계: 동아시아에서 CMAQ 기본 먼지 모듈은 농도를 과소 모의하는 경향이 보고되어 있다(Dong et al., 2016; Kong et al., 2024, 2025). 3~4월 결과로 평가한 뒤 필요하면 배출 보정·건성침착 개선을 검토한다.
- 토양 NO는 YL95를 유지한다. PX로 BDSNP 사용이 가능해지지만, 동시에 바꾸면 효과를 구분할 수 없어 다음 단계로 미룬다.

<a id="scope-forecast"></a>

### 1.3 적용 범위: 과거 재현과 예보 (2026-12-11 결정)

| 구분 | 기상 입력 | 지표모델·자료동화 | CMAQ 날림먼지 |
|---|---|---|---|
| 과거 재현 CASE (연간 평가 등) | FNL (ds083.2) + 지상 관측 (ds461.0) | **PX + OBSGRID** (지표 분석 너징·PX 토양 조정) — 이 문서의 표준 | `CTM_WB_DUST Y` (27KM 1시간 시험 성공, 장기 검증 예정) |
| 예보 체계 | GFS 예보장 | **기존 Noah 유지** ([부록 B](#legacy-noah-case) 설정 기준) | `N` (Noah에서는 사용하지 않음) |

- 미래 예보 시각의 실제 관측은 사전에 확보할 수 없으므로, 과거 재현 CASE와 동일한 관측 기반 `wrfsfdda` 및 PX 토양 조정 절차를 그대로 적용할 수 없다. 예보용 PX 적용 가능성 자체를 배제하는 것은 아니며 별도 초기화·연속 운전 및 검증이 필요하다.
- 예보 체계에서 PX를 쓰려면 토양 상태 연속 운전 방법 등을 따로 검토해야 하며, 결정 전까지 기존 Noah 설정을 유지한다.

---

## 2. 구축 환경

- OS: Rocky Linux 9.8 (Blue Onyx), x86_64, **시스템 언어 한국어**
- 사용자: `woogon`
- 프로젝트 루트: `/home/woogon/CMAQ_MODEL`
- CPU 코어: 4 / 메모리: 약 7.2 GB / `/home` 여유 공간: 약 494 GB (기존 구축 당시 기록); 2026-12-15 OBSGRID 문서에는 메모리 약 32 GB로 기록되어 있음. 현재 실제 가용 메모리는 실행 전 확인한다.
- GCC / GFortran: 11.5.0
- OpenMPI: 4.1.1 (Rocky Linux 패키지, Environment Modules로 활성화)
- 공통 라이브러리: HDF5 1.14.6, netCDF-C 4.9.3, netCDF-Fortran 4.6.2, I/O API 3.2-20200828

선행 문서:

- [GNU Compiler 및 OpenMPI 설치 가이드](../compiler/GNU_Compiler_OpenMPI_Installation_Guide.md)
- [공통 라이브러리 구축 기록](../libraries/Common_Libraries_Installation_Guide.md)

이 문서는 위 두 문서의 설치가 끝나 있고, `~/.bashrc`에 `CMAQ_LIBS=/home/woogon/CMAQ_MODEL/libs`와 netCDF/HDF5의 `LD_LIBRARY_PATH`가 등록되어 있다고 가정한다.

디렉터리 구조:

[구축 기본계획](../planning/00_CMAQ_Project_Master_Plan.md) §4.2에 따라 모델 본체는 프로젝트 루트 아래 별도 폴더에 두고, 폴더명에 버전을 표시한다. `src/`에는 원본 압축파일·라이브러리 소스 및 CMAQ 원본 저장소 `CMAQ_REPO`를 보관한다.

```text
/home/woogon/CMAQ_MODEL/
├── libs/                    # 공통 라이브러리, netCDF-WRF, grib2
├── src/                     # 원본 압축파일·라이브러리 소스·CMAQ_REPO
├── WRFV4.5.1/               # 컴파일된 WRF 본체
├── WPS-4.5/                 # 컴파일된 WPS 본체
├── OBSGRID/                 # 관측 객관분석 및 window_obs 도구 (§12)
├── CMAQv5.5/                # MCIP·CCTM 빌드·실행 프로젝트
├── DATA/
│   ├── WPS_GEOG/            # 정적 지형자료
│   ├── MET/FNL/YYYY/MM/     # ds083.2 1도 GRIB2, 6시간 간격
│   └── MET/OBS/SFC_LITTLE_R/ # ds461.0 지상관측 (§15)
├── CASES/BUSAN/TEST_20260901/
│   ├── WPS/
│   ├── WRF/
│   ├── MCIP/
│   ├── EMIS/
│   ├── CMAQ/
│   ├── POST/
│   └── LOG/
├── CASES/BUSAN/202601/      # 표준 PX 1월 CASE (§16.2)
└── SCRIPTS/
    ├── download_fnl.sh
    └── download_sfcobs.sh
```

---

실제 경로와 역할은 이 문서 §2와 기본계획 §4.2를 기준으로 한다. CASE 하위 폴더 존재는 MCIP/CMAQ 실행 완료를 의미하지 않는다.

## 3. 버전 확정

모델 버전은 CMAQ를 먼저 확정하고 나머지를 CMAQ 호환성에 맞춘다(기본계획 §3.5).

| 구성요소 | 버전 | 근거 |
|---|---|---|
| WRF | 4.5.1 (태그 `v4.5.1`) | 결합형 WRF-CMAQv5.5의 공식 호환범위(WRF 4.4~4.5.1)의 상한 |
| WPS | 4.5 (태그 `v4.5`) | WRF 4.5.x와 짝을 이루는 버전 |
| OBSGRID | 커밋 `d31e8291e98e1a4ae7e2049af14e6942000121f2` | 버전 고정 및 설치 절차는 §12.3 참조 |
| libpng | 1.2.50 | WRF 공식 컴파일 튜토리얼 버전 |
| JasPer | 1.900.1 | WRF 공식 컴파일 튜토리얼 버전 |

- 표준 분리 실행은 WPS → OBSGRID → WRF(PX) → MCIP → CMAQ 5.5(날림먼지 포함)이다.
- 향후 결합 실행(WRF-CMAQ)으로 확장할 때 WRF를 재설치할 필요가 없다.
- CMAS 포럼에는 WRF 4.5.2로 결합 모델을 빌드했을 때 benchmark가 중단되고, WRF 4.5.1로 재빌드하자 정상 실행된 사례가 보고되어 있다.

---

## 4. 공통 실행 규칙

이 문서의 모든 configure, compile 명령은 아래 규칙을 따른다.

### 4.1 `LC_ALL=C`를 앞에 붙인다

```bash
LC_ALL=C ./configure
LC_ALL=C ./compile ...
```

`LC_ALL=C`는 **그 명령 하나만** 영어 환경으로 실행한다. 시스템 언어 설정은 바뀌지 않는다.

> **참고: 생략하면** WRF configure 마지막에 `One of compilers testing failed!`가 출력되고 configure가 중간에 종료된다. WRF configure는 `type gcc` 명령의 영어 출력(`gcc is /usr/bin/gcc`)에서 마지막 단어를 컴파일러 경로로 사용하는데, 한국어 환경에서는 한국어 문장이 출력되어 경로를 얻지 못하기 때문이다. 이때 이후 점검(gfortran 호환 옵션, netCDF4 점검 등)이 모두 생략된 불완전한 `configure.wrf`가 남으므로 무시하고 진행하면 안 된다.

### 4.2 화면 출력을 파일로 남긴다

```bash
명령어 2>&1 | tee 로그파일이름
```

화면에 보여주면서 동시에 파일에 저장한다. `2>&1`은 오류 메시지까지 함께 저장한다.

> **참고: 예외** WRF 사례 실행은 별도 `wrf.log` 없이 `rsl.error.*` / `rsl.out.*`를 사용한다. WPS configure처럼 **번호 입력을 받는 명령**에는 `tee`를 쓰지 않는다(11.3). 로그가 꼭 필요하면 `script -q -c "명령어" 로그파일이름`을 사용한다.

### 4.3 configure 이후 `configure.wrf`는 직접 수정하지 않는다

`./configure`를 다시 실행하면 `configure.wrf`가 새로 만들어져 직접 수정한 내용이 사라진다. 이 문서의 절차는 필요한 설정을 모두 환경변수로 미리 준비하므로 `configure.wrf`를 수정할 필요가 없다.

### 4.4 비밀번호 입력

`sudo` 명령에서 비밀번호를 물으면 woogon 계정의 로그인 비밀번호를 입력한다. 입력하는 동안 화면에 글자가 표시되지 않는 것은 정상이다.

---

## 5. 시스템 패키지 설치

### 5.1 설치

어느 폴더에서든 실행할 수 있다.

```bash
sudo dnf install -y tcsh file
```

| 패키지 | 용도 |
|---|---|
| `tcsh` | WRF의 `compile` 스크립트를 실행하는 csh 제공 |
| `file` | WRF/WPS configure의 64-bit 점검에 사용 |

> **참고: tcsh를 생략하면** WRF compile 시작 시 `bash: ./compile: /bin/csh: 잘못된 인터프리터: 그런 파일이나 디렉터리가 없습니다` 오류가 나고 컴파일이 시작되지 않는다.

### 5.2 확인

```bash
ls -l /bin/csh
which csh tcsh perl m4 make file
rpm -q zlib-devel
```

정상 결과:

- `/bin/csh -> tcsh` 형태의 바로가기가 보인다.
- `which` 결과 6줄 모두 경로가 나온다. `no ... in` 메시지가 하나라도 있으면 해당 도구를 먼저 설치한다.
- `zlib-devel-1.2.11-...` 패키지 이름이 나온다(libpng 빌드에 필요).

---

## 6. OpenMPI 환경 등록

### 6.1 `.bashrc`에 module load 등록

```bash
cd ~
cp ~/.bashrc ~/.bashrc.bak_before_wrf
```

```bash
cat >> ~/.bashrc <<'EOF'

# OpenMPI (Rocky package, Environment Modules)
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
EOF
```

`cat >> ~/.bashrc <<'EOF'` 부터 마지막 `EOF` 줄까지를 **한 번에 복사해 붙여넣고** Enter를 누른다. 그 사이의 내용이 `.bashrc` 끝에 그대로 추가된다.

> **참고:** `>>`(꺾쇠 두 개)는 파일 끝에 추가한다. `>`(하나)를 쓰면 `.bashrc` 내용이 전부 지워지므로 주의한다. 첫 `'EOF'`의 작은따옴표는 `$` 기호가 바뀌지 않고 그대로 기록되게 한다.

> **참고: 생략하면** 새 터미널에서 `mpicc`, `mpif90`을 찾지 못한다. WRF configure 중 netCDF4 테스트가 `mpicc: command not found`로 실패하고 `!!! configure.wrf has been REMOVED !!!`가 출력된다. dmpar 빌드는 WRF 전체를 `mpif90`/`mpicc`로 컴파일하므로 compile도 불가능하다.

### 6.2 적용 및 확인

```bash
source ~/.bashrc
which mpicc mpif90
mpicc --showme:command
mpif90 --showme:command
```

정상 결과:

```text
/usr/lib64/openmpi/bin/mpicc
/usr/lib64/openmpi/bin/mpif90
gcc
gfortran
```

> **참고:** OpenMPI module은 `MPI_LIB=/usr/lib64/openmpi/lib` 등의 환경변수도 함께 설정한다. 이 변수는 WPS compile에 영향을 주므로 11.5에서 처리한다.

---

## 7. netCDF 통합 링크 디렉터리 및 HDF5 경로

### 7.1 필요성

WRF는 `NETCDF` 환경변수 **하나의 폴더**에서 netCDF-C와 netCDF-Fortran의 `bin`, `include`, `lib`를 모두 찾는다. 공통 라이브러리 단계에서 두 라이브러리를 별도 폴더에 설치했으므로, 원본은 그대로 두고 심볼릭 링크(바로가기)로 묶은 폴더를 만든다. CMAQ도 C와 Fortran 경로를 따로 지정할 수 있다. 실제 MCIP 구축의 `config_cmaq.csh`는 양쪽 모두 이 통합 링크를 사용한다([MCIP 가이드 §6](../mcip/MCIP_Installation_Guide.md)).

### 7.2 통합 디렉터리 생성

```bash
cd /home/woogon/CMAQ_MODEL/libs
mkdir -p netCDF-WRF/bin netCDF-WRF/include netCDF-WRF/lib
```

### 7.3 심볼릭 링크 생성

현재 위치(`libs`)에서 한 줄씩 실행한다.

```bash
ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-C-4.9.3/bin/* netCDF-WRF/bin/
ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-Fortran-4.6.2/bin/* netCDF-WRF/bin/

ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-C-4.9.3/include/* netCDF-WRF/include/
ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-Fortran-4.6.2/include/* netCDF-WRF/include/

ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-C-4.9.3/lib/libnetcdf* netCDF-WRF/lib/
ln -s /home/woogon/CMAQ_MODEL/libs/netCDF-Fortran-4.6.2/lib/libnetcdf* netCDF-WRF/lib/
```

> **참고:** `lib/`는 `libnetcdf*` 파일만 연결한다. 두 라이브러리에 같은 이름의 하위 폴더(`pkgconfig` 등)가 있어서 전체를 연결하면 `File exists` 충돌이 난다.

### 7.4 링크 확인

```bash
ls netCDF-WRF/bin
ls netCDF-WRF/lib
ls netCDF-WRF/include
```

정상 결과(요약):

```text
bin     : nc-config nc4print nccopy ncdump ncgen ncgen3 nf-config
lib     : libnetcdf.a libnetcdf.so libnetcdf.so.22 ... libnetcdff.a libnetcdff.so libnetcdff.so.7 ...
include : netcdf.h netcdf.inc netcdf.mod typesizes.mod netcdf_meta.h ...
```

C용(`nc-config`, `libnetcdf.so`, `netcdf.h`)과 Fortran용(`nf-config`, `libnetcdff.so`, `netcdf.mod`)이 **함께** 있어야 한다.

### 7.5 환경변수 등록

```bash
cd ~
cat >> ~/.bashrc <<'EOF'

# netCDF for WRF (C+Fortran combined)
export NETCDF=$CMAQ_LIBS/netCDF-WRF
export PATH=$NETCDF/bin:$PATH

# HDF5 path for WRF configure (adds -L to DEP_LIB_PATH)
export HDF5_PATH=$CMAQ_LIBS/HDF5-1.14.6
EOF
```

> **참고: `HDF5_PATH`를 생략하면** `configure.wrf`의 `DEP_LIB_PATH`에 HDF5 `lib` 경로가 빠진다. WRF configure의 netCDF4 테스트가 HDF5를 찾지 못해 `NETCDF4 IO features are requested, but this installation of NetCDF ... DOES NOT support these IO features`와 함께 `configure.wrf`가 삭제된다. WRF configure는 `HDF5_PATH`가 있으면 `-L$HDF5_PATH/lib`를 자동으로 추가한다.

> **참고:** 변수명은 반드시 `HDF5_PATH`로 한다. `HDF5`라는 변수는 WRF의 다른 I/O 기능을 켜는 용도이므로 설정하지 않는다. 공통 라이브러리 빌드 때 남은 변수가 있으면 WRF 빌드 shell에서 아래 명령으로 해제한다.

```bash
unset HDF5
```

### 7.6 적용 및 확인

```bash
source ~/.bashrc
echo $NETCDF
echo $HDF5_PATH
which nc-config nf-config
nc-config --version
nf-config --version
nf-config --has-nc4
```

정상 결과:

```text
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF
/home/woogon/CMAQ_MODEL/libs/HDF5-1.14.6
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF/bin/nc-config
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF/bin/nf-config
netCDF 4.9.3
netCDF-Fortran 4.6.2
yes
```

---

## 8. GRIB2 라이브러리 설치 (libpng, JasPer)

### 8.1 필요성

WPS의 `ungrib`이 GRIB2 형식 기상자료(GFS 등)의 압축 데이터를 풀 때 libpng(PNG 압축)와 JasPer(JPEG2000 압축)를 사용한다.

| 구분 | 경로 |
|---|---|
| 소스 | `/home/woogon/CMAQ_MODEL/src/grib2` |
| 설치 | `/home/woogon/CMAQ_MODEL/libs/grib2` |

> **참고:** WPS 4.4 이상은 `--build-grib2-libs` 옵션으로 WPS 내부에 빌드할 수도 있으나, 구조를 명확히 하기 위해 `libs/grib2`에 별도 설치한다.

### 8.2 소스 다운로드

```bash
mkdir -p /home/woogon/CMAQ_MODEL/src/grib2
cd /home/woogon/CMAQ_MODEL/src/grib2
wget https://www2.mmm.ucar.edu/wrf/OnLineTutorial/compile_tutorial/tar_files/libpng-1.2.50.tar.gz
wget https://www2.mmm.ucar.edu/wrf/OnLineTutorial/compile_tutorial/tar_files/jasper-1.900.1.tar.gz
ls -lh
```

### 8.3 libpng 1.2.50 설치

```bash
cd /home/woogon/CMAQ_MODEL/src/grib2
tar -xzf libpng-1.2.50.tar.gz
cd libpng-1.2.50
./configure --prefix=/home/woogon/CMAQ_MODEL/libs/grib2
make
make install
```

`configure`의 마지막과 `make`의 마지막에 `error`가 없는지 확인한다. `warning`은 무시해도 된다.

### 8.4 JasPer 1.900.1 설치

```bash
cd /home/woogon/CMAQ_MODEL/src/grib2
tar -xzf jasper-1.900.1.tar.gz
cd jasper-1.900.1
./configure --prefix=/home/woogon/CMAQ_MODEL/libs/grib2
make
make install
```

### 8.5 설치 확인

```bash
ls /home/woogon/CMAQ_MODEL/libs/grib2/lib
ls /home/woogon/CMAQ_MODEL/libs/grib2/include/jasper
```

정상 결과(요약):

```text
lib           : libjasper.a libjasper.la libpng.a libpng.so libpng12.a libpng12.so ... pkgconfig
include/jasper: jasper.h jas_cm.h jas_config.h jas_image.h jas_stream.h ...
```

> **참고:** JasPer 1.900.1은 기본 설정에서 정적 라이브러리(`libjasper.a`)만 만든다. `libjasper.so`가 없어도 정상이다. WPS는 헤더를 `jasper/jasper.h` 경로로 찾으므로 `include/jasper/` 구조가 필요하다.

### 8.6 환경변수 등록

```bash
cd ~
cat >> ~/.bashrc <<'EOF'

# GRIB2 libraries for WPS (libpng, JasPer)
export JASPERLIB=$CMAQ_LIBS/grib2/lib
export JASPERINC=$CMAQ_LIBS/grib2/include
export LD_LIBRARY_PATH=$CMAQ_LIBS/grib2/lib:$LD_LIBRARY_PATH
EOF
source ~/.bashrc
```

---

## 9. 설치 전 환경 최종 점검

WRF 설치를 시작하기 전에 **새 터미널을 열어** 아래를 확인한다. 새 터미널에서 확인해야 `.bashrc` 설정이 자동으로 적용되는지 알 수 있다.

```bash
echo $NETCDF
echo $HDF5_PATH
echo $JASPERLIB
echo $JASPERINC
which mpicc mpif90 nc-config nf-config csh
```

정상 결과:

```text
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF
/home/woogon/CMAQ_MODEL/libs/HDF5-1.14.6
/home/woogon/CMAQ_MODEL/libs/grib2/lib
/home/woogon/CMAQ_MODEL/libs/grib2/include
/usr/lib64/openmpi/bin/mpicc
/usr/lib64/openmpi/bin/mpif90
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF/bin/nc-config
/home/woogon/CMAQ_MODEL/libs/netCDF-WRF/bin/nf-config
/usr/bin/csh
```

하나라도 비어 있거나 다르면 해당 장(5~8장)으로 돌아가 다시 확인한다.

---

## 10. WRF 4.5.1 설치

### 10.1 소스 다운로드

GitHub **릴리스 파일**을 사용한다.

```bash
cd /home/woogon/CMAQ_MODEL/src
wget https://github.com/wrf-model/WRF/releases/download/v4.5.1/v4.5.1.tar.gz
```

> **참고:** 같은 릴리스 페이지의 "Source code (tar.gz)" 자동 압축파일은 NoahMP 등 하위 모듈이 빠져 있어 컴파일 오류가 난다. 반드시 위 주소의 `v4.5.1.tar.gz`를 사용한다.

### 10.2 프로젝트 루트에 압축 해제

```bash
cd /home/woogon/CMAQ_MODEL
tar -xzf src/v4.5.1.tar.gz
ls
```

정상 결과: `libs  src  WRFV4.5.1`

### 10.3 `share/landread.c` 교체

```bash
cd /home/woogon/CMAQ_MODEL/WRFV4.5.1/share
cp landread.c landread.c.orig
cp landread.c.dist landread.c
ls landread*
```

정상 결과: `landread.c  landread.c.dist  landread.c.orig`

> **참고: 이유** Rocky Linux 9(glibc 2.34 이상)에는 Sun RPC 헤더(`rpc/types.h`)가 기본 포함되어 있지 않다. 이 경우 `landread.c`의 XDR 관련 코드가 컴파일되지 않는다. `landread.c.dist`는 이 기능을 비워 둔 WRF 제공 대체 파일이다. 해당 코드는 **moving nest(이동 격자)** 의 고해상도 지형·토지이용 입력에만 쓰이며, 현재 구축은 moving nest를 사용하지 않고 basic nesting만 사용하므로 `landread.c.dist`로 대체한다. 향후 moving nest 사용 시 RPC/TIRPC 설정 및 원본 `landread.c` 사용 여부를 재검토해야 한다.

> **참고:** `libtirpc-devel` 패키지를 설치해도 WRF의 rpc 테스트가 `-I/usr/include/tirpc` 없이 컴파일하므로 `netconfig.h`를 찾지 못해 실패한다. 따라서 이 교체 방식을 사용한다.

### 10.4 configure

```bash
cd /home/woogon/CMAQ_MODEL/WRFV4.5.1
LC_ALL=C ./configure 2>&1 | tee log.configure
```

선택값:

| 질문 | 입력 | 의미 |
|---|---|---|
| `Enter selection [1-79]` | `34` | GNU (gfortran/gcc), dmpar (MPI 병렬) |
| `Compile for nesting?` | `1` | basic nesting |

> **참고:** 입력 전에 목록의 `GNU (gfortran/gcc)` 줄에서 34번이 `(dmpar)` 위치에 있는지 확인한다.

정상 결과(`log.configure` 주요 내용):

```text
Configuration successful!

This installation of NetCDF is 64-bit
                 C compiler is 64-bit
           Fortran compiler is 64-bit
              It will build in 64-bit

NetCDF version: 4.9.3
Enabled NetCDF-4/HDF-5: yes
NetCDF built with PnetCDF: no

This build of WRF will use NETCDF4 with HDF5 compression
```

> **참고: 이 경고는 정상이다.** 10.3에서 `landread.c`를 이미 교체했으므로 무시한다.
>
> ```text
> The moving nest option is not available due to missing rpc/types.h file.
> Copy landread.c.dist to landread.c in share directory to bypass compile error.
> ```

> **참고:** `One of compilers testing failed!`가 나오면 `LC_ALL=C`를 빠뜨린 것이다(4.1). `!!! configure.wrf has been REMOVED !!!`가 나오면 6장(OpenMPI) 또는 7.5(`HDF5_PATH`)를 확인한다. 실패 원인은 `tools/nc4_test.log`에 남는다.

### 10.5 configure.wrf 확인

```bash
grep -n -E "^(DMPARALLEL|SFC|SCC|CCOMP|DM_FC|DM_CC|NETCDFPATH|DEP_LIB_PATH|FCCOMPAT)" configure.wrf
```

| 항목 | 정상 값 |
|---|---|
| `DMPARALLEL` | `1` |
| `SFC` / `SCC` / `CCOMP` | `gfortran` / `gcc` / `gcc` |
| `DM_FC` / `DM_CC` | `mpif90` / `mpicc` |
| `NETCDFPATH` | `/home/woogon/CMAQ_MODEL/libs/netCDF-WRF` |
| `DEP_LIB_PATH` | `... -L/home/woogon/CMAQ_MODEL/libs/HDF5-1.14.6/lib`로 끝남 |
| `FCCOMPAT` | `-fallow-argument-mismatch -fallow-invalid-boz` |

> **참고:** `FCCOMPAT`는 gfortran 10 이상에서 WRF의 오래된 코드가 오류를 내지 않도록 configure가 자동으로 넣는 옵션이다. 이 줄이 비어 있으면 configure가 중간에 종료된 것이므로 compile하지 말고 10.4를 다시 확인한다.

### 10.6 compile

```bash
cd /home/woogon/CMAQ_MODEL/WRFV4.5.1
LC_ALL=C ./compile -j 2 em_real 2>&1 | tee log.compile
```

| 옵션 | 의미 |
|---|---|
| `-j 2` | 2코어 병렬 컴파일. 메모리 7.2 GB를 고려해 4코어 대신 2코어 사용 |
| `em_real` | 실제 기상자료 사례용 빌드 (`real.exe`, `wrf.exe` 생성) |

소요시간: 약 19분(이번 구축 기준).

> **참고:** 컴파일 중인 터미널은 닫거나 Ctrl+C를 누르지 않는다. 진행 상황은 다른 터미널에서 `tail -f /home/woogon/CMAQ_MODEL/WRFV4.5.1/log.compile`로 볼 수 있다.

### 10.7 compile 결과 확인

```bash
tail -20 log.compile
ls -l main/*.exe
grep -n -i -E "Error [0-9]|undefined reference|cannot find|fatal error" log.compile
```

정상 결과:

```text
--->                  Executables successfully built                  <---

-rwxr-xr-x. 1 woogon woogon 46892664 Oct  3 20:43 main/ndown.exe
-rwxr-xr-x. 1 woogon woogon 47011488 Oct  3 20:43 main/real.exe
-rwxr-xr-x. 1 woogon woogon 46167896 Oct  3 20:43 main/tc.exe
-rwxr-xr-x. 1 woogon woogon 55102440 Oct  3 20:42 main/wrf.exe
```

마지막 `grep`은 아무것도 출력하지 않아야 한다. 이번 구축에서는 warning 103건이 발생했으나 실행파일 생성에는 영향을 주지 않았고, fatal/link 오류는 확인되지 않았다. 최종 동작 여부는 실제 테스트 case 실행으로 검증한다.

### 10.8 라이브러리 연결 확인

```bash
ldd main/wrf.exe | grep "not found"
ldd main/wrf.exe | grep -E "netcdf|hdf5|mpi"
```

정상 결과: 첫 명령은 아무것도 출력하지 않는다. 두 번째 명령의 주요 결과는 다음과 같다.

```text
libnetcdff.so.7   => /home/woogon/CMAQ_MODEL/libs/netCDF-Fortran-4.6.2/lib/libnetcdff.so.7
libnetcdf.so.22   => /home/woogon/CMAQ_MODEL/libs/netCDF-C-4.9.3/lib/libnetcdf.so.22
libhdf5_hl.so.310 => /home/woogon/CMAQ_MODEL/libs/HDF5-1.14.6/lib/libhdf5_hl.so.310
libhdf5.so.310    => /home/woogon/CMAQ_MODEL/libs/HDF5-1.14.6/lib/libhdf5.so.310
libmpi.so.40      => /usr/lib64/openmpi/lib/libmpi.so.40
```

netCDF와 HDF5가 시스템의 다른 라이브러리가 아닌 **프로젝트 `libs/`의 라이브러리**에 연결되어 있어야 한다.

**상태: WRF 4.5.1 설치·컴파일·반복 사례 실행 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF dmpar 4코어 정상 종료, `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인 (컴파일 확인: 2026-10-03)**

---

## 11. WPS 4.5 설치

### 11.1 소스 다운로드

WPS는 하위 모듈이 없으므로 GitHub 태그 압축파일을 그대로 사용한다. 다른 압축파일과 구분되도록 저장 이름을 지정한다.

```bash
cd /home/woogon/CMAQ_MODEL/src
wget -O WPS-4.5.tar.gz https://github.com/wrf-model/WPS/archive/refs/tags/v4.5.tar.gz
```

### 11.2 프로젝트 루트에 압축 해제

```bash
cd /home/woogon/CMAQ_MODEL
tar -xzf src/WPS-4.5.tar.gz
ls
```

정상 결과: `libs  src  WPS-4.5  WRFV4.5.1`

### 11.3 configure

```bash
cd /home/woogon/CMAQ_MODEL/WPS-4.5
LC_ALL=C WRF_DIR=/home/woogon/CMAQ_MODEL/WRFV4.5.1 ./configure
```

| 설정 | 이유 |
|---|---|
| `LC_ALL=C` | 4.1과 같음 |
| `WRF_DIR=...` | WPS는 기본적으로 바로 위 폴더의 `WRF`, `WRFV3` 등 정해진 이름에서 WRF를 찾는다. 이 구축의 폴더명은 `WRFV4.5.1`이므로 위치를 지정한다 |

> **참고: `| tee`를 붙이지 않는다.** WPS configure는 선택 목록을 perl 스크립트로 출력하는데, 출력이 파이프로 넘어가면 perl이 출력을 모아 두었다가 내보낸다. 그래서 목록이 화면에 나오지 않은 채 번호 입력을 기다리는 상태가 된다. 로그가 필요하면 다음과 같이 실행한다.
>
> ```bash
> script -q -c "LC_ALL=C WRF_DIR=/home/woogon/CMAQ_MODEL/WRFV4.5.1 ./configure" log.configure
> ```

> **참고:** 화면이 점선(`-----`)에서 멈춘 것처럼 보이면 Enter를 한 번 누른다. 입력 대기 중이었다면 `Invalid response (0)`과 함께 목록이 다시 나온다.

선택 목록이 나오기 전에 다음이 출력되어야 한다.

```text
Will use NETCDF in dir: /home/woogon/CMAQ_MODEL/libs/netCDF-WRF
Using WRF I/O library in WRF build identified by $WRF_DIR: /home/woogon/CMAQ_MODEL/WRFV4.5.1
Found Jasper environment variables for GRIB2 support...
  $JASPERLIB = /home/woogon/CMAQ_MODEL/libs/grib2/lib
  $JASPERINC = /home/woogon/CMAQ_MODEL/libs/grib2/include
```

선택값:

| 질문 | 입력 | 의미 |
|---|---|---|
| `Enter selection [1-40]` | `1` | Linux x86_64, gfortran (serial), GRIB2 지원 |

> **참고:** WPS는 serial로 빌드한다. WRF(dmpar)와 WPS(serial) 조합은 WRF 공식 튜토리얼의 기본 조합이다. `NO_GRIB2`가 붙은 번호는 GRIB2 자료를 읽지 못하므로 선택하지 않는다.

정상 결과:

```text
Configuration successful. To build the WPS, type: compile

Testing for NetCDF, C and Fortran compiler

This installation NetCDF is 64-bit
C compiler is 64-bit
Fortran compiler is 64-bit
```

### 11.4 configure.wps 확인

```bash
grep -n "Settings for" configure.wps
grep -n -E "^(WRF_DIR|COMPRESSION_LIBS|COMPRESSION_INC|SFC|SCC)" configure.wps
```

| 항목 | 정상 값 |
|---|---|
| `Settings for` | `Linux x86_64, gfortran (serial)` |
| `WRF_DIR` | `/home/woogon/CMAQ_MODEL/WRFV4.5.1` |
| `COMPRESSION_LIBS` | `-L/home/woogon/CMAQ_MODEL/libs/grib2/lib -ljasper -lpng -lz` |
| `COMPRESSION_INC` | `-I/home/woogon/CMAQ_MODEL/libs/grib2/include` |
| `SFC` / `SCC` | `gfortran` / `gcc` |

> **참고:** `COMPRESSION_LIBS`와 `COMPRESSION_INC`는 두 번씩 나온다. 앞의 것은 "아래에서 채우라"는 빈 자리이고, 실제 값은 뒤의 줄에 있다.

### 11.5 compile

```bash
cd /home/woogon/CMAQ_MODEL/WPS-4.5
LC_ALL=C MPI_LIB= ./compile 2>&1 | tee log.compile
```

`MPI_LIB=` 뒤에는 아무것도 쓰지 않는다. "이 명령을 실행하는 동안 `MPI_LIB`는 빈 값"이라는 뜻이다.

> **참고: `MPI_LIB=`를 생략하면** `ungrib.exe`만 만들어지고 `geogrid.exe`, `metgrid.exe`는 `/usr/bin/ld: error: /usr/lib64/openmpi/lib: read: Is a directory`로 링크에 실패한다. WPS의 geogrid/metgrid Makefile은 링크 명령 끝에 `$(MPI_LIB)`를 붙이는데(serial 빌드에서는 비어 있어야 함), 6장의 OpenMPI module이 같은 이름의 환경변수를 설정하기 때문이다.

> **참고:** 실패 후 다시 compile할 때는 `./clean`을 먼저 실행한다. `./clean -a`는 `configure.wps`까지 삭제하므로 사용하지 않는다.

소요시간: 수 분.

### 11.6 compile 결과 확인

```bash
ls -l *.exe
grep -n -i -E "error|undefined reference|cannot find|Is a directory" log.compile
ldd geogrid/src/geogrid.exe ungrib/src/ungrib.exe metgrid/src/metgrid.exe | grep "not found"
```

정상 결과:

```text
geogrid.exe -> geogrid/src/geogrid.exe
metgrid.exe -> metgrid/src/metgrid.exe
ungrib.exe -> ungrib/src/ungrib.exe
```

두 번째와 세 번째 명령은 아무것도 출력하지 않아야 한다.

**상태: WPS 4.5 설치·컴파일·반복 사례 실행 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF dmpar 4코어 정상 종료, `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인 (컴파일 확인: 2026-10-03)**

---

---

<a id="obsgrid-install"></a>

## 12. OBSGRID 설치 및 컴파일

> **보조파일 관리:** OBSGRID 소스 수정본과 CASE 설정 파일은 [`docs/wrf/files/obsgrid/`](files/obsgrid/)에서 관리한다. GitHub에서 해당 파일을 내려받은 뒤 아래 명령을 실행하며, 설치 시 md5를 확인한다. `AQM_SERVER`는 실제 접속 가능한 서버 주소로 바꿔 사용한다. 공개 저장소에는 내부 IP 주소를 기재하지 않는다.

**CASE마다 하는 관측자료 다운로드·OBSGRID 실행은 [§15~21 표준 CASE 실행](#px-case-run)를 따른다.** 이 장은 새 시스템에 처음 설치할 때만 따라 한다.

### 12.1. 목적

WRF 지표모델을 PX(Pleim-Xiu)로 바꾸면서 필요한 **OBSGRID**와 관측자료 자르기 도구 **window_obs**의 다운로드·컴파일 절차를 기록한다. PX를 도입하는 이유와 기존 설정과의 차이는 §1.2 및 §16.3에 정리했다.

OBSGRID는 WPS의 metgrid 결과(`met_em`, FNL 첫 추정장)에 지상 관측자료를 객관분석으로 섞는 **전처리 프로그램**이다.

```text
WPS (geogrid → ungrib → metgrid) → OBSGRID → real.exe → wrf.exe
```

| OBSGRID 생성 파일 | 쓰는 곳 | 용도 |
|---|---|---|
| `metoa_em.d0X.*` | real.exe (`met_em` 대신 입력) | 관측이 반영된 초기·경계 입력장 |
| `wrfsfdda_d0X` | wrf.exe (`grid_sfdda=1`) | 지표 분석 너징, **PX 토양 조정(`pxlsm_soil_nudge=1`)** |
| `OBS_DOMAIN*` | wrf.exe (`obs_nudge_opt=1`) | 관측 너징 — **현재 계획에서는 사용하지 않음** |

이 문서는 실제 구축에서 발생한 문제를 해결한 뒤 **처음부터 오류 없이 따라 할 수 있는 순서**로 정리한 것이다. 각 단계의 `> 참고` 상자에 조치 이유와 생략 시 오류를 적었다. 실제 문제 경위는 [부록 A.2](#obsgrid-troubleshooting)에 있다.

설치 순서:

```text
§12.4  (재설치할 때만) 기존 설치 정리
  ↓
§12.5  소스 다운로드 (커밋 고정 압축파일)
  ↓
§12.6  수정한 configure.defaults 올리기 (SFTP)
  ↓
§12.7  configure → §12.8 compile → §12.9 설치 확인
  ↓
§13 window_obs (관측자료 도메인 자르기 도구) 수정·컴파일
```

현재 상태(2026-12-15 실행 검증 기준): **설치 완료.** 새 시스템에서 사용자가 이 문서 순서대로 직접 재설치해 `obsgrid.exe`, `window_obs.exe` 생성과 netCDF 연결을 확인했다. `window_obs.exe`로 실제 관측 파일(2026-01-01 00 UTC) 자르기를 확인했다(§13.4). OBSGRID 실제 CASE 실행 결과는 [§18](#obsgrid-run)에 기록한다.

### 12.2. 구축 환경

- OS: Rocky Linux 9.8, x86_64, **시스템 언어 한국어**
- 사용자: `woogon`, 서버 주소 `AQM_SERVER`(실제 주소로 바꾸어 사용) (호스트명 AQM)
- 프로젝트 루트: `/home/woogon/CMAQ_MODEL`
- CPU 코어: 4 / 메모리: 약 32 GB
- GCC / GFortran: 11.5.0
- netCDF: 이 문서 §7의 통합 링크 디렉터리 `libs/netCDF-WRF` (`~/.bashrc`에 `NETCDF` 등록됨)

선행 문서:

- [공통 라이브러리 구축 기록](../libraries/Common_Libraries_Installation_Guide.md)
- [WRF/WPS 구축 가이드](../wrf/WRF_WPS_Installation_Guide.md) — WRF·WPS 설치와 `NETCDF` 환경변수 등록이 끝나 있어야 한다.

설치 후 디렉터리 구조:

```text
/home/woogon/CMAQ_MODEL/
├── src/
│   └── OBSGRID-d31e829.tar.gz        # 원본 압축파일 (커밋 고정)
├── OBSGRID/                           # 컴파일된 OBSGRID 본체
│   ├── arch/configure.defaults        # 수정본 (§12.6)
│   ├── arch/configure.defaults.orig   # 원본 보관
│   ├── obsgrid.exe -> src/obsgrid.exe
│   ├── compile.log
│   └── util/
│       ├── window_obs.F               # 수정본 (§13)
│       ├── window_obs.F.orig          # 원본 보관
│       └── window_obs.exe
├── WRFV4.5.1/
└── WPS-4.5/
```

### 12.3. 버전 확정

| 구성요소 | 버전 | 근거 |
|---|---|---|
| OBSGRID | 공식 저장소 `wrf-model/OBSGRID` master, 커밋 `d31e8291e98e1a4ae7e2049af14e6942000121f2` (2018-10-12) | 공식 릴리스 태그가 없어 2026-12-14 시점 master 최종 커밋으로 고정 |

> **참고:** OBSGRID 저장소에는 릴리스가 없고 2016년 이전 태그 2개만 있다. 재현성을 위해 위 커밋 번호의 압축파일을 받아 `src/`에 보관한다.

이 문서와 함께 쓰는 파일(`docs/wrf/files/obsgrid/`):

| 파일 | 서버 위치 | md5 |
|---|---|---|
| [`configure.defaults`](files/obsgrid/configure.defaults) | `OBSGRID/arch/configure.defaults` | `4435f460ddf17ea214d2ab15fa9e3750` |
| [`window_obs.F`](files/obsgrid/window_obs.F) | `OBSGRID/util/window_obs.F` | `1d5a95ddb393e95ba0407e8086adf565` |

---

### 12.4. (재설치할 때만) 기존 설치 정리

처음 설치하는 시스템이면 **이 장을 건너뛴다.**

```bash
cd /home/woogon/CMAQ_MODEL
ls -d OBSGRID src/OBSGRID_REPO src/OBSGRID-* 2>/dev/null
```

위 명령에 나온 폴더·파일만 지운다. 다시 만들 수 있는 산출물이므로 백업하지 않는다.

```bash
cd /home/woogon/CMAQ_MODEL
rm -rf OBSGRID src/OBSGRID_REPO src/OBSGRID-d31e829.tar.gz
```

> **참고:** `rm -rf`는 되돌릴 수 없다. 반드시 `cd /home/woogon/CMAQ_MODEL`로 이동한 뒤 위 줄을 그대로 복사해 실행한다.

---

### 12.5. 소스 다운로드

#### 12.5.1 압축파일 받기

```bash
cd /home/woogon/CMAQ_MODEL/src
wget -O OBSGRID-d31e829.tar.gz https://github.com/wrf-model/OBSGRID/archive/d31e8291e98e1a4ae7e2049af14e6942000121f2.tar.gz
ls -lh OBSGRID-d31e829.tar.gz
```

정상 결과: 크기가 약 650K인 `OBSGRID-d31e829.tar.gz`가 보인다.

#### 12.5.2 압축 풀기와 폴더 이름 정리

```bash
cd /home/woogon/CMAQ_MODEL
tar -xzf src/OBSGRID-d31e829.tar.gz
mv OBSGRID-d31e8291e98e1a4ae7e2049af14e6942000121f2 OBSGRID
ls OBSGRID
```

정상 결과: `arch  clean  compile  configure  namelist.oa  src  util ...` 등이 보인다.

> **참고:** 압축을 풀면 커밋 번호 전체가 붙은 폴더가 생긴다. [구축 기본계획](../planning/00_CMAQ_Project_Master_Plan.md) §4.2 구조에 맞춰 프로젝트 루트 아래 `OBSGRID`로 바꾼다.

---

### 12.6. 수정한 configure.defaults 올리기

#### 12.6.1 원본 보관

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID/arch
cp configure.defaults configure.defaults.orig
md5sum configure.defaults.orig
```

정상 결과: `6431387d57a270f1ccfaa37541b3b0c1  configure.defaults.orig`

#### 12.6.2 수정본 올리기 (SFTP)

[`configure.defaults`](files/obsgrid/configure.defaults)를 Windows PC에 내려받은 뒤 아래 위치에 **덮어쓴다.** PowerShell에서는 서버 접속 창이 아닌 새 창에서 실행한다.

```powershell
scp $HOME\Downloads\configure.defaults woogon@AQM_SERVER:/home/woogon/CMAQ_MODEL/OBSGRID/arch/configure.defaults
```

#### 12.6.3 확인

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID/arch
md5sum configure.defaults configure.defaults.orig
diff configure.defaults.orig configure.defaults
```

정상 결과:

- 수정본 `4435f460ddf17ea214d2ab15fa9e3750`, 원본 `6431387d57a270f1ccfaa37541b3b0c1`
- `diff`: gfortran 설정 구간의 아래 세 줄만 다르다.

```text
45,46c45,46
< FFLAGS		=	-ffree-form -O -fconvert=big-endian -frecord-marker=4
< F77FLAGS	=	-ffixed-form -O -fconvert=big-endian -frecord-marker=4
---
> FFLAGS		=	-ffree-form -O -fconvert=big-endian -frecord-marker=4 -fallow-argument-mismatch
> F77FLAGS	=	-ffixed-form -O -fconvert=big-endian -frecord-marker=4 -fallow-argument-mismatch
51c51
< CPP		=	/usr/bin/cpp -C -P -traditional
---
> CPP		=	/usr/bin/cpp -P -traditional
```

| 수정 | 이유 |
|---|---|
| `CPP`에서 `-C` 제거 | 최신 cpp는 `-C`가 있으면 결과 파일 맨 앞에 GNU C 라이브러리 저작권 주석(`/* Copyright ...`)을 넣어 모든 Fortran 소스가 실패한다. WPS의 gfortran 설정과 같은 `-P -traditional`로 맞춘다. |
| `FFLAGS`, `F77FLAGS`에 `-fallow-argument-mismatch` 추가 | gfortran 10 이상은 같은 서브루틴을 다른 형태(스칼라/배열)의 인자로 부르면 오류로 처리한다. |

> **참고: 왜 `configure.oa`가 아니라 `configure.defaults`를 고치나** `./configure`를 다시 실행하면 `configure.oa`가 새로 만들어져 직접 고친 내용이 사라진다. 원본 설정을 고쳐 두면 configure를 다시 해도 수정이 유지된다(이 문서 §4.3과 같은 원칙).

---

### 12.7. configure

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID
source ~/.bashrc
echo $NETCDF
LC_ALL=C ./configure
```

- `echo $NETCDF` 결과가 `/home/woogon/CMAQ_MODEL/libs/netCDF-WRF`인지 먼저 확인한다.
- 플랫폼 선택 화면에서 **`2`** (`PC Linux i486 i586 i686 x86_64, gfortran compiler`)를 입력한다.

정상 결과: `Configuration successful. To build the OBSGRID, type: compile`

확인:

```bash
grep -E "^(FC|FFLAGS|CPP)" configure.oa
```

`FFLAGS` 끝에 `-fallow-argument-mismatch`, `CPP`가 `/usr/bin/cpp -P -traditional`이면 §12.6 수정이 반영된 것이다.

> **참고:** 번호 입력을 받는 명령이므로 `tee`를 붙이지 않는다(이 문서 §4.2와 같은 규칙).

---

### 12.8. compile

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID
LC_ALL=C ./compile 2>&1 | tee compile.log
```

1분 이내에 끝난다.

---

### 12.9. 설치 확인

#### 12.9.1 실행 파일과 오류

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID
ls -l obsgrid.exe src/obsgrid.exe
grep -E "Error" compile.log | sort | uniq -c
```

정상 결과:

- `obsgrid.exe -> src/obsgrid.exe`, `src/obsgrid.exe` (약 440 KB)
- 오류는 **아래 두 줄만** 나온다.

```text
      1 make: [Makefile:61: plot_level.exe] Error 1 (ignored)
      1 make: [Makefile:64: plot_soundings.exe] Error 1 (ignored)
```

> **참고:** `plot_level.exe`, `plot_soundings.exe`는 NCAR Graphics(`-lncarg`)가 필요한 그림 확인용 도구로, 이 시스템에서는 만들지 않는다. 이 두 줄 외에 `Rank mismatch`나 `Invalid character in name`이 보이면 §12.6 수정이 반영되지 않은 것이다.

#### 12.9.2 라이브러리 연결

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID
ldd src/obsgrid.exe | grep -E "netcdf|not found"
```

정상 결과: `libnetcdf.so.22`, `libnetcdff.so.7`이 `libs/` 아래 경로로 연결되고 `not found`가 없다.

---

---

## 13. window_obs 설치 (관측자료 영역 추출)

### 13.1 필요한 이유

지상 관측자료(NCEP ADP ds461.0, little_r)는 6시간마다 전 세계 관측이 담긴 약 145 MB 파일이다. 1월 CASE 기간(176개 시각)만 약 25 GB이므로, 받자마자 우리 27KM 도메인 범위로 잘라 보관한다. OBSGRID에 포함된 `util/window_obs.F`가 이 기능을 하지만 **범위가 소스 안에 미국(북위 20~60°, 서경 130~60°)으로 고정**되어 있어 수정해야 한다.

| 항목 | 원본 | 수정 |
|---|---|---|
| 위도 | 20 ~ 60 | **15 ~ 60** |
| 경도 | -130 ~ -60 | **85 ~ 165** |

부산 EASTASIA 27KM 도메인(북위 19.9~53.9°, 동경 91.7~160.3°, MCIP GRIDCRO2D 기준)보다 사방 약 5° 넓게 잡았다. 도메인 가장자리 분석에 바깥 관측도 쓰이기 때문이다.

### 13.2 원본 보관과 수정본 올리기

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID/util
cp window_obs.F window_obs.F.orig
md5sum window_obs.F.orig
```

정상 결과: `133edde2819ee44e6bebaead9e75ba6e  window_obs.F.orig`

[`window_obs.F`](files/obsgrid/window_obs.F)를 아래 위치에 덮어쓴다(PowerShell 새 창).

```powershell
scp $HOME\Downloads\window_obs.F woogon@AQM_SERVER:/home/woogon/CMAQ_MODEL/OBSGRID/util/window_obs.F
```

### 13.3 확인과 컴파일

```bash
cd /home/woogon/CMAQ_MODEL/OBSGRID/util
md5sum window_obs.F
diff window_obs.F.orig window_obs.F
gfortran -ffree-form -O window_obs.F -o window_obs.exe
ls -l window_obs.exe
```

정상 결과:

- md5: `1d5a95ddb393e95ba0407e8086adf565`
- `diff`: 위경도 네 줄과 주석 한 줄(`! BUSAN EASTASIA 27KM domain ...`)만 다르다.
- `window_obs.exe` (약 22 KB) 생성

> **참고:** 파일 하나짜리 프로그램이라 configure가 필요 없다. 사용법은 입력 파일을 `fort.10` 이름으로 연결하고 실행하면 범위 안의 관측만 `fort.11`로 써 준다. 실제 CASE에서는 [§15.3](#case-run)의 `download_sfcobs.sh`가 자동으로 호출한다.

### 13.4 확인 기록 (2026-12-15)

`SURFACE_OBS:2026010100` 한 파일로 직접 시험한 결과:

| 항목 | 전 세계 원본 | 자른 결과 |
|---|---|---|
| 파일 크기 | 143 MB | 6.0 MB |
| 관측 지점 수 (`FM-` 줄) | 145,288 | 6,044 |
| 위도 범위 | — | 15.03 ~ 59.93 |
| 한반도(33~39°N, 124~131°E) 관측 | — | 674 |

---

---

## 14. 환경 설정 요약

### 14.1 `~/.bashrc`에 추가한 내용

```bash
# OpenMPI (Rocky package, Environment Modules)
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64

# netCDF for WRF (C+Fortran combined)
export NETCDF=$CMAQ_LIBS/netCDF-WRF
export PATH=$NETCDF/bin:$PATH

# HDF5 path for WRF configure (adds -L to DEP_LIB_PATH)
export HDF5_PATH=$CMAQ_LIBS/HDF5-1.14.6

# GRIB2 libraries for WPS (libpng, JasPer)
export JASPERLIB=$CMAQ_LIBS/grib2/lib
export JASPERINC=$CMAQ_LIBS/grib2/include
export LD_LIBRARY_PATH=$CMAQ_LIBS/grib2/lib:$LD_LIBRARY_PATH
```

> **참고:** `$CMAQ_LIBS`는 공통 라이브러리 단계에서 등록한 변수이므로, 위 설정은 그 아래에 있어야 한다.

### 14.2 명령 실행 시에만 붙이는 설정

`.bashrc`에 등록하지 않고 해당 명령 앞에만 붙인다.

| 설정 | 적용 명령 | 이유 |
|---|---|---|
| `LC_ALL=C` | WRF/WPS/OBSGRID configure, compile | 한국어 로케일 출력 파싱 오류 방지 (4.1) |
| `WRF_DIR=/home/woogon/CMAQ_MODEL/WRFV4.5.1` | WPS configure | WRF 폴더명이 WPS 기본 탐색 이름과 다름 (11.3) |
| `MPI_LIB=` | WPS compile | OpenMPI module의 `MPI_LIB`가 링크 명령에 들어가는 것 방지 (11.5) |

### 14.3 소스 수정 사항

| 파일 | 조치 | 이유 |
|---|---|---|
| `WRFV4.5.1/share/landread.c` | `landread.c.dist`로 교체 (원본은 `landread.c.orig`) | Rocky 9의 rpc 헤더 부재, moving nest 미사용 (10.3) |
| `OBSGRID/arch/configure.defaults` | gfortran 호환 플래그 및 CPP 수정 | §12.6 |
| `OBSGRID/util/window_obs.F` | 동아시아 관측 범위로 수정 | §13 |

---

### 14.4 설치 완료 현황

| 구성요소 | 버전 | 위치 | 실행파일 | 상태 |
|---|---|---|---|---|
| libpng | 1.2.50 | `libs/grib2` | - | 설치 완료 |
| JasPer | 1.900.1 | `libs/grib2` | - | 설치 완료 |
| netCDF 통합 링크 | 4.9.3 / 4.6.2 | `libs/netCDF-WRF` | - | 구성 완료 |
| WRF | 4.5.1 | `WRFV4.5.1` | `wrf.exe`, `real.exe`, `ndown.exe`, `tc.exe` | 설치·컴파일·반복 사례 실행 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF dmpar 4코어 정상 종료, `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인 |
| WPS | 4.5 | `WPS-4.5` | `geogrid.exe`, `ungrib.exe`, `metgrid.exe` | 설치·컴파일·반복 사례 실행 검증 완료. `TEST_20260901_REPEAT` WPS·real.exe·WRF dmpar 4코어 정상 종료, `SUCCESS COMPLETE WRF` 및 d01~d04 종료시각 `2026-09-02_00:00:00` 확인 | 
| OBSGRID / window_obs | 고정 커밋 / 수정본 | `OBSGRID/` | `obsgrid.exe`, `window_obs.exe` | 설치 및 도메인 자르기 검증 완료(2026-12-15); 실제 CASE 진행상황 §16.1 |

Phase 3의 기존 Noah 반복 검증은 완료로 기록한다(부록 B (§14.6.1, 과거 절 번호)). Phase 4 MCIP는 원본 CASE `TEST_20260901`의 d01~d04 변환 완료 기록이며 [MCIP 가이드](../mcip/MCIP_Installation_Guide.md) §10.6을 따른다. SMOKE 설치·컴파일 및 공식 예제 검증은 완료(2026-10-19, 사용자 제공 문서 기준)이다([SMOKE 가이드](../smoke/01_SMOKE_Installation_Guide.md)). 이후 부산 4개 도메인 CCTM 시험 실행이 완료되었다(2026-12-10~11, [CMAQ CASE 실행 가이드](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md)). 2026년 연간 PX 기반 실행은 별도 검증 대상이다.

---

<a id="case-run"></a>
<a id="px-case-run"></a>

## 15. 모델 입력자료 준비 (표준 월별 CASE)

### 15.1 CASE 디렉터리 및 환경 확인

다음 명령은 새 1월 CASE 준비 예시이다. 기존 실행 중인 CASE의 산출물을 덮어쓰지 않는다. 기간·도메인을 바꿀 때 CASE 경로 및 모든 설정을 함께 변경한다.

```bash
source ~/.bashrc
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
mkdir -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/{WPS,OBSGRID,WRF,MCIP,EMIS,CMAQ,POST,LOG}
mkdir -p /home/woogon/CMAQ_MODEL/DATA/{WPS_GEOG,MET/FNL,MET/OBS/SFC_LITTLE_R}
for exe in WPS-4.5/geogrid/src/geogrid.exe WPS-4.5/ungrib/src/ungrib.exe WPS-4.5/metgrid/src/metgrid.exe OBSGRID/src/obsgrid.exe WRFV4.5.1/main/real.exe WRFV4.5.1/main/wrf.exe; do
  test -x "/home/woogon/CMAQ_MODEL/$exe" || echo "STOP: missing $exe"
  ldd "/home/woogon/CMAQ_MODEL/$exe" | grep 'not found'
done
```

실행파일 누락 또는 라이브러리 연결 오류가 있으면 설치 단계로 돌아간다.
### 15.2 정적 지형자료 및 FNL 다운로드

정적 자료는 [공식 WPS 지형자료 페이지](https://www2.mmm.ucar.edu/wrf/users/download/get_sources_wps_geog.html)에서 현재 GEOGRID.TBL이 요구하는 지형·토양·식생·MODIS 자료를 준비하고 WPS_GEOG에 압축 해제한다. 기존 서버에서는 준비된 자료를 재사용한다. 신규 geogrid는 MODIS 21 category를 표준으로 한다. `geog_data_res='default',...`는 로컬 GEOGRID.TBL의 LANDUSEF 항목이 21-category MODIS 자료를 선택하는지 확인한 뒤 사용한다. USGS 기반 기존 geo_em에 WRF의 num_land_cat만 21로 바꾸지 않는다.

FNL은 [NCAR ds083.2 / d083002](https://gdex.ucar.edu/datasets/d083002/)의 1도 GRIB2 분석자료를 사용한다. 00/06/12/18 UTC 자료를 모의 시작부터 종료까지 빠짐없이 준비한다. 월 경계를 넘으면 모든 해당 월을 준비한다. 예시 파일명은 `fnl_20260831_00_00.grib2`이다.

<a id="fnl-download"></a>

**사용자 제공 download_fnl.sh 생성과 실행**

아래 원문은 사용자가 제공한 스크립트이다. 새 시스템에서는 아래 블록을 EOF까지 붙여넣어 실제 파일을 생성한다. 기존 서버에 같은 파일이 있으면 생성 블록은 생략하고 실행 단계부터 따른다. Bash·GNU date·wget을 사용한다.

```bash
mkdir -p /home/woogon/CMAQ_MODEL/SCRIPTS
cat > /home/woogon/CMAQ_MODEL/SCRIPTS/download_fnl.sh <<'EOF'
#!/bin/bash

# ============================================================
# NCEP FNL (ds083.2) Download Script
#
# FNL:
#   - 1 degree x 1 degree
#   - 6-hour interval (00, 06, 12, 18 UTC)
#   - GRIB2
#
# Usage:
#   ./download_fnl.sh YYYYMMDD   YYYYMMDD     (whole days: start 00 UTC ~ end 18 UTC)
#   ./download_fnl.sh YYYYMMDDHH YYYYMMDDHH   (exact analysis times)
#
# Example:
#   ./download_fnl.sh 20261001 20261031       (2026-10-01 00 ~ 2026-10-31 18 UTC)
#   ./download_fnl.sh 2025122000 2026020118
#
# Data directory:
#   /home/woogon/CMAQ_MODEL/DATA/MET/FNL/YYYY/MM/
# ============================================================

set -e

BASE_DIR="/home/woogon/CMAQ_MODEL/DATA/MET/FNL"

BASE_URL="https://thredds.rda.ucar.edu/thredds/fileServer/files/g/d083002/grib2"

START="$1"
END="$2"


# ------------------------------------------------------------
# Check arguments
# ------------------------------------------------------------

if [ $# -ne 2 ]; then
    echo
    echo "Usage:"
    echo "  $0 YYYYMMDD   YYYYMMDD     (whole days: 00 ~ 18 UTC)"
    echo "  $0 YYYYMMDDHH YYYYMMDDHH   (exact times)"
    echo
    echo "Example:"
    echo "  $0 20261001 20261031"
    echo "  $0 2025122000 2026020118"
    echo
    exit 1
fi


# ------------------------------------------------------------
# Check date format
# ------------------------------------------------------------

# 8자리(YYYYMMDD)는 시작일 00 UTC, 종료일 18 UTC로 바꾼다
if [[ "$START" =~ ^[0-9]{8}$ ]]; then
    START="${START}00"
fi
if [[ "$END" =~ ^[0-9]{8}$ ]]; then
    END="${END}18"
fi

if [[ ! "$START" =~ ^[0-9]{10}$ ]] || [[ ! "$END" =~ ^[0-9]{10}$ ]]; then
    echo "ERROR: Date format must be YYYYMMDD or YYYYMMDDHH"
    exit 1
fi

# FNL 분석 시각(00/06/12/18 UTC)만 허용
for T in "$START" "$END"; do
    case "${T:8:2}" in
        00|06|12|18) ;;
        *) echo "ERROR: Hour must be 00, 06, 12 or 18 UTC: $T"; exit 1 ;;
    esac
done

# 존재하지 않는 날짜 확인 (예: 20260231)
date -u -d "${START:0:8}" +%s >/dev/null 2>&1 || { echo "ERROR: Invalid date: ${START:0:8}"; exit 1; }
date -u -d "${END:0:8}"   +%s >/dev/null 2>&1 || { echo "ERROR: Invalid date: ${END:0:8}"; exit 1; }


START_DATE="${START:0:8} ${START:8:2}:00 UTC"
END_DATE="${END:0:8} ${END:8:2}:00 UTC"

CURRENT=$(date -d "$START_DATE" +%s)
END_SEC=$(date -d "$END_DATE" +%s)


if [ "$CURRENT" -gt "$END_SEC" ]; then
    echo "ERROR: START time is later than END time."
    exit 1
fi


echo
echo "============================================================"
echo " NCEP FNL DOWNLOAD"
echo "============================================================"
echo " Start : $START UTC"
echo " End   : $END UTC"
echo " Base  : $BASE_DIR"
echo "============================================================"
echo


# ------------------------------------------------------------
# Download every 6 hours
# ------------------------------------------------------------

while [ "$CURRENT" -le "$END_SEC" ]; do

    YYYY=$(date -u -d "@$CURRENT" +%Y)
    MM=$(date -u -d "@$CURRENT" +%m)
    DD=$(date -u -d "@$CURRENT" +%d)
    HH=$(date -u -d "@$CURRENT" +%H)

    YYYYMM="${YYYY}.${MM}"
    YYYYMMDD="${YYYY}${MM}${DD}"

    OUTDIR="${BASE_DIR}/${YYYY}/${MM}"

    mkdir -p "$OUTDIR"

    FILE="fnl_${YYYYMMDD}_${HH}_00.grib2"

    URL="${BASE_URL}/${YYYY}/${YYYYMM}/${FILE}"

    echo "------------------------------------------------------------"
    echo "File : $FILE"
    echo "Path : $OUTDIR"

    # GDEX 서버 요청 제한(429 Too Many Requests) 대응:
    # 실패하면 60초 쉬고 최대 5번 다시 시도, 성공하면 다음 파일 전에 5초 쉼
    OK=0
    for TRY in 1 2 3 4 5; do
        if wget -c -P "$OUTDIR" "$URL"; then
            OK=1
            break
        fi
        echo "Download failed (try $TRY/5). Waiting 60 s before retry..."
        sleep 60
    done

    if [ "$OK" -ne 1 ]; then
        echo "ERROR: Failed to download $FILE after 5 tries."
        echo "Wait a while, then run the same command again (wget -c resumes)."
        exit 1
    fi

    sleep 5

    CURRENT=$((CURRENT + 21600))

done


echo
echo "============================================================"
echo " FNL download completed."
echo "============================================================"
echo


# ------------------------------------------------------------
# List downloaded files
# ------------------------------------------------------------

find "$BASE_DIR" \
    -type f \
    -name "fnl_*.grib2" \
    -newermt "$START_DATE UTC" \
    2>/dev/null | sort

echo
EOF
chmod +x /home/woogon/CMAQ_MODEL/SCRIPTS/download_fnl.sh
bash -n /home/woogon/CMAQ_MODEL/SCRIPTS/download_fnl.sh
```

**실제 호출 명령:**

```bash
/home/woogon/CMAQ_MODEL/SCRIPTS/download_fnl.sh 2025122000 2026020118
```

두 인자는 시작·종료이며 종료도 포함한다. 각 인자는 날짜(YYYYMMDD) 또는 UTC 시각(YYYYMMDDHH)으로 쓴다. 날짜만 쓰면 시작은 그 날 00 UTC, 종료는 그 날 18 UTC로 처리한다. 두 형식은 섞어 쓸 수 있다.

| 입력 | 받는 기간 | 파일 수 |
|---|---|---|
| `20261001 20261031` | 2026-10-01 00 UTC ~ 2026-10-31 18 UTC | 124 |
| `20261001 2026110100` | 2026-10-01 00 UTC ~ 2026-11-01 00 UTC | 125 |
| `2025122000 2026020118` | 2025-12-20 00 UTC ~ 2026-02-01 18 UTC (1월 CASE) | 176 |

표준 1월 CASE의 2025-12-20 00 UTC~2026-02-01 18 UTC는 6시간 간격 총 176개 파일이다. 이 날짜는 케이스별 변경값이다. 다른 기간에는 namelist.wps/namelist.input과 함께 바꾼다. WRF는 종료 시각의 자료까지 필요하므로, 모의 종료가 다음 날 00 UTC이면 종료를 날짜가 아닌 10자리(예: `2026110100`)로 쓴다. 시각은 00/06/12/18 UTC만 허용하며, 다른 시각·없는 날짜·시작이 종료보다 늦은 경우 스크립트가 오류로 멈춘다.

저장 위치는 /home/woogon/CMAQ_MODEL/DATA/MET/FNL/YYYY/MM/이며 월 경계를 자동으로 넘긴다. URL은 스크립트의 BASE_URL 아래 YYYY/YYYY.MM/fnl_YYYYMMDD_HH_00.grib2를 사용한다. wget -c로 중단된 다운로드를 이어받는다. NCAR GDEX 서버는 요청이 많으면 `429 Too Many Requests`를 반환하므로, 스크립트는 파일마다 5초 쉬고 실패 시 60초 간격으로 최대 5번 다시 시도한다. 5번 모두 실패하면 멈추며, 시간이 지난 뒤 같은 명령을 다시 실행하면 받은 파일은 건너뛰고 이어받는다. 429가 난 직후 반복 실행하면 IP가 차단될 수 있으므로 `pgrep -a wget`으로 남은 다운로드가 없는지 확인하고 시간을 두고 다시 실행한다.

**모의 기간의 파일 누락·빈 파일·GRIB2 시작 헤더 확인:**

```bash
(
set -e
fnl_start=2025122000
fnl_end=2026020118
fnl_current=$(date -u -d "${fnl_start:0:8} ${fnl_start:8:2}:00 UTC" +%s)
fnl_end_sec=$(date -u -d "${fnl_end:0:8} ${fnl_end:8:2}:00 UTC" +%s)
fnl_count=0
while [ "$fnl_current" -le "$fnl_end_sec" ]; do
    fnl_file=/home/woogon/CMAQ_MODEL/DATA/MET/FNL/$(date -u -d "@$fnl_current" +%Y/%m)/fnl_$(date -u -d "@$fnl_current" +%Y%m%d_%H)_00.grib2
    test -s "$fnl_file" || { echo "누락 또는 빈 파일: $fnl_file"; exit 1; }
    test "$(head -c 4 "$fnl_file")" = GRIB || { echo "GRIB 헤더 오류: $fnl_file"; exit 1; }
    test "$(od -An -tu1 -j7 -N1 "$fnl_file" | tr -d '[:space:]')" = 2 || { echo "GRIB2 edition 오류: $fnl_file"; exit 1; }
    ls -lh "$fnl_file"
    fnl_count=$((fnl_count + 1))
    fnl_current=$((fnl_current + 21600))
done
echo "확인된 기간 내 파일 수: $fnl_count"
)
```

검사 블록의 날짜도 다운로드 인자와 함께 바꾼다. 헤더 검사는 파일 전체 무결성 검사를 대신하지 않으므로 이후 ungrib 성공 여부도 확인한다. 스크립트 마지막 find는 파일 수정시각으로 목록을 고르며 "$START_DATE UTC"에 UTC가 중복되어 목록이 비어 있을 수 있다. 따라서 마지막 목록만 보고 기간별 자료 확보를 판단하지 않고 위 파일명 기반 검사를 사용한다. 계정 인증 정보는 문서나 Git에 넣지 않는다.

### 15.3 지상 관측자료 다운로드·자르기

#### 15.3.1 자료

| 항목 | 값 |
|---|---|
| 자료 | NCEP ADP Global Surface Observational Weather Data, little_r 형식 (NSF NCAR GDEX ds461.0) |
| 간격·크기 | 6시간(00/06/12/18 UTC), 파일당 약 145 MB |
| 주소 규칙 | `https://osdf-director.osg-htc.org/ncar/gdex/d461000/little_r/YYYY/SURFACE_OBS:YYYYMMDDHH` |
| 로그인 | 필요 없음 (2026-12-15 서버에서 확인) |

> **참고: NCAR 자료실 주소 변경** NCAR Research Data Archive(`rda.ucar.edu`)는 2025-09-09부터 GDEX(`https://gdex.ucar.edu`)로 바뀌었다. 예전 주소는 `no available server`가 나온다. FNL을 받는 `download_fnl.sh`의 `thredds.rda.ucar.edu` 주소는 2026-12-15 기준 정상 작동한다.

> **참고: 고층 관측(ds351.0)은 쓰지 않는다** 같은 규칙의 고층 파일(`d351000/little_r/YYYY/OBS:YYYYMMDDHH`)은 파일 하나가 약 3.2 GB(1월 CASE 기간 약 550 GB)다. PX 토양 조정에 쓰는 `wrfsfdda`는 지상 관측만으로 만들어지고, 라디오존데는 FNL 생성 단계에서 이미 동화되어 있어 다시 넣는 효과가 작다. OBSGRID는 고층 관측 없이도 실행되며 위쪽 대기는 FNL 첫 추정장을 그대로 쓴다.

#### 15.3.2 스크립트 올리기 (최초 1회)

[`download_sfcobs.sh`](files/obsgrid/download_sfcobs.sh)를 `SCRIPTS/`에 올리고 실행 권한을 준다.

```powershell
scp $HOME\Downloads\download_sfcobs.sh woogon@AQM_SERVER:/home/woogon/CMAQ_MODEL/SCRIPTS/download_sfcobs.sh
```

```bash
cd /home/woogon/CMAQ_MODEL/SCRIPTS
chmod +x download_sfcobs.sh
md5sum download_sfcobs.sh
```

스크립트는 시각마다 ① 전 세계 원본을 `tmp/` 작업 폴더에 받고(실패 시 60초 쉬고 최대 5번 재시도) ② `window_obs.exe`로 27KM 범위(북위 15~60°, 동경 85~165°)만 자르고 ③ `EASTASIA/YYYY/MM/SURFACE_OBS_YYYYMMDDHH`로 보관하고 ④ 원본을 지운다. 이미 보관된 시각은 건너뛰므로, 중단되면 같은 명령을 다시 실행한다. 사용법은 `download_fnl.sh`와 같다.

#### 15.3.3 실행

```bash
tmux new -s sfcobs
cd /home/woogon/CMAQ_MODEL/SCRIPTS
./download_sfcobs.sh 20251220 20260201
```

날짜를 8자리로 넣으면 시작일 00 UTC ~ 종료일 18 UTC로 잡힌다.

정상 결과: 시각마다 `Obs  : global 14만여 -> kept 5천~6천여 (...bytes)`, 마지막에 `Files in period : 176 / 176`.

#### 15.3.4 확인 기록 (2026-12-15)

| 폴더 | 파일 수 | 용량 |
|---|---|---|
| `EASTASIA/2025/12` | 48 | 274 MB |
| `EASTASIA/2026/01` | 124 | 694 MB |
| `EASTASIA/2026/02` | 4 | 23 MB |

로그(`logs/download_sfcobs_2025122000_2026020118.log`) 실패 기록 0건, 시각별 남은 관측 5,061~6,431개.

---

## 16. 모델링 CASE 설정

### 16.1. 범위와 현재 상태

2026년 1년 CMAQ 5.5 결과를 만들어 기존 운영 CMAQ 4.7.1 대비 정확도를 평가한다. `TEST_20260901`은 신규 CMAQ 5.5의 Noah 기반 시험 사례이며, 기존 운영 CMAQ 4.7.1과 구분한다. 한 달 단위로 1월부터 차례로 실행하며, 첫 CASE는 `CASES/BUSAN/202601`(2025-12-20 00 UTC ~ 2026-02-01 18 UTC, UTC 1월 1일 기준 스핀업 12일 포함)이다.

| 단계 | 상태 (2026-12-26 기준) | 근거 |
|---|---|---|
| OBSGRID·window_obs 설치 | **완료** | [§12~13](#obsgrid-install) |
| 지상 관측자료 다운로드·자르기 (§15.3) | **완료** — 176/176 시각, 실패 0건 | `DATA/MET/OBS/SFC_LITTLE_R/logs/` |
| WPS ungrib·metgrid (§17) | **완료** — `met_em` 704개 (176 시각 × 4 도메인) | `202601/WPS/ungrib.log`, `metgrid.log` |
| OBSGRID d01 (§18) | **완료** — `metoa_em` 176개, `wrfsfdda_d01` (2026-12-16, 약 65분) | `202601/OBSGRID/obsgrid_d01.log` |
| OBSGRID d02~d04 (§18) | **완료** — 도메인마다 `metoa_em` 176개, `wrfsfdda` 1개 (2026-12-17 11:04~11:23) | `202601/OBSGRID/obsgrid_d0[2-4].log` |
| real.exe (PX, §19) | **완료** — `SUCCESS COMPLETE REAL_EM INIT` (2026-12-17 13:06~13:11) | `202601/WRF/real_logs/` |
| wrf.exe (PX, §20) | **완료** — `SUCCESS COMPLETE WRF` (2026-12-17 시작, 12-18 네트워크 끊김으로 중단 → 모델 시각 2025-12-26 00 UTC restart 파일로 재시작 → 2026-12-24 14:10 종료) | [§20.3](#wrf-run-record), `202601/WRF/rsl.error.0000` |
| wrfout 연속성 | **확인** — 도메인마다 1시간 간격 1051개 시각(2025-12-20_00 ~ 2026-02-01_18), 빠짐·중복 없음 | [§20.5](#wrf-restart-overlap) |
| MCIP (PX) | **완료** — 전체 기간 한 세트(stamp `2025122001`, 1050시간), 4개 도메인 `NORMAL TERMINATION` (2026-12-24) | [§21](#wrf-mcip-link) |
| SMOKE | **완료** — 국내·HTAP·병합(12-27, 176개 QA) | [SMOKE 06](../smoke/06_SMOKE_Busan_Sector_Merge_Guide.md) |
| CMAQ PX·날림먼지 | 27KM CAMS ICBC·1시간 시험 성공(12-30), 전체 연결·실제 배출 검증 예정 | [CMAQ §12](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601) |

이 표의 '처리 중'·'예정' 항목은 아직 검증되지 않았다. 확인되면 이 문서에 결과를 추가한다.

### 16.2. 폴더 구조

```text
/home/woogon/CMAQ_MODEL/
├── DATA/MET/
│   ├── FNL/YYYY/MM/                          # 기존
│   └── OBS/SFC_LITTLE_R/                     # 신규: 지상 관측 (ds461.0)
│       ├── EASTASIA/YYYY/MM/SURFACE_OBS_YYYYMMDDHH   # 27KM 범위로 자른 파일 (보관)
│       ├── tmp/                              # 전 세계 원본 임시 작업 (자동 삭제)
│       └── logs/                             # 시각별 관측 수 기록
├── SCRIPTS/
│   ├── download_fnl.sh                       # 기존
│   └── download_sfcobs.sh                    # 신규
└── CASES/BUSAN/202601/
    ├── WPS/       # geo_em(재사용), namelist.wps, ungrib·metgrid 로그
    ├── OBSGRID/   # 신규: met_em, obs:* 링크, namelist.oa.d01~d04, metoa_em, wrfsfdda
    ├── WRF/  MCIP/  EMIS/  CMAQ/  POST/
    └── LOG/       # 긴 확인 결과 저장 (예: C1-2_check.txt)
```

> **참고: 파일 이름의 콜론** 원본 관측 파일 이름(`SURFACE_OBS:2026010100`)의 콜론(`:`)은 Windows(NTFS) 외장하드에 저장할 수 없다. 보관 이름은 `SURFACE_OBS_2026010100`으로 하고, OBSGRID가 요구하는 이름(`obs:2026-01-01_00`)은 CASE 폴더에서 링크로 만든다.

### 16.3 표준 PX 설정 및 과거 Noah 시험 설정 비교

#### 16.3.1 처리 흐름

```text
기존 : FNL → WPS(ungrib → metgrid) ─────────────────→ real.exe → wrf.exe(Noah)
신규 : FNL → WPS(ungrib → metgrid) → OBSGRID ─────────→ real.exe → wrf.exe(PX)
                                       ↑    ├ metoa_em  (관측 반영 입력장)
                       지상 관측(ds461.0)    └ wrfsfdda  (지표 분석장, PX 토양 조정)
```

#### 16.3.2 설정 비교

| 구분 | 기존 (TEST_20260901) | 표준 (202601~) | 실행 검증 상태 |
|---|---|---|---|
| 입력 자료 | FNL | FNL + **NCEP ADP 지상 관측(ds461.0)** | 적용 |
| metgrid 출력 위치 | `CASE/WRF/` | **`CASE/OBSGRID/`** | 적용 |
| real.exe 입력 | `met_em` | **`metoa_em`** (OBSGRID 결과) | 적용·검증 (wrf.exe 정상 종료) |
| 지표모델 `sf_surface_physics` | 2 (Noah) | **7 (PX)** | 적용·검증 (wrf.exe 정상 종료) |
| 지표층 `sf_sfclay_physics` | 1 | **7 (PX 지표층)** | 적용·검증 (wrf.exe 정상 종료) |
| 경계층 `bl_pbl_physics` | 1 (YSU) | **7 (ACM2)** | 적용·검증 (wrf.exe 정상 종료) |
| 토양층 `num_soil_layers` | 4 | **2** | 적용·검증 (wrf.exe 정상 종료) |
| PX 토양 조정 | 없음 | **`pxlsm_soil_nudge=1`** (4개 도메인, `wrfsfdda` 사용) | 적용·검증 (wrf.exe 정상 종료) |
| 지표 분석 너징 | 없음 | **`grid_sfdda=1, 1, 0, 0`** (`wrfsfdda` 사용) | 적용·검증 (wrf.exe 정상 종료) |
| 적운 `cu_physics` | 1, 1, 1, 1 | **1, 1, 0, 0** (3·1km 끔) | 적용·검증 (wrf.exe 정상 종료) |
| 3차원 분석 너징 `grid_fdda` | 1, 1, 1, 1 | **1, 1, 0, 0** (안쪽 도메인 끔) | 적용·검증 (wrf.exe 정상 종료) |
| 경계층 안 너징 | d01만 제외, d02~d04는 경계층 안까지 | 너징하는 d01·d02 모두 경계층 안 기온·습도 제외 | 적용·검증 (wrf.exe 정상 종료) |
| CMAQ 날림먼지 `CTM_WB_DUST` | N | **Y** | 표준 채택, 27KM 1시간 시험 성공; 실제 배출 검증 예정 |

- **3·1km 적운 끔:** 격자가 작으면 모델이 대류를 직접 계산한다. 적운 모수화까지 켜면 같은 대류를 두 번 계산해 강수가 틀어지고, CMAQ 습성침착·구름 화학·일사량에 영향을 준다.
- **안쪽 도메인 너징 조정:** FNL(약 1°)은 매끈한 장이라 1·3km가 만드는 해륙풍·산곡풍·도시 효과를 뭉개 버린다. 부산은 해륙풍이 오존·PM 분포에 중요하다.
- PX·적운·너징을 함께 바꾸므로 기상 개선이 어느 변경 덕분인지는 구분되지 않는다. 이번 목적은 기존 체계와 새 체계의 비교이므로 함께 바꾼다.
- 실제 사용한 `namelist.input`은 [`202601/namelist.input`](files/obsgrid/202601/namelist.input)(md5 `d84d1462a9054877527da53fe0d6bf74`)이다. 주요 추가값: `auxinput1_inname = "metoa_em.d<domain>.<date>"`, `pxlsm_smois_init = 1`, `pxlsm_modis_veg = 1`, `gfdda_interval_m`·`sgfdda_interval_m = 360`(6시간 분석에 맞춤), `gfdda_end_h`·`sgfdda_end_h = 1080`(모의 1050시간 포함), `restart_interval = 4320`(3일).
- `grid_sfdda`는 d03·d04에서 0이지만, `pxlsm_soil_nudge = 1`이라 d03·d04도 `wrfsfdda`를 읽는다(wrf.exe 로그 `Input data is acceptable to use: wrfsfdda_d03`·`_d04` 확인).
- **`pxlsm_soil_nudge`는 `&fdda`에 쓴다.** 이름 때문에 `&physics`에 넣기 쉽지만 WRF Registry상 `&fdda` 항목이라, `&physics`에 두면 real.exe가 namelist를 읽다가 멈춘다([부록 A.4](#px-run-troubleshooting) 1번).
- **`rinblw = 250.`(4개 도메인)이 필요하다.** 지표 분석 너징·PX 토양 조정에서 관측 신뢰 반경(km)으로 쓰이며, 값이 없으면 wrf.exe가 시작 직후 `Error in rinblw`로 멈춘다([부록 A.4](#px-run-troubleshooting) 2번). `pxlsm_modis_veg = 1`은 `wrflowinp`의 식생값을 쓰므로 `sst_update = 1`(`auxinput4`, 360분)과 함께 둔다.
- 중간에 멈춰 restart로 이어 돌릴 때는 [`202601/namelist.input.restart`](files/obsgrid/202601/namelist.input.restart)(md5 `6afef31f8e160be990304133e349779f`)처럼 `start_day`·`run_days`·`restart` 세 값만 바꾼다([§20.4](#wrf-restart)).

#### 16.3.3 비용

| 항목 | 1월 CASE 기준 |
|---|---|
| 지상 관측 다운로드·자르기 | 약 3.5시간 (시각당 약 80초), 보관 약 1 GB |
| ungrib | 약 2분, 중간 파일 8.5 GB (metgrid 후 삭제) |
| metgrid | 약 50분, `met_em` 4.9 GB |
| OBSGRID d01 | 약 65분 (시각당 약 22초, 코어 1개 사용), `metoa_em` 5.8 GB, `wrfsfdda` 337 MB |
| OBSGRID d02~d04 | 약 13 / 4 / 1.5분 (`print_obs_files=.FALSE.`), `metoa_em` 2.0 / 2.0 / 1.6 GB |
| real.exe | 약 5분 (4코어), `wrfbdy_d01` 605 MB, `wrffdda_d01·d02` 3.8·1.2 GB |
| wrf.exe | 실제 1시간에 모델 약 7.2시간, 1050시간 모의에 약 6일(4코어 전부 사용). 202601은 중단·재시작으로 약 7일 |
| MCIP | 4개 도메인 약 45분, 산출물 27KM 71 GB · 09KM 18 GB · 03KM 23 GB · 01KM 약 19 GB |

### 16.4 CASE 설정 파일 및 공통 실행 방법

이 문서와 함께 쓰는 파일(`docs/wrf/files/obsgrid/`):

| 파일 | 서버 위치 | md5 |
|---|---|---|
| [`download_sfcobs.sh`](files/obsgrid/download_sfcobs.sh) | `SCRIPTS/download_sfcobs.sh` | `4a67b9e2379d652122e09951a68877ce` |
| [`202601/namelist.wps`](files/obsgrid/202601/namelist.wps) | `CASES/BUSAN/202601/WPS/namelist.wps` | `eaf660039cbe4f16562874e217fe4169` |
| [`202601/namelist.oa.d01`](files/obsgrid/202601/namelist.oa.d01) | `CASES/BUSAN/202601/OBSGRID/` | `32e5f645581485c640a76cdf619fb849` |
| [`202601/namelist.oa.d02`](files/obsgrid/202601/namelist.oa.d02) | 〃 | `547eb9fe22260f0fc8e60fb3c63b5a56` |
| [`202601/namelist.oa.d03`](files/obsgrid/202601/namelist.oa.d03) | 〃 | `485886837a48f827ea24254d12a40db3` |
| [`202601/namelist.oa.d04`](files/obsgrid/202601/namelist.oa.d04) | 〃 | `e53c7ff625aef50b9362c9df8827f545` |
| [`202601/namelist.input`](files/obsgrid/202601/namelist.input) | `CASES/BUSAN/202601/WRF/namelist.input` (처음 시작; 재시작 후 `namelist.input.run1`로 보관) | `d84d1462a9054877527da53fe0d6bf74` |
| [`202601/namelist.input.restart`](files/obsgrid/202601/namelist.input.restart) | `CASES/BUSAN/202601/WRF/namelist.input` (2025-12-26 restart 파일로 재시작할 때 사용) | `6afef31f8e160be990304133e349779f` |

오래 걸리는 단계(관측 다운로드, metgrid, OBSGRID)는 `tmux` 안에서 실행한다. 접속이 끊겨도 작업이 계속된다.

```bash
tmux new -s 이름        # 새 작업 창 (예: sfcobs, wps, obsgrid)
# 빠져나오기: Ctrl+b 를 눌렀다 떼고 d   (작업은 계속됨)
tmux attach -t 이름     # 다시 들어가기
```

> **참고:** tmux 창 안에서 `Ctrl+c`를 누르면 실행 중인 작업이 멈춘다.

---

## 17. WPS 실행 (geogrid → ungrib → metgrid)

### 17.1 namelist.wps와 지형 파일

[`202601/namelist.wps`](files/obsgrid/202601/namelist.wps)를 `CASES/BUSAN/202601/WPS/`에 올린다. TEST_20260901 설정에서 아래만 바꿨다.

| 항목 | TEST_20260901 | 202601 |
|---|---|---|
| `start_date` (4도메인) | `2026-08-31_00:00:00` | `2025-12-20_00:00:00` |
| `end_date` (4도메인) | `2026-09-02_00:00:00` | `2026-02-01_18:00:00` |
| `opt_output_from_geogrid_path` | `.../TEST_20260901/WPS/` | `.../202601/WPS/` |
| `opt_output_from_metgrid_path` | `.../TEST_20260901/WRF/` | **`.../202601/OBSGRID/`** |

평가기간은 2026-01-01 00 KST 이상 ~ 2026-02-01 00 KST 미만(2025-12-31 15 UTC 이상 ~ 2026-01-31 15 UTC 미만)이다. 기존 CASE 종료 시각 2026-02-01 18 UTC는 평가 종료 이후까지 확보한 입력 기간으로 유지한다. 월별 시간 집계 시 KST/UTC와 농도 평균·순간값의 시간 정의를 구분한다. 1월 검증 사례에서는 도메인이 같아 TEST_20260901의 `geo_em`을 복사했다. 새 장비에서 처음 실행하거나 도메인·정적 자료가 변경된 경우에는 아래 geogrid 신규 생성 절차를 사용한다. PX 적용에 필요한 토지이용·토양 입력의 적합성도 확인한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601
mkdir -p OBSGRID
cd WPS
cp ../../TEST_20260901/WPS/geo_em.d0?.nc .
{ md5sum namelist.wps; echo "== diff"; diff ../../TEST_20260901/WPS/namelist.wps namelist.wps; echo "== files"; ls -l; } > ../LOG/C1-2_check.txt 2>&1
```

> **참고:** TEST_20260901의 `namelist.wps`는 Windows 줄바꿈(CRLF)이라 `diff`가 파일 전체를 다르다고 표시한다. 내용 차이는 위 표의 10줄뿐이며 WPS는 두 형식을 모두 읽는다.


### 17.1.1 geogrid 신규 생성 (재사용할 geo_em이 없거나 격자가 바뀐 경우)

§15.2의 정적 지형자료와 §16.4의 CASE용 namelist.wps를 준비한다. 다음은 표준 CASE 경로로 바꾼 실행 예시다. 신규 PX 환경에서의 지형 적합성은 실제 입력으로 확인한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WPS
ls -l namelist.wps
grep -E 'opt_geogrid_tbl_path|opt_metgrid_tbl_path|geog_data_path' namelist.wps
/home/woogon/CMAQ_MODEL/WPS-4.5/geogrid.exe
tail -30 geogrid.log
ls -lh geo_em.d0*.nc
for f in geo_em.d0?.nc; do
  ncdump -h "$f" | grep -E 'MMINLU|NUM_LAND_CAT'
done
```

GEOGRID.TBL/METGRID.TBL은 namelist.wps의 경로 옵션으로 참조한다. 4개 도메인의 정상 생성, 토지이용 분류·토양자료·격자 정합성을 확인한 후 ungrib으로 진행한다.

### 17.2 ungrib

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WPS
ln -sf /home/woogon/CMAQ_MODEL/WPS-4.5/ungrib/Variable_Tables/Vtable.GFS Vtable
F=/home/woogon/CMAQ_MODEL/DATA/MET/FNL
ls $F/2025/12/fnl_*.grib2 $F/2026/01/fnl_*.grib2 $F/2026/02/fnl_20260201_*.grib2 | wc -l
/home/woogon/CMAQ_MODEL/WPS-4.5/link_grib.csh $F/2025/12/fnl_*.grib2 $F/2026/01/fnl_*.grib2 $F/2026/02/fnl_20260201_*.grib2
ls GRIBFILE.* | wc -l
/home/woogon/CMAQ_MODEL/WPS-4.5/ungrib.exe > ungrib_run.log 2>&1
tail -3 ungrib.log
ls FNL:* | wc -l
```

정상 결과: 파일 수 176, `GRIBFILE.AAA -> .../fnl_20251220_00_00.grib2` ~ `GRIBFILE.AGT -> .../fnl_20260201_18_00.grib2`, `*** Successful completion of program ungrib.exe ***`, 중간 파일 176개(8.5 GB).

> **참고:** `DATA/MET/FNL/2025/12`에는 20일 이후 파일만 있어 `fnl_*.grib2`로 지정해도 된다. 다른 달 또는 12월 전체 자료가 이미 존재하는 경우에는 시작·종료 시각으로 정확히 제한한 파일 목록을 지정한다.

### 17.3 metgrid

```bash
tmux new -s wps
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WPS
/home/woogon/CMAQ_MODEL/WPS-4.5/metgrid.exe > metgrid_run.log 2>&1
tail -2 metgrid.log
ls ../OBSGRID/met_em.d0* | wc -l
du -sh ../OBSGRID
```

정상 결과: `*** Successful completion of program metgrid.exe ***`, `met_em` 704개(4.9 GB). 약 50분 걸렸다.

### 17.4 ungrib 중간 파일 정리

metgrid가 끝나면 중간 파일은 필요 없다(FNL에서 다시 만들 수 있음). 로그·설정은 남긴다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WPS
rm -f FNL:* GRIBFILE.*
du -sh .
```

---

<a id="obsgrid-run"></a>

## 18. OBSGRID 실행

### 18.1 관측 파일 링크

OBSGRID는 관측 파일을 `obs_filename` 값 뒤에 `:YYYY-MM-DD_HH`를 붙인 이름으로 찾는다(`src/driver.F90`). 보관 파일을 이 이름으로 연결한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/OBSGRID
O=/home/woogon/CMAQ_MODEL/DATA/MET/OBS/SFC_LITTLE_R/EASTASIA
for f in $O/2025/12/SURFACE_OBS_* $O/2026/01/SURFACE_OBS_* $O/2026/02/SURFACE_OBS_*; do
  t=${f##*_}
  ln -sf $f "obs:${t:0:4}-${t:4:2}-${t:6:2}_${t:8:2}"
done
ls obs:* | wc -l
ls -L obs:* > /dev/null && echo "all links ok"
```

정상 결과: 176, `all links ok`. 기존 다운로드 범위에 다른 날짜 파일을 추가한 뒤 재실행하는 경우 위 와일드카드에 불필요한 시각이 포함될 수 있다. CASE 기간의 176개 시각만 정확히 연결되었는지 확인하고, 다르면 기간별 파일 목록을 만들어 다시 연결한다.

### 18.2 namelist.oa

OBSGRID는 한 번에 도메인 하나만 처리한다. [`202601/namelist.oa.d01`](files/obsgrid/202601/namelist.oa.d01)~`d04`(`grid_id`만 다름)를 `OBSGRID/`에 올린다. OBSGRID 배포본의 예제 `namelist.oa`에서 아래만 바꿨다.

| 항목 | 예제 | 202601 | 이유 |
|---|---|---|---|
| 기간 | 2006-12-19_12 ~ 12-20_12 | 2025-12-20_00 ~ 2026-02-01_18 | WPS 기간과 같게 |
| `interval` | 10800 | **21600** | `met_em` 간격(6시간) |
| `f4d` | .TRUE. | .TRUE. | `wrfsfdda` 생성 (PX 토양 조정에 필요) |
| `intf4d` | 10800 | **21600** | 관측 파일이 6시간 간격 |
| `grid_id` | 1 | 1 / 2 / 3 / 4 | 도메인별 실행 |
| `print_obs_files` | .TRUE. | **.FALSE.** | 품질검사 진단 파일을 쓰지 않음 (아래 참고) |

품질검사 기준과 분석 방법(`Cressman`, `radius_influence=0`)은 예제 기본값을 유지했다. 예제 파일에서 설정 묶음(`/`) 밖에 적힌 비활성 참고 줄은 뺐다.

> **참고: 품질검사 진단 파일(`print_obs_files`)** `.TRUE.`이면 시각마다 `qc_obs_raw.d0X.*`, `qc_obs_used.d0X.*`, `qc_obs_used_earth_relative.d0X.*`를 쓴다. d01 1개 도메인에서만 약 22.6 GB(각 15 / 3.8 / 3.8 GB)가 생겼다. 관측 검사 내용을 사람이 확인할 때만 쓰는 파일이며 WRF 입력이 아니다. 사용자 제공 소스 검토 기록에 따르면 `src/driver.F90`, `src/proc_oa.F90`에서 이 설정은 파일 출력 여부만 정하고 분석(`metoa_em`, `wrfsfdda`)에는 영향을 주지 않는다. 2026-12-16 d01은 `.TRUE.`로 실행한 뒤 진단 파일을 지웠고, d02부터는 `.FALSE.`로 실행한다. 향후 진단이 필요한 CASE에서는 `.TRUE.`로 변경해 확인하고 실제 실행 설정과 로그를 보존한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/OBSGRID
md5sum namelist.oa.d0*
```

### 18.3 실행

```bash
tmux new -s obsgrid
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/OBSGRID
cp namelist.oa.d01 namelist.oa
/home/woogon/CMAQ_MODEL/OBSGRID/obsgrid.exe > obsgrid_d01.log 2>&1
tail -3 obsgrid_d01.log
ls metoa_em.d01.* | wc -l
ls -lh wrfsfdda_d01
```

d02~d04는 `d01`을 각 도메인 번호로 바꿔 차례로 실행한다(같은 폴더에서 동시에 실행하면 `namelist.oa`가 섞인다).

진행 확인(작업 창에 들어가지 않고):

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/OBSGRID
ls metoa_em.d01.* 2>/dev/null | wc -l
tail -2 obsgrid_d01.log
```

정상 결과 확인 기준: 로그 끝에 `Successful completion of obsgrid`, 도메인마다 `metoa_em.d0X.*` 176개와 `wrfsfdda_d0X` 1개(175개 구간: 시각 176개 사이). 이 밖에 `plotobs_out.d0X.*`와 `OBS_DOMAIN*`(관측 너징용, 미사용)이 생긴다.

d02~d04 확인 기록 (2026-12-17, `print_obs_files=.FALSE.`, 서버 확인):

| 도메인 | 실행 시간 (`metoa_em` 첫 파일 ~ 마지막 파일) | `metoa_em` | `wrfsfdda` | 종료 메시지 |
|---|---|---|---|---|
| d02 | 11:04 ~ 11:18 (약 13분) | 176개, 2.0 GB | 115 MB, `Time` 175 | `Successful completion of obsgrid` |
| d03 | 11:18 ~ 11:22 (약 4분) | 176개, 2.0 GB | 112 MB, `Time` 175 | 〃 |
| d04 | 11:22 ~ 11:23 (약 1.5분) | 176개, 1.6 GB | 93 MB, `Time` 175 | 〃 |

- 사용한 `namelist.oa.d02~d04`의 md5는 §16.4 표와 같다.
- d01(약 65분)보다 훨씬 빠른 것은 진단 파일을 쓰지 않았고(`print_obs_files=.FALSE.`) 영역이 작기 때문으로 보인다.

d01 확인 기록 (2026-12-16 17:48~18:53, 약 65분; 사용자 제공 기록):

| 항목 | 결과 |
|---|---|
| 종료 메시지 | `Successful completion of obsgrid` |
| `metoa_em.d01.*` | 176개 (2025-12-20_00 ~ 2026-02-01_18), 5.8 GB |
| `wrfsfdda_d01` | 337 MB, `Time` 175 |
| 지표 분석 변수 | `T2`, `TH2`, `U10`, `V10`, `RH`, `Q2` (`*_NDG_OLD`/`*_NDG_NEW`) |
| 진단 파일 (`print_obs_files=.TRUE.`) | 약 22.6 GB → 삭제 (§18.2 참고) |

> **참고: 실행 시간** OBSGRID는 코어 1개만 쓴다. d01은 시각당 약 20~25초였다. 2월 CASE부터는 도메인별 작업 폴더를 나눠 d01~d04를 동시에 실행하는 자동화를 검토한다.

---

<a id="real-run"></a>

## 19. real.exe 실행 (표준 PX 입력; 2026-12-17 완료)

### 19.1 입력 및 namelist 확정

§16.3의 PX/ACM2 물리옵션과 FDDA 값을 적용한 [`202601/namelist.input`](files/obsgrid/202601/namelist.input)(md5 `d84d1462a9054877527da53fe0d6bf74`)을 `CASES/BUSAN/202601/WRF/`에 둔다. 기존 Noah namelist.input을 그대로 쓰지 않는다. 다른 달에 재사용할 때는 날짜(`start_*`, `end_*`, `run_days`, `run_hours`)와 실제 모의 길이를 먼저 수정하고, `gfdda_end_h`·`sgfdda_end_h`가 전체 너징 기간을 포함하는지, WPS/OBSGRID의 기간·자료 개수·시간 간격·restart 설정이 일치하는지 확인한다. 176개/175개는 1월 사례의 값이며 다른 달에는 실제 기간으로 다시 산정한다. 시작·종료 UTC, run_*, 수직층, 입력 토양층(num_metgrid_soil_levels)과 PX 모델 토양층(num_soil_layers=2)을 구분한다. 각 도메인의 metoa_em 176개 및 wrfsfdda(175개 구간)를 확인한다.

real.exe는 `&time_control`의 `auxinput1_inname = "metoa_em.d<domain>.<date>"`로 OBSGRID 산출물을 직접 읽는다(2026-12-17 확인: `metoa_em` 704개를 WRF 폴더에 링크해 실행). 원본 `met_em`으로 대체하지 않는다. WRF는 `wrfsfdda_d0X`를 읽는다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
ls -lh namelist.input
md5sum namelist.input
ln -sf ../OBSGRID/metoa_em.d0* .
ls metoa_em.d0* | wc -l
for d in 01 02 03 04; do
  test -s "../OBSGRID/wrfsfdda_d$d" || { echo "STOP: wrfsfdda_d$d"; break; }
  ln -sfn "../OBSGRID/wrfsfdda_d$d" .
done
WRFRUN=/home/woogon/CMAQ_MODEL/WRFV4.5.1/run
for f in LANDUSE.TBL VEGPARM.TBL SOILPARM.TBL GENPARM.TBL RRTM_DATA RRTM_DATA_DBL CAMtr_volume_mixing_ratio; do
  test -s "$WRFRUN/$f" || { echo "STOP: $f"; break; }
  ln -sfn "$WRFRUN/$f" .
done
```

위 7개 runtime 자료로 PX real.exe가 정상 종료했고 wrf.exe도 누락 파일 오류 없이 시작했다(2026-12-17). WRF run/ 전체를 링크하지 않는다. `metoa_em` 링크는 실행 기록 기준으로 `ln -sf ../OBSGRID/metoa_em.d0* .`이며 개수가 704개인지 확인한다.

### 19.2 실행 및 확인

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
mpirun -np 4 /home/woogon/CMAQ_MODEL/WRFV4.5.1/main/real.exe
grep "SUCCESS COMPLETE REAL" rsl.error.0000
ls -lh wrfinput_d0? wrfbdy_d01 wrffdda_d0? wrfsfdda_d0?
```

정상 종료, d01~d04 초기장, 외곽 경계장, 3차원 너징 도메인(d01·d02)의 wrffdda와 지표 분석장 존재 및 시간 정합성을 확인한다. 원본 로그를 `real_logs/`에 보존한 뒤 WRF를 실행한다.

2026-12-17 실행 기록 (13:06~13:11, 약 5분):

| 항목 | 결과 |
|---|---|
| 종료 메시지 | `d01 2026-02-01_18:00:00 real_em: SUCCESS COMPLETE REAL_EM INIT` |
| `wrfinput_d01~d04` | 26 / 8.4 / 8.6 / 6.8 MB, `SF_SURFACE_PHYSICS = 7`, 토양층 2개, `MODIFIED_IGBP_MODIS_NOAH` 21종 |
| `wrfbdy_d01` | 605 MB, `Time` 175 |
| `wrffdda_d01`, `wrffdda_d02` | 3.8 GB, 1.2 GB, `Time` 175 |
| `wrflowinp_d01~d04` | SST 갱신용 (`sst_update = 1`) |
| 로그 보존 | `202601/WRF/real_logs/rsl.*` |

<a id="wrf-run"></a>

## 20. WRF 실행 (PX/ACM2; 2026-12-24 완료)

43일 18시간(1050시간) 연속 모의이다. restart 파일은 3일마다(`restart_interval = 4320`) 남고, wrfout은 하루 24개 시각씩(`history_interval = 60`, `frames_per_outfile = 24`) 파일 하나로 묶인다.

### 20.1 실행

실행 중에는 4코어를 모두 쓰므로 다른 모델(CMAQ 등)을 동시에 돌리지 않는다. real.exe 로그를 먼저 보존한 뒤 실행한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
real_log_archive=../LOG/real_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$real_log_archive"
cp -p rsl.error.* rsl.out.* "$real_log_archive"/
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
nohup mpirun --mca pml ob1 --mca btl self,vader -np 4 /home/woogon/CMAQ_MODEL/WRFV4.5.1/main/wrf.exe > wrf_run.log 2>&1 &
echo $! > wrf_run.pid
```

- **`--mca pml ob1 --mca btl self,vader`:** 서버(AQM)는 무선랜만 쓴다. 옵션 없이 `mpirun -np 4`로 실행하면 OpenMPI가 UCX 통신 계층을 고르고, UCX는 무선랜 장치도 사용한다. 202601 첫 실행은 무선 모뎀이 꺼진 순간 `ucx send failed: Connection reset`으로 멈췄다([부록 A.4](#px-run-troubleshooting) 3번). 한 대 안의 4코어 통신은 공유 메모리(`vader`)로 충분하므로 이 옵션으로 네트워크와 분리한다. 재시작 후 같은 옵션으로 끝까지 정상 실행했다.
- **`nohup … &`:** ssh 접속이 끊겨도 계속 돈다. `tmux` 안에서 실행해도 된다.

### 20.2 진행 확인

d01의 wrfout 시각만 골라 보여 주고, wrf.exe가 끝나면 화면도 저절로 멈춘다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
tail -n +1 -f --pid=$(cat wrf_run.pid) rsl.error.0000 | grep --line-buffered -E "Writing wrfout_d01|Writing restart|SUCCESS COMPLETE WRF|FATAL|ucx"
grep -q "SUCCESS COMPLETE WRF" rsl.error.0000 && echo ">>>>> WRF 정상 종료" || echo ">>>>> WRF 중단: rsl.error.* 확인"
```

`Ctrl+C`로 보기를 멈춰도 wrf.exe는 계속 돈다. 종료 뒤 확인:

```bash
grep "SUCCESS COMPLETE WRF" rsl.error.0000
grep -niE 'FATAL|segmentation|MPI_ABORT|ucx' rsl.error.* rsl.out.* | head
ls -lh wrfout_d0* | tail
```

<a id="wrf-run-record"></a>

### 20.3 202601 실행 기록

| 항목 | 내용 |
|---|---|
| 첫 실행 | 2026-12-17 약 14:00 시작 (`mpirun -np 4`, 옵션 없음) |
| 속도 | 실제 1시간에 모델 약 7.2시간 |
| 중단 | 2026-12-18 19:55, 모델 시각 2025-12-28 20:47에서 `ucx send failed: Connection reset` — 무선 모뎀 꺼짐 |
| 재시작 | `wrfrst_d0?_2025-12-26_00:00:00`에서 [`namelist.input.restart`](files/obsgrid/202601/namelist.input.restart)와 §20.1의 `nohup mpirun --mca pml ob1 --mca btl self,vader -np 4`로 재시작 ([§20.4](#wrf-restart)) |
| 종료 | 2026-12-24 14:10 `SUCCESS COMPLETE WRF` |
| 시작 시 확인 | 4개 도메인 `wrfsfdda` 읽기, d01·d02 `wrffdda` 읽기 확인. `ghg_input available only for ...` 안내 1줄은 단파 복사 방안(Goddard, `ra_sw_physics = 2`)이 온실가스 입력을 지원하지 않는다는 뜻이며 실행에는 영향이 없다(TEST_20260901에서도 같은 안내) |

<a id="wrf-restart"></a>

### 20.4 중간에 멈췄을 때: restart 파일로 이어 돌리기

처음부터 다시 돌리지 않고 마지막 restart 파일에서 이어 간다. `wrfinput`·`wrfbdy`·`wrffdda`·`wrfsfdda`·`wrflowinp`와 `metoa_em` 링크는 재시작에도 쓰이므로 지우지 않는다.

**1) 이어 갈 restart 시각 고르기.** 4개 도메인 파일이 모두 있고 크기가 같은 시각 중 가장 늦은 것을 고른다. 3일 간격이라 202601에서는 12-28 20:47 중단 → `2025-12-26_00:00:00`.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
ls -l --time-style=long-iso wrfrst_d0?_*
```

**2) 첫 실행 로그와 namelist 보관.**

```bash
mkdir -p ../LOG/wrf_run1_rsl
mv rsl.error.* rsl.out.* ../LOG/wrf_run1_rsl/
cp -p namelist.input namelist.input.run1
```

**3) namelist 세 값만 바꾼다.** 1월 사례는 [`namelist.input.restart`](files/obsgrid/202601/namelist.input.restart)를 그대로 올린다.

| 항목 | 처음 시작 | 재시작 (2025-12-26 00 UTC) |
|---|---|---|
| `start_day` (4도메인) | 20 | **26** |
| `run_days` | 43 | **37** (`run_hours = 18` 그대로 → 남은 37일 18시간) |
| `restart` | `.false.` | **`.true.`** |

종료 시각(`end_*`), FDDA 시간창(`gfdda_end_h`·`sgfdda_end_h = 1080`, 모의 시작 기준)과 나머지 값은 바꾸지 않는다.

```bash
md5sum namelist.input            # 1월 사례: 6afef31f8e160be990304133e349779f
diff namelist.input.run1 namelist.input
```

**4) §20.1 명령으로 실행**하고 §20.2로 확인한다. 로그 첫 부분에 restart 파일을 읽었다는 줄과 모델 시각이 재시작 시각부터 늘어나는지 본다.

<a id="wrf-restart-overlap"></a>

### 20.5 restart 뒤 wrfout 겹침 정리

**왜 생기나:** restart 실행은 시작 시각(12-26 00)의 wrfout을 쓰지 않는다(`write_hist_at_0h_rst` 기본값 `.false.`). 그래서 새 파일 이름이 하루씩 1시간 밀려 `wrfout_d0X_2025-12-26_01:00:00`(26일 01시 ~ 27일 00시), `…_27_01:00:00` … 이 된다. 첫 실행이 남긴 `…_26_00:00:00`, `…_27_00:00:00`, `…_28_00:00:00`(28일은 20시까지만)은 같은 시각을 겹쳐 담는다.

**202601에서 한 정리 (2026-12-24):**

1. 첫 실행의 26·27·28일 파일을 `overlap_run1/`로 옮겼다.
2. 첫 실행 26일 파일에서 **26일 00시 한 시각만** 뽑아 `wrfout_d0X_2025-12-26_00:00:00`으로 만들었다(netCDF4 파이썬, 값은 원본 시각과 같음 확인). 12-26 00시는 restart 파일 시각이므로 두 실행의 값이 같다.
3. 아래 점검으로 도메인마다 1051개 시각이 1시간 간격으로 빠짐·중복 없이 이어짐을 확인했다. 누적 강수(`RAINC`+`RAINNC`)도 재시작 전후로 끊기지 않았다.
4. MCIP 정상 종료 후 `overlap_run1/`을 지웠다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/WRF
python3 - <<'PY'
import glob, datetime as dt, netCDF4 as nc
for d in range(1, 5):
    t = []
    for f in sorted(glob.glob(f'wrfout_d0{d}_*')):
        t += [b''.join(x).decode() for x in nc.Dataset(f)['Times'][:]]
    tt = [dt.datetime.strptime(s, '%Y-%m-%d_%H:%M:%S') for s in t]
    bad = sum(1 for a, b in zip(tt, tt[1:]) if b - a != dt.timedelta(hours=1))
    print(f'd0{d} n={len(t)} unique={len(set(t))} {t[0]} ~ {t[-1]} gaps/dups={bad}')
PY
```

정상 결과: 4개 도메인 모두 `n=1051 unique=1051 2025-12-20_00:00:00 ~ 2026-02-01_18:00:00 gaps/dups=0`.

> **다음 재시작부터 권장 (202601에서는 미검증):** 재시작 namelist의 `&time_control`에 `write_hist_at_0h_rst = .true.`를 넣으면 재시작 시각부터 wrfout을 쓰므로 파일 이름이 첫 실행과 같은 `…_00:00:00`으로 이어지고 겹치는 파일을 새 파일이 덮어쓴다. 적용하면 위 1~2번 정리가 필요 없는지 점검으로 확인한다.

### 20.6 결과 확인 (2026-12-24)

| 항목 | 결과 |
|---|---|
| 종료 메시지 | `SUCCESS COMPLETE WRF` |
| wrfout 시각 | 4개 도메인 각 1051개, 2025-12-20_00 ~ 2026-02-01_18, 빠짐·중복 없음 (§20.5) |
| PX 변수 | `LAI_PX`, `VEGF_PX`, `WSAT_PX`, `CLAY_PX`, `CSAND_PX`, `FMSAND_PX` 존재 — MCIP가 PX로 인식(§21) |
| 적운 | d04 `CU_PHYSICS = 0` (3·1km 끔 적용) |
| 지상 기상 성능 (ASOS 비교) | 평가 단계에서 수행 예정 (§21: 너징에 넣은 관측과 평가 관측 구분) |

### 20.7 WRF 자료 정리

MCIP 4개 도메인 정상 종료를 확인한 뒤(2026-12-24) 지웠다. CMAQ는 MCIP 산출물만 쓰므로 wrfout이 더 필요 없고, 다시 필요하면 남긴 namelist·입력자료 기준으로 재생성한다.

| 구분 | 파일 |
|---|---|
| 지움 | `wrfout_d0*`, 앞선 `wrfrst_*`, `wrfinput`·`wrfbdy`·`wrffdda`·`wrflowinp`, `overlap_run1/`, `met_em`·`metoa_em` |
| 남김 | `wrfrst_d0?_2026-01-31_00:00:00` (161 / 53 / 39 / 31 MB; 2월 CASE를 이어서 시작할지 정할 때까지), `namelist.input`·`namelist.input.run1`, rsl 로그, OBSGRID `wrfsfdda`·`namelist.oa`·로그 |

---

<a id="wrf-mcip-link"></a>

## 21. MCIP 연계 및 자료 관리

- 너징(OBSGRID)에 넣은 관측과 기상 성능 평가용 관측(기상청 ASOS)을 구분한다. 넣은 관측으로 다시 평가하면 독립 평가가 아니다.
- 기상청 ASOS·AWS 상세 관측을 OBSGRID에 넣는 것은 개선 과제로 둔다(little_r 변환 프로그램 필요).
- 202601 WRF 결과(`wrfout`)는 **MCIP 4개 도메인 정상 종료를 확인한 뒤 정리했다**(2026-12-24 결정·실행, §20.7). 다음 CASE에서는 MCIP 출력 상세 QA, 재생성 가능성 및 평가자료 보존 여부를 먼저 확인한 뒤 정리한다. 디스크(499 GB)에 대용량 wrfout과 MCIP(약 130 GB)를 계속 함께 둘 수 없고, CMAQ는 MCIP만 쓰기 때문이다. 다시 필요하면 남긴 namelist·입력으로 재생성한다. 기상 성능평가는 MCIP 산출물(METCRO2D 등)과 ASOS로 한다. `namelist`·`rsl` 로그는 보존한다.

- **MCIP 실행 (2026-12-24 완료):** wrfout 전체 기간을 **한 세트로** 만들었다. stamp `2025122001`(2025-12-20 01 UTC부터 1시간 간격 1050개, `SDATE 2025354`, `STIME 010000`), 도메인마다 9개 파일, 4개 도메인 `NORMAL TERMINATION`(약 45분). MCIP 로그에서 PX 지표모델 인식(`LAI_PX`·`WSAT_PX` 등) 확인. 실행 스크립트 `CMAQv5.5/PREP/mcip/scripts/run_mcip_busan.csh`(도메인·시작·종료를 인자로 받아 필요한 wrfout만 고름)의 기록은 [MCIP §10.9](../mcip/MCIP_Installation_Guide.md#px-mcip-case)에 반영했다. 최신 [스크립트 원문](../mcip/files/202601/run_mcip_busan.csh)과 실제 명령은 MCIP §10.9에 반영했다.
- **CCTM 시작 시각 (2026-12-30 확정):** CCTM 시작 2025-12-20 01 UTC(첫날 23시간), 이후 00 UTC부터 24시간, 계획 종료 경계 2026-02-01 00 UTC(43일자, 1031시간). SMOKE·CAMS·27KM BCON 입력 준비는 44일(2025-12-20~2026-02-01); 평가기간은 KST 2026-01-01 00~02-01 00(종료 경계 미포함). 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. [CMAQ §12](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#px-202601).
- 표준 후속 단계는 [MCIP §10.9](../mcip/MCIP_Installation_Guide.md#px-mcip-case) → 기상 의존 배출량 검토 → [CMAQ 5.5 표준 CASE](../cmaq/02_Busan_CMAQ_Case_Run_Guide.md#standard-cmaq-case) (`PX_VERSION Y`, `NOAH_VERSION N`, `CTM_WB_DUST Y` 목표)이다. MCIP 정상 종료와 CCTM 입력 상세 QA를 구분하며, 날림먼지 실행·배출량·황사일 재현성 검증 전에는 PX CCTM 완료로 표기하지 않는다.
- met_em 및 metoa_em은 WRF 정상 완료와 입력 검증, 재실행 필요 여부 확인 전에는 삭제하지 않는다(202601은 MCIP 완료 뒤 삭제). 월별 CASE의 실제 namelist, md5, 자료 기간, 정상 종료 로그를 보존한다.

---

## 22. 검토 근거 및 관련 문서

- [CMAQ 5.5 WRF-CMAQ 호환 WRF 버전](https://github.com/USEPA/CMAQ/blob/main/DOCS/Users_Guide/CMAQ_UG_ch13_WRF-CMAQ.md)
- [WRF v4.5.1 릴리스](https://github.com/wrf-model/WRF/releases/tag/v4.5.1)
- [WPS v4.5 소스](https://github.com/wrf-model/WPS/tree/v4.5)
- [WRF User's Guide: Compiling](https://www2.mmm.ucar.edu/wrf/users/wrf_users_guide/build/html/compiling.html)
- [WRF online compilation tutorial](https://www2.mmm.ucar.edu/wrf/OnLineTutorial/compilation_tutorial.php)
- WRF 4.5.1 `configure` 스크립트(컴파일러 64-bit 테스트, `HDF5_PATH` 처리, rpc/netCDF4 테스트) 및 `Makefile`의 `nc4_test`/`rpc_test` 대상
- WPS 4.5 `configure`, `arch/Config.pl`(선택 목록 출력), `geogrid/src/Makefile`(`$(MPI_LIB)` 사용)
- [MCIP 구축·원본 CASE 변환 기록](../mcip/MCIP_Installation_Guide.md)
- [구축 기본계획 및 Phase 현황](../planning/00_CMAQ_Project_Master_Plan.md)
- [공통 라이브러리 구축 기록](../libraries/Common_Libraries_Installation_Guide.md)
- [GNU Compiler 및 OpenMPI 설치 가이드](../compiler/GNU_Compiler_OpenMPI_Installation_Guide.md)



- [§12 OBSGRID 설치 가이드](#obsgrid-install)
- [부록 B 기존 Noah 시험](#legacy-noah-case) — 기존 설정(Noah, 4도메인 FDDA) 원문
- [WRF/WPS CASE 반복 실행](../operations/WRF_WPS_CASE_RUN.md)
- [CMAQ 01 §9 CAMS 경계조건](../cmaq/01_CCTM_Installation_Guide.md#cams-tools)
- EPA CMAQ Release Notes, Wind-Blown Dust Emissions (CMAQ 5.4): https://github.com/USEPA/CMAQ/wiki/CMAQ-Release-Notes:-Emissions-Updates:-Wind-Blown-Dust-Emissions
- CMAS Forum, Dust emission in CMAQv5.4 (PX/Noah 토양층 차이): https://forum.cmascenter.org/t/dust-emission-in-cmaqv5-4/3943
- NSF NCAR GDEX 전환 공지: https://gdex.ucar.edu/news/rda-gdex-relaunch/
- Dong et al. (2016), ACP 16, 8157 — 동아시아 CMAQ 먼지 모듈 개선
- Kong et al. (2024), ACP 24, 1041–1058 / Kong et al. (2025), ACP 25, 7245–7268 — 동아시아 먼지 배출 보정·건성침착

---

## 부록 A. 구축 중 발생한 문제 기록

이 문서의 절차는 아래 문제들을 해결한 결과다. 같은 증상을 만났을 때 원인을 찾는 용도로 남긴다.

| 번호 | 단계 | 증상 | 원인 | 예방 조치 |
|---|---|---|---|---|
| A1 | 사전 점검 | `nc-config: command not found` | netCDF C/Fortran 분리 설치, `bin`이 `PATH`에 없음 | 7장 |
| A2 | WRF configure | `One of compilers testing failed!` | 한국어 로케일에서 `type` 출력 파싱 실패 | 4.1 `LC_ALL=C` |
| A3 | WRF configure | netCDF4 테스트 실패, `configure.wrf` 삭제 | `DEP_LIB_PATH`에 HDF5 `lib` 경로 누락 | 7.5 `HDF5_PATH` |
| A4 | WRF configure | `mpicc: command not found` (`tools/nc4_test.log`) | OpenMPI module이 `.bashrc`에 미등록 | 6장 |
| A5 | WRF configure | `rpc/types.h` 경고 | Rocky 9에 Sun RPC 헤더 없음 | 10.3 `landread.c` 교체 |
| A6 | WRF compile | `/bin/csh: 잘못된 인터프리터` | csh 미설치 | 5장 `tcsh` |
| A7 | WPS configure | 선택 목록이 표시되지 않음 | perl 출력이 파이프(`tee`)에서 버퍼링됨 | 11.3 `tee` 미사용 |
| A8 | WPS compile | geogrid/metgrid `Is a directory` 링크 오류 | OpenMPI module의 `MPI_LIB` 환경변수가 Makefile에 유입 | 11.5 `MPI_LIB=` |

진단에 사용한 명령:

```bash
# A2: 컴파일러 자체는 정상인지, 로케일이 원인인지 확인
sh -c 'type gcc'
LC_ALL=C sh -c 'type gcc'

# A3, A4: netCDF4 테스트 실패 원인 (실패 시 로그가 남음)
cat /home/woogon/CMAQ_MODEL/WRFV4.5.1/tools/nc4_test.log

# A5: rpc 테스트 직접 재현
cd /home/woogon/CMAQ_MODEL/WRFV4.5.1
gcc -DUSE_TIRPC -o /tmp/rpc_test.exe tools/rpc_test.c

# A8: 링크 실패 위치 확인
grep -n -B2 "Is a directory" /home/woogon/CMAQ_MODEL/WPS-4.5/log.compile
```

구축 경위:

- 처음에는 WRF를 `src/WRFV4.5.1`에 풀어 진행했으나, 기본계획의 디렉터리 구조와 맞지 않아 삭제하고 프로젝트 루트에서 다시 진행했다.
- A2의 원인을 처음에는 `file` 명령 누락으로 추정했으나, `file`은 이미 설치되어 있었다.
- A3 대응으로 처음에는 `configure.wrf`의 `DEP_LIB_PATH`를 `sed`로 직접 수정했다. 그러나 configure 내부의 netCDF4 테스트는 통과하지 못하고 configure를 다시 실행할 때마다 수정이 사라지므로, `HDF5_PATH` 방식으로 대체했다.
- A5 대응으로 `libtirpc-devel`을 설치했으나 해결되지 않아 `landread.c` 교체로 처리했다. 설치한 패키지는 그대로 두었다.

<a id="obsgrid-troubleshooting"></a>

### A.2 OBSGRID 구축 중 발생한 문제 기록

| 순서 | 증상 | 원인 | 해결 |
|---|---|---|---|
| 1 | configure 번호에 `0`을 넣자 화면이 멈춤 | 목록에 없는 번호는 다시 입력을 기다림 | gfortran은 `2`번 |
| 2 | 모든 Fortran 소스에서 `Error: Invalid character in name at (1)`, `Missing '(' in IF-expression` | `cpp -C`가 결과 파일 맨 앞에 `/* Copyright (C) 1991-2021 Free Software Foundation ...` 주석을 넣음 | `CPP`에서 `-C` 제거 (§12.6) |
| 3 | `Error: Rank mismatch between actual argument ...` 23건, `obsgrid.exe` 생성 안 됨 | gfortran 10 이상의 엄격한 인자 형태 검사 | `-fallow-argument-mismatch` 추가 (§12.6) |
| 4 | `cannot find -lncarg` | NCAR Graphics 미설치 | 그림 도구만 실패, `obsgrid.exe`와 무관하므로 무시 |
| 5 | `window_obs.exe`가 미국 범위만 남김 | 범위가 소스에 고정 | 위경도 수정 (§13) |

---

### A.3 기존 Noah 시험의 WRF runtime data 누락 오류

### 확인된 원인

TEST_20260901 계열 CASE에서 `real.exe` 성공 후 `wrf.exe`를 CASE/WRF에서 절대경로로 실행했을 때 runtime data 누락 오류가 발생했다. 실행파일을 절대경로로 호출해도 WRF는 일부 물리과정 자료를 현재 작업 디렉터리에서 찾는다.

실제 확인 순서는 다음과 같다.

1. `CAMtr_volume_mixing_ratio`가 없을 때 GHG 관련 오류 발생
2. 해당 파일을 링크한 뒤 `LANDUSE.TBL` open failure 발생

따라서 재현 가능한 표준 실행에서는 `WRFV4.5.1/run/` 전체를 링크하지 않고, 현재 물리설정에서 사용하는 기본 runtime 파일 7개를 CASE/WRF에 심볼릭 링크한다.

```text
LANDUSE.TBL
VEGPARM.TBL
SOILPARM.TBL
GENPARM.TBL
RRTM_DATA
RRTM_DATA_DBL
CAMtr_volume_mixing_ratio
```

### 해결 및 확인

링크 생성은 부록 B §14.5.1을 따른다. 이후 부록 B §14.6의 `mpirun -np 4` 실행을 수행한다. 링크가 보이더라도 대상 파일이 실제로 존재하는지 확인하려면 필요 시 다음을 사용한다.

```bash
for f in LANDUSE.TBL VEGPARM.TBL SOILPARM.TBL GENPARM.TBL \
         RRTM_DATA RRTM_DATA_DBL CAMtr_volume_mixing_ratio; do
    test -s "$f" || echo "STOP: missing or broken link: $f"
done
```

`STOP` 메시지가 있으면 `wrf.exe`를 실행하지 않는다. 진행과 종료는 `rsl.error.*` / `rsl.out.*`에서 확인한다.

`ghg_input`을 `namelist.input`에 추가하는 방법은 이 오류의 해결책이 아니다. 잘못 추가한 항목이 있으면 제거하고 검증된 namelist 설정을 유지한다.

### 운영 원칙

- CASE 폴더에 WRF `run/` 전체를 복사하지 않는다.
- CASE 폴더에 WRF `run/` 전체를 심볼릭 링크하지 않는다.
- 현재 물리설정에 필요한 기본 runtime 파일만 링크한다.
- 물리옵션을 바꾸면 추가 runtime 자료가 필요한지 다시 확인한다.

<a id="px-run-troubleshooting"></a>

### A.4 PX 표준 CASE(202601) 실행 중 발생한 문제 기록

| 순서 | 단계 | 증상 | 원인 | 해결 |
|---|---|---|---|---|
| 1 | real.exe | namelist 읽기 오류로 시작 직후 종료 (`pxlsm_soil_nudge` 부근) | `pxlsm_soil_nudge`를 `&physics`에 넣음. WRF Registry상 `&fdda` 항목 | `&fdda`로 옮김. 이후 namelist 139개 항목을 Registry와 대조해 위치 확인 |
| 2 | wrf.exe 시작 | `Error in rinblw` | 지표 분석 너징·PX 토양 조정에 쓰는 관측 신뢰 반경 `rinblw` 미지정 | `&fdda`에 `rinblw = 250., 250., 250., 250.` 추가 |
| 3 | wrf.exe 실행 중 | 2026-12-18 19:55 모델 2025-12-28 20:47에서 `ucx send failed: Connection reset`로 중단 | 서버가 무선랜만 쓰는데 무선 모뎀이 꺼짐. 옵션 없는 `mpirun`이 UCX(네트워크 장치 사용)를 고름 | 2025-12-26 restart 파일로 재시작, `mpirun --mca pml ob1 --mca btl self,vader -np 4`와 `nohup` 사용 (§20.1, §20.4) |
| 4 | restart 뒤 wrfout | 26~28일 wrfout이 두 벌(첫 실행 `_00:00:00`, 재시작 `_01:00:00`) | restart 실행은 시작 시각 출력을 쓰지 않아 파일 이름이 1시간 밀림 | 첫 실행 26~28일 파일 제외, 26일 00시 한 시각만 따로 보존, 1051개 시각 연속 확인 (§20.5) |

---

<a id="legacy-noah-case"></a>
<a id="14-자료-준비-및-사례-실행-busan--test_20260901"></a>

## 부록 B. 기존 Noah 기반 시험 사례 (TEST_20260901)

> 아래 §14.x 표기는 과거 문서의 절 번호를 그대로 보존한 것이다. 본문 §14와 구분하며, 신규 CASE에는 본문 §15~21을 적용한다.

### 14.0. 다음 실행 때 따라 할 순서

이 장의 명령은 **Linux Bash 터미널**에서 위에서 아래로 실행한다. 설치를 다시 하는 절차가 아니라 이미 구축한 WRF/WPS로 다음 CASE를 실행하는 절차다.

`TEST_20260901`은 MCIP 정상 변환에 사용한 성공 사례이므로 입력·출력을 보존한다. 아래 명령은 완료된 반복 검증에서 사용한 `TEST_20260901_REPEAT` 경로를 기록한 것이다. 재실행 시에는 새 CASE 이름을 정해 모든 경로를 함께 변경하고 기존 REPEAT 입력·출력을 보존한다. 다른 사례명으로 실행하려면 아래 모든 `TEST_20260901_REPEAT` 경로를 원하는 이름으로 함께 바꾼다. 실행파일은 계속 설치 폴더의 **절대경로**로 직접 호출한다.

| 순서 | 작업 | 명령 위치 |
|---|---|---|
| 1 | 환경 불러오기·폴더 생성 | §14.3 |
| 2 | 성공한 namelist 보존·전체 파일 생성·기간 변경 | §14.3.1~14.3.3 |
| 3 | 지형자료·FNL 준비 | §14.3.4 |
| 4 | WPS 테이블 링크 및 geogrid 실행 | §14.4.1 |
| 5 | FNL 링크 및 ungrib 실행 | §14.4.2 |
| 6 | metgrid 실행·34층 확인 | §14.4.3 |
| 7 | WRF 입력 링크·runtime data 준비 | §14.5.1 |
| 8 | real.exe 실행·9개 산출물 확인 | §14.5.2 |
| 9 | wrf.exe 4코어 실행 | §14.6 |
| 10 | 다른 터미널에서 진행·결과 확인 | §14.6 |

각 프로그램의 성공 메시지와 산출물을 확인한 뒤 다음 단계로 간다. **모든 프로그램을 한 번에 붙여넣어 연속 실행하지 않는다.**

### 14.1. 범위와 확인된 상태

2026-10-08 사용자 제공 실제 실행 기록 기준이다. 설치·컴파일은 이 문서 §4~12, 경로는 §2와 기본계획 §4.2를 따른다.

현재 CASE의 결과 위치는 `/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WRF/wrfout_d0*`이다. 사용자 확인을 기준으로 기록했으며 이 작업에서 서버 파일이나 계산을 직접 검사·재실행하지 않았다.

WRF 반복 검증 CASE `TEST_20260901_REPEAT`는 WPS·real.exe·WRF 정상 종료와 d01~d04 최종시각 확인까지 완료로 기록되었다(§14.6.1). 원본 `TEST_20260901`의 MCIP 정상 변환은 별도 [MCIP 가이드](../mcip/MCIP_Installation_Guide.md)에 기록한다. 이 기록 당시 CMAQ CCTM은 미완료였으나 이후 2026-12-10~11 신규 시스템 Noah 시험이 완료되었다.

### 14.2. 그대로 유지할 설정과 사례별 변경값

| 구분 | 현재 기준 | 변경 시 확인 |
|---|---|---|
| 모델/병렬 실행 | WRF 4.5.1 dmpar, WPS 4.5 serial, WRF 4코어 | 동일 compiler/MPI/library 환경 |
| 도메인 | d01~d04, max_dom=4 | WPS/WRF 격자·투영·nest 관계 일치 |
| 신규 지형 생성 | MODIS 21 category | geo_em의 MMINLU=MODIFIED_IGBP_MODIS_NOAH, NUM_LAND_CAT=21; WRF num_land_cat=21 |
| 기상 입력 | FNL ds083.2, 1도 GRIB2, 6시간 | 다른 제품을 사용할 때 Vtable·간격·층수 재검증 |
| 입력자료 시간 간격 | interval_seconds=21600 | WPS/WRF 동일; time_step과 다른 값 |
| 입력자료 연직층 | num_metgrid_levels=34 | met_em header 기준; WRF e_vert와 다른 값 |
| 물리·FDDA | 성공한 CASE namelist.input 유지; d01~d04 wrffdda 생성 구성 | 옵션·계수·시간창을 일괄 변경하지 않음 |
| 모의 기간/출력 주기 | 사례별 변경 | start/end, run_*, history_interval, FDDA 시간창 및 자료 범위 정합 |
| 사례 폴더 | TEST_20260901 | 폴더명에서 실제 모의 시작·종료를 추정하지 않음 |

2026-10-08 사용자가 제공한 namelist.wps와 namelist.input 원문을 확인했다. §14.3.2에 전체 입력파일을 생성하는 명령을 담았다. 같은 사례를 재현할 때는 아래 값을 유지하며, 다른 기간·경로로 실행할 때는 날짜와 출력 경로를 함께 바꾼다.


제공 원문으로 확인한 고정 설정: d01~d04는 27/9/3/1 km, e_we=177/82/88/85, e_sn=131/97/88/76, e_vert=35, time_step=90초이다. 물리옵션은 mp=6, 장파=1, 단파=2, 지면층=1, 지면모델=2, PBL=1, 적운=1(네 도메인 모두)이다. FDDA는 네 도메인 grid_fdda=1, 360분 간격, guv/gt/gq=0.0003이며 원문 그대로 보존했다. 이는 현재 사례 설정 기록이며 다른 연구 사례에 자동 적용하는 권장값을 뜻하지 않는다.

WPS geog_data_res는 원문 10m/30s/3s/3s이다. 토지이용이 MODIS 21 category인지 실제 geo_em의 MMINLU와 NUM_LAND_CAT로 확인한다. 이 문자열만으로 MODIS 사용을 단정하지 않는다. GEOGRID.TBL이 선택하는 자료와 설치된 지형자료가 맞아야 한다.

날짜는 모두 UTC 모델 시각이다. 제공된 원본의 기간은 2026-08-31 00 UTC ~ 2026-09-02 00 UTC(48시간)이다. 이 값은 TEST_20260901의 사례값이며 다른 사례에서는 변경한다. 네 도메인의 start/end를 일치시키고 run_*와 FDDA 종료 시간, 입력자료 마지막 시각을 함께 조정한다. domain/physics/FDDA의 현재 공간·물리 설정과 날짜 변경을 구분한다.

### 14.3. 새 시스템에서 자료·CASE 준비

먼저 설치 가이드의 환경 등록을 적용하고 확인한다.

```bash
source ~/.bashrc
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
which mpirun
mpirun --version
ldd /home/woogon/CMAQ_MODEL/WRFV4.5.1/main/wrf.exe
ldd /home/woogon/CMAQ_MODEL/WPS-4.5/geogrid/src/geogrid.exe
ldd /home/woogon/CMAQ_MODEL/WPS-4.5/ungrib/src/ungrib.exe
ldd /home/woogon/CMAQ_MODEL/WPS-4.5/metgrid/src/metgrid.exe
mkdir -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/{WPS,WRF,MCIP,EMIS,CMAQ,POST,LOG}
mkdir -p /home/woogon/CMAQ_MODEL/DATA/WPS_GEOG
mkdir -p /home/woogon/CMAQ_MODEL/DATA/MET/FNL
```

ldd에 `not found`가 있으면 먼저 공통 라이브러리 환경을 복구한다.

#### 14.3.1. 성공한 입력파일을 먼저 보존한다

현재 성공한 입력파일은 아래 두 경로에 있다. 이 파일들은 새 namelist를 만드는 기준이다. 설치 폴더의 기본 namelist 예제를 복사하면 현재 도메인·물리·FDDA 설정이 사라질 수 있으므로 사용하지 않는다.

```bash
ls -lh /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WPS/namelist.wps
ls -lh /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WRF/namelist.input
input_archive=/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/LOG/inputs_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$input_archive"
cp -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WPS/namelist.wps "$input_archive"/
cp -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WRF/namelist.input "$input_archive"/
```

ls에서 파일이 없으면 진행하지 않는다. 아래 준비는 새 실행 폴더에서만 한다.

#### 14.3.2. WPS와 WRF 전체 입력파일을 생성한다

아래는 사용자가 제공한 원본 전체를 사용한다. 새 실행 폴더 `TEST_20260901_REPEAT`에 맞춰 WPS의 지형·기상 출력 경로 두 곳만 바꿨다. 원본은 geogrid 결과를 TEST_20260901/WPS, metgrid 결과를 TEST_20260901/WRF에 출력한다. **새 CASE에서는 이 두 경로를 반드시 함께 변경한다.**

폴더를 생성한 뒤 기존 입력·출력이 없는 새 CASE인지 확인한다.

```bash
mkdir -p /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/{WPS,WRF,MCIP,EMIS,CMAQ,POST,LOG}
ls -la /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS
ls -la /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF
```

이미 입력이나 결과가 있으면 새 CASE 이름을 사용한다. 아래 `cat` 명령은 대상 namelist를 덮어쓴다. 새 폴더에서 각 블록을 첫 줄부터 마지막 EOF까지 한 번에 붙여넣는다.

**WPS namelist.wps 생성:**

```bash
cat > /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps <<'EOF'
&share
 wrf_core = 'ARW',
 max_dom = 4,

 start_date = '2026-08-31_00:00:00',
              '2026-08-31_00:00:00',
              '2026-08-31_00:00:00',
              '2026-08-31_00:00:00',

 end_date   = '2026-09-02_00:00:00',
              '2026-09-02_00:00:00',
              '2026-09-02_00:00:00',
              '2026-09-02_00:00:00',

 interval_seconds = 21600,

 io_form_geogrid = 2,
 opt_output_from_geogrid_path =
 '/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/',

 debug_level = 0
/

&geogrid
 parent_id         =   0,   1,   2,   3,
 parent_grid_ratio =   1,   3,   3,   3,
 i_parent_start    =   1,  80,  39,  44,
 j_parent_start    =   1,  42,  27,  28,

 e_we              = 177,  82,  88,  85,
 e_sn              = 131,  97,  88,  76,

 geog_data_res     = '10m','30s','3s','3s',

 dx = 27000,
 dy = 27000,

 map_proj = 'lambert',

 ref_lat   = 38.00,
 ref_lon   = 126.00,

 truelat1  = 30.0,
 truelat2  = 60.0,

 stand_lon = 126.00,

 geog_data_path =
 '/home/woogon/CMAQ_MODEL/DATA/WPS_GEOG'

 opt_geogrid_tbl_path = 
 '/home/woogon/CMAQ_MODEL/WPS-4.5/geogrid/'
/

&ungrib
 out_format = 'WPS',
 prefix = 'FNL',
 pmin = 100
/

&metgrid
 fg_name = 'FNL',
 io_form_metgrid = 2,

 opt_output_from_metgrid_path =
 '/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/',

 opt_metgrid_tbl_path =
 '/home/woogon/CMAQ_MODEL/WPS-4.5/metgrid/'
/

&mod_levs
 press_pa = 201300, 200100, 100000,
             95000,  90000,
             85000,  80000,
             75000,  70000,
             65000,  60000,
             55000,  50000,
             45000,  40000,
             35000,  30000,
             25000,  20000,
             15000,  10000,
              5000,   1000
/
EOF
```

**WRF namelist.input 생성:**

```bash
cat > /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input <<'EOF'
&time_control
 run_days                            = 2,
 run_hours                           = 0,
 run_minutes                         = 0,
 run_seconds                         = 0,

 start_year                          = 2026, 2026, 2026, 2026,
 start_month                         = 08,   08,   08,   08,
 start_day                           = 31,   31,   31,   31,
 start_hour                          = 00,   00,   00,   00,
 start_minute                        = 00,   00,   00,   00,
 start_second                        = 00,   00,   00,   00,

 end_year                            = 2026, 2026, 2026, 2026,
 end_month                           = 09,   09,   09,   09,
 end_day                             = 02,   02,   02,   02,
 end_hour                            = 00,   00,   00,   00,
 end_minute                          = 00,   00,   00,   00,
 end_second                          = 00,   00,   00,   00,

 interval_seconds                    = 21600,
 input_from_file                     = .true., .true., .true., .true.,
 history_interval                    = 60, 60, 60, 60,
 frames_per_outfile                  = 24, 24, 24, 24,

 restart                             = .false.,
 restart_interval                    = 100000,

 io_form_history                     = 2,
 io_form_restart                     = 2,
 io_form_input                       = 2,
 io_form_boundary                    = 2,
 io_form_auxinput2                   = 2,
 debug_level                         = 0,
/

&domains
 time_step                           = 90,
 time_step_fract_num                 = 0,
 time_step_fract_den                 = 1,

 max_dom                             = 4,

 s_we                                = 1, 1, 1, 1,
 s_sn                                = 1, 1, 1, 1,
 e_we                                = 177, 82, 88, 85,
 e_sn                                = 131, 97, 88, 76,

 s_vert                              = 1, 1, 1, 1,
 e_vert                              = 35, 35, 35, 35,
 num_metgrid_levels                  = 34,

 dx                                  = 27000, 9000, 3000, 1000,
 dy                                  = 27000, 9000, 3000, 1000,

 grid_id                             = 1, 2, 3, 4,
 parent_id                           = 0, 1, 2, 3,
 i_parent_start                      = 1, 80, 39, 44,
 j_parent_start                      = 1, 42, 27, 28,
 parent_grid_ratio                   = 1, 3, 3, 3,
 parent_time_step_ratio              = 1, 3, 3, 3,

 feedback                            = 1,
 smooth_option                       = 0,

 p_top_requested                     = 10000,
 interp_type                         = 1,
 lowest_lev_from_sfc                 = .false.,
 lagrange_order                      = 1,
 force_sfc_in_vinterp                = 1,
 zap_close_levels                    = 500,
 sfcp_to_sfcp                        = .false.,
 adjust_heights                      = .true.,

 eta_levels                          = 1.000, 0.996, 0.990, 0.985, 0.980, 0.970,
                                       0.960, 0.950, 0.940, 0.930, 0.920, 0.910,
                                       0.900, 0.880, 0.860, 0.840, 0.820, 0.800,
                                       0.770, 0.740, 0.700, 0.650, 0.600, 0.550,
                                       0.500, 0.450, 0.400, 0.350, 0.300, 0.250,
                                       0.200, 0.150, 0.121, 0.050, 0.000,
/

&dfi_control
 dfi_opt                             = 0,
/

&physics
 mp_physics                          = 6, 6, 6, 6,
 ra_lw_physics                       = 1, 1, 1, 1,
 ra_sw_physics                       = 2, 2, 2, 2,
 radt                                = 27, 9, 3, 1,

 sf_sfclay_physics                   = 1, 1, 1, 1,
 sf_surface_physics                  = 2, 2, 2, 2,
 bl_pbl_physics                      = 1, 1, 1, 1,
 bldt                                = 0, 0, 0, 0,

 cu_physics                          = 1, 1, 1, 1,
 cudt                                = 5, 5, 5, 5,

 isfflx                              = 1,
 ifsnow                              = 0,
 icloud                              = 1,
 surface_input_source                = 1,
 num_soil_layers                     = 4,
 pxlsm_smois_init                    = 1, 1, 1, 1,

 mp_zero_out                         = 2,
 mp_zero_out_thresh                  = 1.e-8,

 maxiens                             = 1,
 maxens                              = 3,
 maxens2                             = 3,
 maxens3                             = 16,
 ensdim                              = 144,

 num_land_cat                        = 21,
/

&fdda
 grid_fdda                           = 1, 1, 1, 1,
 gfdda_inname                        = "wrffdda_d<domain>",
 gfdda_interval_m                    = 360, 360, 360, 360,
 gfdda_end_h                         = 999, 999, 999, 999,
 io_form_gfdda                       = 2,

 fgdt                                = 0, 0, 0, 0,

 if_no_pbl_nudging_uv                = 1, 0, 0, 0,
 if_no_pbl_nudging_t                 = 1, 0, 0, 0,
 if_no_pbl_nudging_q                 = 1, 0, 0, 0,

 if_zfac_uv                          = 0, 0, 0, 0,
 k_zfac_uv                           = 10, 10, 10, 10,
 if_zfac_t                           = 0, 0, 0, 0,
 k_zfac_t                            = 10, 10, 10, 10,
 if_zfac_q                           = 0, 0, 0, 0,
 k_zfac_q                            = 10, 10, 10, 10,

 guv                                 = 0.0003, 0.0003, 0.0003, 0.0003,
 gt                                  = 0.0003, 0.0003, 0.0003, 0.0003,
 gq                                  = 0.0003, 0.0003, 0.0003, 0.0003,

 if_ramping                          = 0,
 dtramp_min                          = 60.0,
/

&dynamics
 w_damping                           = 0,
 diff_opt                            = 1,
 km_opt                              = 4,
 diff_6th_opt                        = 0,
 diff_6th_factor                     = 0.12,
 base_temp                           = 288.,
 damp_opt                            = 1,

 zdamp                               = 5000., 5000., 5000., 5000.,
 dampcoef                            = 0.01, 0.01, 0.01, 0.01,
 khdif                               = 0, 0, 0, 0,
 kvdif                               = 0, 0, 0, 0,

 non_hydrostatic                     = .true., .true., .true., .true.,
 moist_adv_opt                       = 1, 1, 1, 1,
 scalar_adv_opt                      = 1, 1, 1, 1,
/

&bdy_control
 spec_bdy_width                      = 5,
 spec_zone                           = 1,
 relax_zone                          = 4,
 specified                           = .true., .false., .false., .false.,
 nested                              = .false., .true., .true., .true.,
/

&grib2
/

&namelist_quilt
 nio_tasks_per_group                 = 0,
 nio_groups                          = 1,
/
EOF
```

생성한 파일을 확인한다.

```bash
ls -lh /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps
ls -lh /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input
cat /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps
cat /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input
```

#### 14.3.3. 기간을 바꿀 때 입력파일을 편집하고 확인한다

기간이 같으면 날짜를 바꾸지 않는다. 기간을 바꿀 때만 새 CASE의 두 입력파일을 편집한다.

```bash
vi /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps
vi /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input
```

vi에서는 `i`로 수정하고 Esc → `:wq` → Enter로 저장한다. 아래는 **수정 위치를 보여주는 조각**이며 전체 namelist를 덮어쓰는 입력파일이 아니다. 시작/종료 시각은 예시이다.

WPS의 기존 `&share` section에서 네 도메인의 날짜를 같은 기간으로 맞춘다.

```fortran
 max_dom = 4,
 start_date = '2026-08-31_00:00:00', '2026-08-31_00:00:00', '2026-08-31_00:00:00', '2026-08-31_00:00:00',
 end_date   = '2026-09-02_00:00:00', '2026-09-02_00:00:00', '2026-09-02_00:00:00', '2026-09-02_00:00:00',
 interval_seconds = 21600,
```

WRF의 기존 `&time_control` section은 같은 UTC 기간으로 맞춘다. 아래 run_days=2는 위 48시간 예시 기간에만 해당한다.

```fortran
 run_days = 2,
 run_hours = 0,
 run_minutes = 0,
 run_seconds = 0,
 start_year   = 2026, 2026, 2026, 2026,
 start_month  = 08, 08, 08, 08,
 start_day    = 31, 31, 31, 31,
 start_hour   = 00, 00, 00, 00,
 start_minute = 00, 00, 00, 00,
 start_second = 00, 00, 00, 00,
 end_year     = 2026, 2026, 2026, 2026,
 end_month    = 09, 09, 09, 09,
 end_day      = 02, 02, 02, 02,
 end_hour     = 00, 00, 00, 00,
 end_minute   = 00, 00, 00, 00,
 end_second   = 00, 00, 00, 00,
 interval_seconds = 21600,
```

원본 `gfdda_end_h=999`는 48시간 모의 전체를 포함하도록 종료 상한을 둔 값이며 원문대로 유지했다. 기간이 변경되면 기존 `&fdda`의 시간창이 모의 기간을 포함하는지 검토한다. FDDA 방식·도메인별 적용·계수는 성공한 설정을 유지한다. `&domains`의 `num_metgrid_levels=34`와 `&physics`의 `num_land_cat=21`을 확인하되 격자·물리 설정은 임의로 바꾸지 않는다.

```bash
grep -nE 'max_dom|start_date|end_date|interval_seconds|geog_data_path|geog_data_res|prefix|fg_name' /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps
grep -nE 'run_days|run_hours|run_minutes|run_seconds|start_|end_|interval_seconds|max_dom|num_metgrid_levels|num_metgrid_soil_levels|num_land_cat|grid_fdda|gfdda' /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input
diff -u /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WPS/namelist.wps /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps
diff -u /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/WRF/namelist.input /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/namelist.input
```

원본 대비 WPS의 출력 경로 두 곳은 새 CASE 경로로 달라져야 한다. 같은 기간이면 WRF 파일은 원본과 같아야 하며, 기간 변경이면 의도한 날짜·실행기간·시간창만 바뀌었는지 확인한다.

#### 14.3.4. 정적 자료와 FNL 준비 (과거 절 번호)

다운로드 스크립트 전문과 공통 자료 준비는 본문 [§15.2](#fnl-download)로 이동했다. 과거 검증 CASE는 `download_fnl.sh 2026083100 2026090200`으로 9개 시각을 준비한다. 본문 1월 예시의 시작·종료 시각을 과거 CASE에 맞게 변경한다.



### 14.4. WPS: geogrid → ungrib → metgrid

§14.3.2에서 생성한 `namelist.wps`를 **해당 CASE의 `WPS/` 작업폴더에 둔다.** WPS 설치폴더에 두지 않는다. 예시는 `/home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS/namelist.wps`이다. 기간 변경 시 §14.3.3을 따른다.

`&share`에 `max_dom=4`, `interval_seconds=21600`, `&geogrid`에 `geog_data_path='/home/woogon/CMAQ_MODEL/DATA/WPS_GEOG'`, `&ungrib`에 `out_format='WPS'`, `prefix='FNL'`, `&metgrid`에 `fg_name='FNL'`을 설정한다. `io_form_geogrid=2`와 `io_form_metgrid=2`는 netCDF 출력 기준이다.

이 시험에서 사용한 실행 방식은 **절대경로 직접 실행 방식**이다. `namelist.wps`의 `opt_geogrid_tbl_path`와 `opt_metgrid_tbl_path`가 각각 WPS 설치폴더의 테이블 디렉터리를 직접 가리키므로, CASE 폴더 안에 `geogrid/`, `metgrid/`를 만들거나 `GEOGRID.TBL`, `METGRID.TBL` 심볼릭 링크를 만들지 않는다. `ungrib.exe`용 `Vtable`만 CASE/WPS에 `Vtable.GFS`를 링크한다. 도메인의 `parent_id`, `parent_grid_ratio`, `i/j_parent_start`, `e_we/e_sn`, `dx/dy` 및 투영은 검증된 값을 유지한다.

#### 14.4.1. CASE/WPS 준비와 geogrid.exe 실행

현재 작업 디렉터리가 입력·출력 위치를 결정한다. 먼저 CASE의 `WPS/`로 이동한 뒤, 설치폴더의 실행파일을 절대경로로 호출한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS

# CASE별 namelist.wps가 이 위치에 있어야 한다.
ls -l namelist.wps

# GEOGRID.TBL / METGRID.TBL은 namelist.wps의 opt_*_tbl_path로 직접 참조한다.
grep -E 'opt_geogrid_tbl_path|opt_metgrid_tbl_path' namelist.wps

# ungrib용 Vtable만 CASE/WPS에 링크한다.
ln -sfn /home/woogon/CMAQ_MODEL/WPS-4.5/ungrib/Variable_Tables/Vtable.GFS Vtable
ls -l Vtable

/home/woogon/CMAQ_MODEL/WPS-4.5/geogrid.exe
tail -30 geogrid.log
ls -lh geo_em.d0*.nc
ncdump -h geo_em.d01.nc | grep -E 'MMINLU|NUM_LAND_CAT'
```

geogrid 성공 메시지와 d01~d04 geo_em, MODIS 21 category를 확인한다. d02~d04 header도 동일하게 확인한다. 사용 자료나 도메인을 바꾸면 geogrid부터 재생성한다.

#### 14.4.2. FNL 링크와 ungrib.exe 실행

다음 명령의 날짜 패턴은 위 설명용 기간에 맞춘 예시이다. 실제 기간의 파일만 링크하고 다른 사례 GRIBFILE 링크가 섞이지 않은 새 실행 폴더를 사용한다. WPS 입력자료 목록이 파일로 출력되는지 확인한 뒤 ungrib을 시작한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS
/home/woogon/CMAQ_MODEL/WPS-4.5/link_grib.csh /home/woogon/CMAQ_MODEL/DATA/MET/FNL/2026/08/fnl_20260831_*.grib2 /home/woogon/CMAQ_MODEL/DATA/MET/FNL/2026/09/fnl_20260901_*.grib2 /home/woogon/CMAQ_MODEL/DATA/MET/FNL/2026/09/fnl_20260902_00_00.grib2
ls -l GRIBFILE.*
/home/woogon/CMAQ_MODEL/WPS-4.5/ungrib.exe
tail -30 ungrib.log
ls -lh FNL:*
```

ungrib 성공 메시지와 FNL:*의 시작·종료 시각 및 6시간 간격을 확인한다.

#### 14.4.3. metgrid.exe 실행

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WPS
/home/woogon/CMAQ_MODEL/WPS-4.5/metgrid.exe
tail -30 metgrid.log
ls -lh /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/met_em.d0*.nc
```

header는 아래처럼 실제 생성된 한 파일을 명시해 확인한다.

```bash
# 날짜는 예시이며 실제 생성된 파일명으로 변경한다.
ncdump -h /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/met_em.d01.2026-08-31_00:00:00.nc | grep -E 'num_metgrid_levels|num_st_layers'
```

ungrib/metgrid 각각 성공 메시지를 확인한 뒤 다음 단계로 진행한다. FNL:*가 6시간 간격으로 시작~종료 시각을 포함하는지, met_em이 네 도메인과 전체 입력 시각에 대해 생성됐는지 확인한다. 현재 met_em의 num_metgrid_levels는 34이며 namelist.input도 34로 맞춘다. 토양층수 num_metgrid_soil_levels는 실제 num_st_layers와 맞춘다. 34를 WRF 모델층 e_vert에 복사하지 않는다.

### 14.5. WRF runtime data와 real.exe

CASE/WRF에 검증된 namelist.input을 준비한다. &time_control의 start/end와 run_*는 WPS 기간과 일치시키고 `interval_seconds=21600`을 사용한다. &domains의 `max_dom=4`, `num_metgrid_levels=34`, &physics의 `num_land_cat=21` 및 현재 물리 설정을 확인한다. FDDA 원문 설정을 유지하고 시간창은 변경한 모의 기간과 맞춘다.

#### 14.5.1. met_em 입력 확인과 WRF runtime 기본 링크 준비

제공된 `namelist.wps`의 `opt_output_from_metgrid_path`가 CASE/WRF를 지정하므로 `met_em`은 이미 WRF 폴더에 있다. WPS 폴더에서 다시 링크하지 않는다. metgrid 출력 위치를 WPS로 바꾸는 다른 구성에서만 해당 출력 경로의 `met_em`을 WRF에 링크한다.

`WRFV4.5.1/run/` 전체를 CASE에 링크하지는 않는다. 대신 현재 물리설정에서 실제로 사용하는 기본 runtime 자료만 CASE/WRF에 심볼릭 링크한다. 이번 테스트에서 `CAMtr_volume_mixing_ratio` 누락 오류 뒤에 `LANDUSE.TBL` 누락 오류가 연속해서 확인되었으므로, 재현 가능한 표준 절차에서는 어제 사용한 기본 7개 파일을 모두 준비한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF

ls -lh namelist.input met_em.d0*.nc

WRFRUN=/home/woogon/CMAQ_MODEL/WRFV4.5.1/run

ln -sfn "$WRFRUN/LANDUSE.TBL" .
ln -sfn "$WRFRUN/VEGPARM.TBL" .
ln -sfn "$WRFRUN/SOILPARM.TBL" .
ln -sfn "$WRFRUN/GENPARM.TBL" .
ln -sfn "$WRFRUN/RRTM_DATA" .
ln -sfn "$WRFRUN/RRTM_DATA_DBL" .
ln -sfn "$WRFRUN/CAMtr_volume_mixing_ratio" .

ls -l LANDUSE.TBL VEGPARM.TBL SOILPARM.TBL GENPARM.TBL \
      RRTM_DATA RRTM_DATA_DBL CAMtr_volume_mixing_ratio
```

기본 runtime 링크 목록:

| 파일 | 역할 |
|---|---|
| `LANDUSE.TBL` | 토지이용 분류별 지표면 물리 파라미터 |
| `VEGPARM.TBL` | 식생 관련 지표면 파라미터 |
| `SOILPARM.TBL` | 토양 분류별 파라미터 |
| `GENPARM.TBL` | 지표면 일반 파라미터 |
| `RRTM_DATA` | RRTM 복사과정 자료 |
| `RRTM_DATA_DBL` | double precision RRTM 자료 |
| `CAMtr_volume_mixing_ratio` | 온실가스 혼합비 시계열 자료 |

이 작업은 파일 복사가 아니라 심볼릭 링크 생성이므로 실제 자료는 `/home/woogon/CMAQ_MODEL/WRFV4.5.1/run/`에 한 번만 존재한다. 물리옵션을 변경해 추가 runtime 자료가 필요하다는 오류가 발생하면 그 파일만 추가 검토한다.

#### 14.5.2. real.exe 실행

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64
mpirun -np 4 /home/woogon/CMAQ_MODEL/WRFV4.5.1/main/real.exe
grep "SUCCESS COMPLETE REAL" rsl.error.0000
ls -lh wrfinput_d01 wrfinput_d02 wrfinput_d03 wrfinput_d04 wrfbdy_d01 wrffdda_d01 wrffdda_d02 wrffdda_d03 wrffdda_d04
```

SUCCESS COMPLETE REAL과 모든 산출물을 확인한 뒤 진행한다. 현재 FDDA 사용 구성에서는 wrffdda_d01~d04가 필요하다. FDDA를 사용하지 않는 다른 사례에 이 산출물 요구를 그대로 적용하지 않는다.

### 14.6. WRF dmpar 4코어 실행과 확인

`real.exe` 로그를 보존한 뒤 `wrf.exe`를 시작한다. 기존 계산이 실행 중이면 아래 명령으로 재실행하지 않는다. 실패 실행의 wrfout/rsl은 별도 보관하고, 새 사례 폴더를 사용하는 것을 우선한다. 정상 출력 파일을 일괄 삭제하는 절차는 포함하지 않는다.

`wrf.exe` 실행 전에 §14.5.1의 runtime 기본 링크 7개가 준비되어 있어야 한다. `WRFV4.5.1/run/` 전체를 링크하지 않는다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF

# real.exe 로그 보존
real_log_archive=../LOG/real_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$real_log_archive"
cp -p rsl.error.* rsl.out.* "$real_log_archive"/

# runtime 기본 링크 확인
ls -l LANDUSE.TBL VEGPARM.TBL SOILPARM.TBL GENPARM.TBL \
      RRTM_DATA RRTM_DATA_DBL CAMtr_volume_mixing_ratio

# OpenMPI 환경
source /etc/profile.d/modules.sh
module load mpi/openmpi-x86_64

# 이전 rsl 로그를 새 실행과 구분하려면 필요 시 별도 보관 후 삭제
rm -f rsl.out.* rsl.error.*

# wrf.exe 실행: 별도 wrf.log는 만들지 않는다
mpirun -np 4 /home/woogon/CMAQ_MODEL/WRFV4.5.1/main/wrf.exe
```

`wrf.log`를 별도 생성하지 않는다. 로그는 CASE/WRF의 `rsl.error.*` / `rsl.out.*`를 사용한다. 실행 중 두 번째 터미널에서 확인한다.

```bash
tail -f /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/rsl.error.0000
```

tail 감시를 끝내는 Ctrl+C는 해당 감시 터미널에서만 누른다. 실제 모델 실행 터미널에서 누르면 계산을 중단할 수 있다. 커서 깜빡임만으로 정상 계산을 단정하지 않고 모델 시각이 증가하는지 확인한다.

```bash
grep "Timing for main" /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF/rsl.error.0000 | tail
```

모델 시간이 증가하면 계산 진행 중이다. 종료 후 확인:

```bash
cd /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901_REPEAT/WRF
grep "SUCCESS COMPLETE WRF" rsl.error.0000
tail -30 rsl.error.0000
grep -niE 'FATAL|segmentation|MPI_ABORT' rsl.error.* rsl.out.*
ls -lh wrfout_d0*
# 실제 생성된 파일 하나를 지정해 Times를 확인한다(아래 날짜는 예시).
ncdump -v Times wrfout_d01_2026-08-31_00:00:00 | tail -30
```

성공 메시지, d01~d04 출력 존재, 각 도메인의 마지막 Times가 요청한 종료 시각까지 도달했는지를 함께 확인한다. 출력이 여러 파일로 나뉘면 마지막 파일도 확인한다. 실행 시작 직후 wrfout이 존재하는 것만으로 완료 처리하지 않는다. 검증 완료 후 MCIP 입력으로 전달한다.

### 14.6.1. 이번 반복 검증 CASE의 완료 판정

`TEST_20260901_REPEAT`의 최종 `rsl.error.0000`에서 다음 종료 메시지를 확인했다.

```text
d01 2026-09-02_00:00:00 wrf: SUCCESS COMPLETE WRF
```

또한 d01~d04가 모두 요청 종료시각 `2026-09-02_00:00:00`까지 도달한 것을 확인했다. 따라서 이 CASE는 WRF 정상 완료로 판정하며, Phase 3 WRF/WPS 검증 완료 사례로 사용한다.

### 14.7. 재현에 필요한 보존 자료

CASE의 namelist.wps/namelist.input, FNL 파일 목록·기간, geo_em/met_em header, runtime 링크 목록, compiler/MPI/library 버전, rsl 로그와 성공 메시지를 보존한다. 두 namelist 원문은 §14.3.2에 반영했다. 사용자 제공 다운로드 스크립트 원문·생성·호출 명령은 본문 §15.2로 이동했다. 새 시스템에서는 정적 자료와 FNL 자료를 해당 절차로 준비한다.

절차와 Vtable의 공식 근거: [WRF Users Guide — WPS](https://www2.mmm.ucar.edu/wrf/users/wrf_users_guide/build/html/wps.html).

---
