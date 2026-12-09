# CMAQ 모델링 시스템 CCTM 구축 가이드 (설치·컴파일·벤치마크)

> **문서 순서:** 00 목차 → **01 설치(이 문서)** → 02 부산 CASE 실행. [CMAQ 문서 목차](00_README_First.md)를 확인하세요.
>
> **이 문서는 설치·컴파일 문서다.** 새 시스템에서 한 번, 또는 화학 메커니즘·소스·라이브러리를 바꿀 때만 따른다. 부산 CASE의 ICON·BCON 생성과 CCTM 실행은 02 문서에서 다룬다.

## 1. 목적

Rocky Linux 기반 CMAQ 통합 대기질 모델링 시스템의 Phase 6에서 CMAQ 5.5 CCTM을 GNU 컴파일러로 빌드하고, EPA 공식 벤치마크(2018-07-01~02, 12NE3)로 빌드를 검증한 절차를 다른 시스템에서 그대로 재현할 수 있도록 기록한다.

설치 순서:

```text
선행  MCIP 가이드 §5~6: CMAQ 소스·프로젝트 폴더(CMAQv5.5)·config_cmaq.csh
  ↓
3장  소스 버전 확인 (태그 CMAQv5.5.0.3_11Jul2025)
  ↓
4장  CCTM 빌드 (bldit_cctm.csh 기본 설정, gcc)
  ↓
5장  빌드 확인
  ↓
6장  벤치마크 실행 (EPA 입력 자료, 1회)
  ↓
7장  벤치마크 결과를 EPA gcc 참조 결과와 비교
```

현재 상태(2026-11-25 서버 확인): **CCTM `cb6r5_ae7_aq` + `m3dry` 빌드 완료(2026-11-11), 벤치마크 2일 정상 종료(2026-11-22~23), EPA gcc 참조 결과와 비교 완료.** ICON·BCON은 2026-12-08 새 시스템에서 빌드했다(8.1).

> 근거: 이 문서의 값은 2026-11-25에 서버의 빌드 폴더(`CCTM_v55.cfg`, `Makefile.gcc`, 실행파일), 벤치마크 실행 로그, 비교 결과 파일을 직접 읽어 확인한 것이다. 빌드 당시의 화면 기록(`bldit_cctm.log`)은 남아 있지 않아, 4장 명령은 확인된 설정과 같은 설정을 재현하기 위한 표준 명령으로 적었다.

## 2. 구축 환경과 선행 조건

- OS: Rocky Linux 9.8, 사용자 `woogon`, 프로젝트 루트 `/home/woogon/CMAQ_MODEL`, CPU 4코어, 메모리 약 7.5 GB
- 컴파일러: GCC/GFortran 11.5.0, MPI: OpenMPI 4.1.1(`mpifort`)
- 라이브러리: HDF5 1.14.6, netCDF-C 4.9.3, netCDF-Fortran 4.6.2(통합 링크 `libs/netCDF-WRF`), I/O API 3.2-20200828
- 선행 문서:
  - [공통 라이브러리](../libraries/Common_Libraries_Installation_Guide.md), [GNU Compiler/OpenMPI](../compiler/GNU_Compiler_OpenMPI_Installation_Guide.md)
  - [MCIP 가이드 §5~6](../mcip/MCIP_Installation_Guide.md): `src/CMAQ_REPO` 소스, `bldit_project.csh`로 만든 `CMAQv5.5` 프로젝트 폴더, `config_cmaq.csh`의 gcc 라이브러리 경로 10개

`config_cmaq.csh`는 MCIP 가이드 §6에서 설정한 그대로 쓴다. CCTM 빌드를 위해 따로 고친 곳은 없다. 서버의 원본 대비 변경은 `CMAQ_REPO` 경로 1줄과 gcc 항목 경로 10줄뿐이다.

## 3. 소스 버전 확인

```bash
cd /home/woogon/CMAQ_MODEL/src/CMAQ_REPO
git describe --tags --always
git log -1 --format='%H %ci'
git status --short
```

정상 결과(2026-11-25):

```text
CMAQv5.5.0.3_11Jul2025
e10d0a04f319d6be6db086bc66ba13ce4044987b 2025-07-11 08:49:44 -0400
 M PREP/mcip/src/Makefile
 M bldit_project.csh
?? PREP/mcip/src/Makefile.orig
```

로컬 수정은 MCIP 가이드에서 바꾼 두 파일뿐이며 CCTM 소스는 원본 그대로다. 기준 태그는 [03 개선 계획 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism)과 같다.

## 4. CCTM 빌드

### 4.1 빌드 설정 (원본 `bldit_cctm.csh` 기본값, 수정 없음)

`CMAQv5.5/CCTM/scripts/bldit_cctm.csh`는 `src/CMAQ_REPO/CCTM/scripts/bldit_cctm.csh`와 내용이 같다(수정 없음). 기본값으로 다음 빌드가 만들어진다.

| 항목 | 값 | 설정 위치 |
|---|---|---|
| 컴파일러 | `gcc` (`mpifort`, `gcc`) | 실행 인자 |
| 화학 메커니즘 | `cb6r5_ae7_aq` | `bldit_cctm.csh` 기본값 ([03 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism)에서 확정) |
| 건성침적 | `m3dry` (`DepMod`) | 기본값 |
| 병렬 | MPI (`ParOpt`) | 기본값 |
| 추적자 | `trac0` | 기본값 |
| ISAM·DDM-3D·WRF 양방향 | 끔 | 기본값 |
| 최적화 플래그 | `-O3 -funroll-loops -finit-character=32 -Wtabs -Wsurprising -ftree-vectorize -ftree-loop-if-convert -finline-limit=512` | `config_cmaq.csh` gcc 항목 |
| 빌드 폴더 | `CMAQv5.5/CCTM/scripts/BLD_CCTM_v55_gcc_cb6r5_ae7_aq_m3dry/` | 자동 |

### 4.2 빌드 재현 절차

```bash
cd /home/woogon/CMAQ_MODEL/CMAQv5.5/CCTM/scripts
set -o pipefail
LC_ALL=C ./bldit_cctm.csh gcc 2>&1 | tee bldit_cctm.log
```

4코어에서 수십 분 걸린다. `bldit_cctm.csh`가 `config_cmaq.csh gcc`를 스스로 읽으므로 따로 `source`하지 않는다. 다시 빌드할 때는 기존 `BLD_…` 폴더를 다른 이름으로 옮긴 뒤 실행하고, `bldit_cctm.log`를 남긴다.

## 5. 빌드 확인

```bash
B=/home/woogon/CMAQ_MODEL/CMAQv5.5/CCTM/scripts/BLD_CCTM_v55_gcc_cb6r5_ae7_aq_m3dry
ls -l $B/CCTM_v55.exe
grep -E '^(sha_ID|mechanism|f_compiler)' $B/CCTM_v55.cfg
grep -o -- '-Dm3dry_opt\|-Dparallel' $B/CCTM_v55.cfg | sort -u
test -x "$B/CCTM_v55.exe" || exit 1
links=$(ldd "$B/CCTM_v55.exe") || exit 1
if grep -F "not found" <<< "$links"; then exit 1; fi
```

정상 결과:

```text
-rwxr-xr-x. 1 woogon woogon 152516832 11월 11 20:08 …/CCTM_v55.exe
sha_ID      e10d0a04f3;
mechanism   cb6r5_ae7_aq;
f_compiler  mpifort;
-Dm3dry_opt
-Dparallel
```

`ldd`가 성공하고 라이브러리 목록에 `not found`가 없어야 한다. 실행파일은 `libs/netCDF-Fortran-4.6.2`, `libs/netCDF-C-4.9.3`, `libs/HDF5-1.14.6`, `/usr/lib64/openmpi/lib`의 라이브러리를 쓴다. 빌드 폴더에는 메커니즘 파일(`GC/AE/NR_cb6r5_ae7_aq.nml`, `CMAQ_Control_DESID*.nml`, `CSQY_DATA_cb6r5_ae7_aq`, `OMI_1979_to_2019.dat` 등)이 함께 복사되며, 실행 스크립트가 이 폴더를 `NMLpath`로 쓴다.

## 6. 벤치마크 실행 (빌드 검증, 1회)

### 6.1 자료

| 자료 | 위치 | 출처 |
|---|---|---|
| 입력 | `DATA/CMAQ_BENCHMARK/CMAQv5.4_2018_12NE3_Benchmark_2Day_Input/` (압축 `…tar.gz` 11,076,011,430 B) | [EPA/CMAS 배포 입력](https://cmaq-release-benchmark-data-for-easy-download.s3.amazonaws.com/v5_5/CMAQv5.4_2018_12NE3_Benchmark_2Day_Input.tar.gz). 기존 서버 파일의 다운로드 주소 기록은 없음 |
| 참조 결과 | `DATA/CMAQ_BENCHMARK/REF_OUTPUT/output_CCTM_v55_gcc_Bench_2018_12NE3_cb6r5_ae7_aq_m3dry/` (압축 16,112,328,634 B) | `https://cmaq-release-benchmark-data-for-easy-download.s3.amazonaws.com/v5_5/output_CCTM_v55_gcc_Bench_2018_12NE3_cb6r5_ae7_aq_m3dry.tar.gz` (2026-11-23 내려받기 기록) |

새 시스템에서는 아래 방법으로 입력과 참조 결과를 준비한다. 배포본의 공식 체크섬은 이 문서에서 확인하지 못했다. 아래 SHA-256은 내려받은 파일을 후속 재현에서 식별하는 데 쓴다.

```bash
(
set -euo pipefail
D=/home/woogon/CMAQ_MODEL/DATA/CMAQ_BENCHMARK
mkdir -p "$D/REF_OUTPUT"
cd "$D"
BASE=https://cmaq-release-benchmark-data-for-easy-download.s3.amazonaws.com/v5_5
INPUT=CMAQv5.4_2018_12NE3_Benchmark_2Day_Input.tar.gz
REF=output_CCTM_v55_gcc_Bench_2018_12NE3_cb6r5_ae7_aq_m3dry.tar.gz
curl -fL --retry 3 -o "$INPUT.part" "$BASE/$INPUT"
mv "$INPUT.part" "$INPUT"
curl -fL --retry 3 -o "$REF.part" "$BASE/$REF"
mv "$REF.part" "$REF"
sha256sum "$INPUT" "$REF" > benchmark_archives.sha256
tar -xzf "$INPUT"
tar -xzf "$REF" -C REF_OUTPUT
)
```

### 6.2 CASE 폴더

입력은 복사하지 않고 링크로 연결한다.

```bash
D=/home/woogon/CMAQ_MODEL/DATA/CMAQ_BENCHMARK/CMAQv5.4_2018_12NE3_Benchmark_2Day_Input/2018_12NE3
C=/home/woogon/CMAQ_MODEL/CASES/CMAQTEST/CMAQ_benchmark
mkdir -p $C/{config,CMAQ/input,CMAQ/output,EMIS,MCIP,LOG,POST}
ln -sfn $D/icbc     $C/CMAQ/input/icbc
ln -sfn $D/epic     $C/CMAQ/input/epic
ln -sfn $D/surface  $C/CMAQ/input/surface
ln -sfn $D/emis     $C/EMIS/emis
ln -sfn $D/met/mcipv5.4 $C/MCIP/mcipv5.4
```

### 6.3 실행 스크립트 (공식 스크립트의 CASE 사본)

공식 `CMAQv5.5/CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh`(MD5 `39a30cbf79e5d35a040b829512691110`, 저장소 원본과 동일)를 복사해 [`files/run_cctm_benchmark.patch`](files/run_cctm_benchmark.patch)를 적용한다.

```bash
C=/home/woogon/CMAQ_MODEL/CASES/CMAQTEST/CMAQ_benchmark
(
set -euo pipefail
mkdir -p "$HOME/cmaq_files"
REF=main # 재현 기록에는 실제 커밋 SHA를 남긴다.
curl -fsSL -o "$HOME/cmaq_files/run_cctm_benchmark.patch" "https://raw.githubusercontent.com/WgDoe/air-quality-modeling-system/$REF/docs/cmaq/files/run_cctm_benchmark.patch"
cd "$C/config"
SRC=/home/woogon/CMAQ_MODEL/CMAQv5.5/CCTM/scripts/run_cctm_Bench_2018_12NE3_CB6R5.csh
test ! -e run_cctm_benchmark.csh
cp "$SRC" run_cctm_benchmark.csh
patch -p1 --dry-run < "$HOME/cmaq_files/run_cctm_benchmark.patch"
patch -p1 < "$HOME/cmaq_files/run_cctm_benchmark.patch"
chmod +x run_cctm_benchmark.csh
md5sum run_cctm_benchmark.csh
)
```

`~/cmaq_files/`는 저장소의 `docs/cmaq/files/`에서 패치 파일을 받아 둔 폴더다. 정상 결과: EPA 태그 원본에 저장소의 수정 패치를 적용한 사본의 MD5는 `950ce07e0c9c9089c3fc87e1e764a495`다. 아래 벤치마크 결과는 기존 서버 실행 기록이며, 수정 패치로 모델을 다시 실행한 결과는 아니다.

패치 내용:

| 변경 | 원본 | 벤치마크 사본 | 이유 |
|---|---|---|---|
| 컴파일러 | `intel` | `gcc` | GNU 빌드 사용 |
| 작업 폴더·입출력 | `${CMAQ_DATA}/…` | `CASES/CMAQTEST/CMAQ_benchmark/` 아래 `config`, `CMAQ/output`, `LOG`, 링크된 입력 | CASE 폴더 규칙 |
| 프로세서 | `NPCOL 8 × NPROW 4` (32개) | `2 × 2` (4개) | 4코어 장비 기준 (`mpirun -np 4`) |
| `CLOBBER_DATA` | `TRUE` | `FALSE` | 기존 출력이 있으면 덮어쓰지 않고 중단 |
| CMAQ 환경 설정 | 실행 위치 기준 상대 경로 | `CMAQv5.5`에서 `config_cmaq.csh`를 읽고 CASE의 `config`로 복귀 | CASE 사본의 실행 위치에서 설정을 찾을 수 있도록 함 |
| 재실행 안내 | 덮어쓰기 옵션 안내 | 기존 출력과 로그를 보관한 후 재실행 | 기존 결과 보호 |

### 6.4 실행

`CLOBBER_DATA=FALSE`로 기존 출력과 로그를 보호한다. 재실행 전 이전 출력·로그를 보관하고, 빈 출력·로그 디렉터리를 준비한다.

```bash
cd /home/woogon/CMAQ_MODEL/CASES/CMAQTEST/CMAQ_benchmark/config
grep -n '@ NPCOL = ' run_cctm_benchmark.csh   # "@ NPCOL = 2; @ NPROW = 2" (4코어)
nohup ./run_cctm_benchmark.csh > ../LOG/benchmark_run.log 2>&1 &
echo $! > ../LOG/benchmark.pid
```

`nohup … &`로 실행하므로 터미널을 닫아도 계속 돈다.

진행상황 확인 (실행 중):

```bash
C=/home/woogon/CMAQ_MODEL/CASES/CMAQTEST/CMAQ_benchmark
ps -eo pid,etime,pcpu,args | grep CCTM_v55.exe | grep -v grep   # CCTM_v55.exe 4개면 정상
grep 'Processing Day/Time' $C/config/CTM_LOG_000.* | tail -1     # 현재 모델 시각
grep 'Processing completed' $C/config/CTM_LOG_000.* | tail -3    # 5분 단계당 소요 시간
tail -f $C/LOG/benchmark_run.log                                 # 실시간 확인 (Ctrl+C로 종료)
```

모델 시각은 `2018182`가 7월 1일, `2018183`이 7월 2일이며 하루는 5분 단계 288개다. 실행 중인 날짜의 `CTM_LOG_*`는 `config/`에 쓰이고 그날 계산이 끝나면 `LOG/`로 옮겨진다. 그래서 `tail -f CTM_LOG_000.*`는 날짜가 바뀌면 멈춘 것처럼 보이므로, 계속 볼 때는 날짜와 무관한 `benchmark_run.log`를 쓴다.

완료 확인:

```bash
C=/home/woogon/CMAQ_MODEL/CASES/CMAQTEST/CMAQ_benchmark
tail -6 $C/LOG/benchmark_run.log
grep -c 'PROGRAM COMPLETED SUCCESSFULLY' $C/LOG/CTM_LOG_000.*
ls $C/CMAQ/output | wc -l
```

정상 결과(2026-11-22 18:48 시작, 프로세서 1개):

```text
Num  Day        Wall Time
01   2018-07-01   33144.02
02   2018-07-02   34700.09
     Total Time = 67844.11
      Avg. Time = 33922.05
```

`CTM_LOG_000.*` 두 파일 모두 `1`. 출력은 날짜별 `CCTM_ACONC/AELMO/BSOILOUT/BUDGET/CGRID/CONC/DRYDEP/MEDIA_CONC/WETDEP1` 등이며 전체 약 18 GB다. 프로세서 1개로 하루 약 9.2시간 걸린다.

## 7. 벤치마크 결과 비교 (EPA gcc 참조 결과)

비교는 `CASES/CMAQTEST/CMAQ_benchmark/POST/`의 파이썬 스크립트(`compare_epa_surface.py`, `compare_epa_3d.py`, `compare_epa_aerosol.py`, `diagnose_aerosol.py`, `check_nitrate_layers.py`)로 했다. GitHub에는 비교 절차와 결과를 기록하며, 비교 스크립트는 실행 서버의 `POST/`에 보관한다. 비교할 때 날짜별 동일 시각·격자·층을 맞추고 CONC 파일의 기체와 입자 변수를 대조한다. 기체는 지표층과 전체 35층에서 RMSE와 최대 절대차를 구하고 지표층 Pearson 상관계수를 기록한다. ppmV를 ppb로 표시할 때는 1,000을 곱한다. 입자는 각 결과에서 I·J 모드를 합산한 뒤 지표층·전체 층 RMSE와 최대 절대차를 계산하고 최대 차의 시각·층을 기록한다.

**기체** (`compare_epa_surface.py`·`compare_epa_3d.py`, CONC 파일)

| 날짜 | 물질 | 지표층 r | 지표층 RMSE (ppmV) | 35층 전체 RMSE (ppb) | 35층 최대 차 (ppb) |
|---|---|---:|---:|---:|---:|
| 2018-07-01 | O3 | 1.00000000 | 5.2×10⁻⁷ | 0.00088 | 0.082 |
| | NO2 | 1.00000000 | 1.4×10⁻⁷ | 0.00013 | 0.038 |
| | SO2 | 0.99999998 | 9.1×10⁻⁸ | 0.00003 | 0.019 |
| 2018-07-02 | O3 | 1.00000000 | 6.9×10⁻⁷ | 0.00121 | 0.110 |
| | NO2 | 0.99999999 | 2.1×10⁻⁷ | 0.00024 | 0.044 |
| | SO2 | 0.99999999 | 6.4×10⁻⁸ | 0.00005 | 0.017 |

**입자** (`diagnose_aerosol.py`, µg/m³, I+J 모드 합)

| 날짜 | 성분 | 지표층 RMSE | 35층 전체 RMSE | 최대 차 (위치) |
|---|---|---:|---:|---|
| 2018-07-01 | 질산염 ANO3 | 0.0014 | 0.050 | 2.45 (19시, 29층) |
| | 황산염 ASO4 | 0.0014 | 0.0004 | 0.20 (20시, 1층) |
| | 암모늄 ANH4 | 0.0005 | 0.0043 | 0.40 (21시, 27층) |
| 2018-07-02 | 질산염 ANO3 | 0.0004 | 0.048 | 2.02 (02시, 29층) |
| | 황산염 ASO4 | 0.0004 | 0.0001 | 0.07 (22시, 1층) |
| | 암모늄 ANH4 | 0.0007 | 0.0046 | 0.36 (01시, 27층) |

시각은 UTC, 층 번호는 1부터 센 값이다.

판정(이 문서): 기체는 EPA gcc 참조 결과와 사실상 같다. 입자의 지표층 RMSE는 0.0015 µg/m³ 이하다. 격자별 최대 차는 질산염 29층에서 최대 2.45 µg/m³이지만, 층 평균 차이는 모든 층에서 0.0004 µg/m³ 이하다(`nitrate_layer_analysis.txt`). 이 수치는 이번 빌드 환경에서 참조 결과와 비교한 관측값이다. MPI 프로세서 수와 시스템 라이브러리 차이는 가능한 원인으로 남아 있다.

### 7.1 새 시스템 4코어 실행 비교 (2026-12-08)

메모리 32 GB 새 시스템(호스트 `AQM`, 192.168.1.138)에서 6.3의 2 × 2 스크립트로 벤치마크를 다시 실행하고, 같은 EPA gcc 참조 결과(`REF_OUTPUT/output_CCTM_v55_gcc_Bench_2018_12NE3_cb6r5_ae7_aq_m3dry`)와 비교한 결과다. 위 비교(기존 서버, 프로세서 1개)와는 별개 실행이다.

**실행 조건**

| 항목 | 참조 결과 (EPA) | 이번 실행 |
|---|---|---|
| 프로세서 | 32개 (`NPCOL 8 × NPROW 4`, 참조 `LOGS`의 `CTM_LOG_*` 32개로 확인) | 4개 (`2 × 2`) |
| 하루 실행 시간 | 약 1,345초 | 7/1 6,212초, 7/2 6,202초 (합계 12,415초, 약 3시간 27분) |
| 종료 상태 | — | 2일 모두 `PROGRAM COMPLETED SUCCESSFULLY` |
| 출력 | 날짜별 10개 파일 | 참조와 같은 10개 파일. 크기는 BUDGET(2바이트)·WETDEP1(80바이트)·cfg를 빼고 모두 같음 |

**비교 범위:** ACONC·AELMO·DRYDEP·WETDEP1·CGRID·CONC 6종 × 2일, 변수 2,262개(TFLAG 제외). ACONC·CONC는 지표층, 나머지는 파일 전체를 대조했다. 변수마다 영역 평균, 격자별 최대 절대차, 그리고 최대 절대차를 참조 최대값으로 나눈 상대 최대차를 구했다.

**주요 물질** (지표층 영역 평균, 기체는 ppb, 입자는 µg/m³)

| 물질 | 7/1 참조 평균 | 7/1 평균 차 | 7/1 최대 차 | 7/2 참조 평균 | 7/2 평균 차 | 7/2 최대 차 |
|---|---:|---:|---:|---:|---:|---:|
| O3 | 43.49 | 0.0000% | 0.051 | 41.31 | 0.0000% | 0.099 |
| NO2 | 1.310 | 0.0000% | 0.003 | 1.282 | 0.0000% | 0.014 |
| NO | 0.112 | 0.0001% | 0.003 | 0.107 | 0.0001% | 0.013 |
| CO | 138.1 | 0.0000% | 0.011 | 135.8 | 0.0000% | 0.231 |
| SO2 | 0.333 | 0.0001% | 0.010 | 0.293 | 0.0001% | 0.005 |
| HNO3 | 0.747 | 0.0002% | 0.037 | 0.584 | 0.0016% | 0.045 |
| NH3 | 3.395 | 0.0000% | 0.033 | 3.569 | 0.0002% | 0.080 |
| HCHO (FORM) | 2.002 | 0.0000% | 0.002 | 1.933 | 0.0000% | 0.006 |
| 이소프렌 (ISOP) | 1.336 | 0.0000% | 0.024 | 1.260 | 0.0000% | 0.013 |
| PM2.5 (AELMO) | 8.444 | 0.0000% | 0.223 | 7.710 | 0.0002% | 0.306 |
| PM10 (AELMO) | 11.00 | 0.0000% | 0.160 | 10.18 | 0.0003% | 0.218 |
| 황산염 ASO4J | 0.852 | 0.0011% | 0.317 | 0.705 | 0.0001% | 0.052 |
| 질산염 ANO3J | 0.212 | 0.0029% | 0.255 | 0.134 | 0.0001% | 0.028 |
| 암모늄 ANH4J | 0.263 | 0.0021% | 0.162 | 0.199 | 0.0006% | 0.049 |
| 원소탄소 AECJ | 0.147 | 0.0000% | 0.004 | 0.138 | 0.0002% | 0.003 |

ACONC·AELMO는 시간평균 출력이다. 평균 차는 (이번 − 참조)/참조, 최대 차는 2일 × 24시간 × 전 격자 중 가장 큰 절대차다.

**전체 변수의 상대 최대차 분포** (2,262개)

| 상대 최대차 | 변수 수 | 비율 |
|---|---:|---:|
| 비트 단위 동일 | 53 | 2% |
| 10⁻⁴ 미만 | 417 | 18% |
| 10⁻² 미만 | 1,989 | 88% |
| 10⁻¹ 미만 | 2,209 | 98% |
| 10⁻¹ 이상 | 53 | 2% |

**차이가 큰 변수**

상대 최대차가 10⁻¹ 이상인 변수는 대부분 에어로졸 열역학 평형과 산성도에 묶인 값이다.

| 구분 | 변수 | 상대 최대차 | 비고 |
|---|---|---:|---|
| 입자 산성도 | `AH3OPI`·`AH3OPJ` (CGRID), `PMF_PH` (AELMO) | 0.31~0.99 | 수소 이온·pH. 절대량은 0.07~0.33 µg/m³ |
| IEPOX 흡수 | `GAMMA_IEPOX`·`K_IEPOX` (AELMO), `IEPOXP` (CGRID) | 0.49~0.78 | pH에 따라 바뀌는 반응 계수. `IEPOXP` 절대량은 10⁻¹⁸ ppmV 수준 |
| 기체–입자 분배 | `HNO3`·`HCL`·`ANO3J`·`ACLI` (CGRID), `ASO4I` (CONC 지표층) | 0.33~0.44 | 단일 격자 최대 HNO3 2.9 ppb, ANO3J 1.2 µg/m³, ASO4I 1.1 µg/m³ |
| 입자 수 | `NUMACC` (CGRID) | 0.40 | 축적 모드 입자 수 |

CGRID는 하루 끝 시각의 3차원 전체 농도이므로 상층 격자까지 포함된다.

**판정**

- 기체 주요 물질은 영역 평균이 참조와 0.002% 이내로 같고, 격자별 최대 차도 O3 0.1 ppb, NO2 0.014 ppb 이하다.
- PM2.5·PM10과 주요 입자 성분은 영역 평균 차가 0.003% 이하다. 격자별 최대 차(PM2.5 0.3 µg/m³ 이하)는 소수 격자에서만 나타났다.
- 큰 상대 차는 pH·H3OP·HNO3/질산염·HCl/염화물처럼 평형 경계에서 작은 수치 차이에도 상(相)이 바뀌는 변수에 몰려 있다. 프로세서 수(32개 → 4개)가 바뀌면 영역 분할과 계산 순서가 달라져 반올림 수준의 차이가 생기고, 이런 변수에서 이틀 동안 일부 격자에서 커질 수 있다. 영역 평균이 그대로이므로 계통적 오차로 보지 않는다.
- 위 기존 서버 비교(프로세서 1개)에서도 질산염·암모늄 상층 격자에서 같은 성격의 차이가 나타났다.
- 결론: 새 시스템의 CCTM 빌드와 4코어 실행은 EPA 참조 결과를 재현한다. 이 시스템을 부산 CASE 실행에 사용한다.

## 8. 완료 현황

| 구성요소 | 위치 | 상태 |
|---|---|---|
| CMAQ 소스 | `src/CMAQ_REPO` (`CMAQv5.5.0.3_11Jul2025`, `e10d0a0`) | 확인 완료 |
| CCTM `cb6r5_ae7_aq` `m3dry` | `CMAQv5.5/CCTM/scripts/BLD_CCTM_v55_gcc_cb6r5_ae7_aq_m3dry/CCTM_v55.exe` | 빌드 완료 (2026-11-11) |
| 벤치마크 2일 | `CASES/CMAQTEST/CMAQ_benchmark` | 정상 종료, EPA 참조 비교 완료 (2026-11-22~24) |
| ICON | `CMAQv5.5/PREP/icon/scripts/BLD_ICON_v55_gcc/ICON_v55.exe` | 빌드 완료 (2026-12-08, 새 시스템, 8.1) |
| BCON | `CMAQv5.5/PREP/bcon/scripts/BLD_BCON_v55_gcc/BCON_v55.exe` | 빌드 완료 (2026-12-08, 새 시스템, 8.1) |
| ISAM 빌드 | — | 미수행 (Phase 7) |

메커니즘을 바꾸면(예: CRACMM) `bldit_cctm.csh`의 메커니즘을 바꿔 새 빌드 폴더를 만들고, 벤치마크(해당 메커니즘 스크립트)부터 다시 검증한다. 배출량 종분배·DESID 대응도 함께 바꿔야 한다([03 §7.3](../smoke/03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism)).

### 8.1 ICON·BCON 빌드 (2026-12-08, 새 시스템 192.168.1.138)

EPA 원본 빌드 스크립트를 수정 없이 gcc로 실행한다. 컴파일러·라이브러리 경로는 CCTM과 같은 `config_cmaq.csh`를 쓴다.

```bash
cd /home/woogon/CMAQ_MODEL/CMAQv5.5/PREP/icon/scripts
md5sum bldit_icon.csh                     # 3f62ac1e179456d0d86db451839b77c6 (src/CMAQ_REPO 원본과 동일)
LC_ALL=C ./bldit_icon.csh gcc > bldit_icon.log 2>&1
ls -l BLD_ICON_v55_gcc/ICON_v55.exe

cd /home/woogon/CMAQ_MODEL/CMAQv5.5/PREP/bcon/scripts
md5sum bldit_bcon.csh                     # fe6878409e95fb1ed9037e847b24fd46 (src/CMAQ_REPO 원본과 동일)
LC_ALL=C ./bldit_bcon.csh gcc > bldit_bcon.log 2>&1
ls -l BLD_BCON_v55_gcc/BCON_v55.exe
```

정상 결과: 두 스크립트 모두 종료 코드 0, 로그에 오류 없음. 실행파일 `ICON_v55.exe`(16,541,160 bytes), `BCON_v55.exe`(16,545,328 bytes), 빌드 폴더에 `ICON_v55.cfg`·`BCON_v55.cfg` 생성.

ICON·BCON 실행(부산 27KM는 CAMS 자료, 09·03·01KM는 상위 도메인 CCTM 결과)은 CASE 실행 문서 [02](02_Busan_CMAQ_Case_Run_Guide.md)에서 다룬다.
