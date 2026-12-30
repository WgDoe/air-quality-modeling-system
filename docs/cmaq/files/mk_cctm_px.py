#!/usr/bin/env python3
"""부산 표준 CASE(FNL 재현, WRF PX/ACM2)용 CCTM 실행 스크립트 생성기.
공식 run_cctm_Bench_2018_12NE3_CB6R5.csh 를 고친 사본을 만든다.
고칠 줄은 모두 정확히 한 번씩 일치해야 하며, 아니면 멈춘다(공식 스크립트가 바뀌면 바로 드러남).
mk_cctm.py(TEST_20260901, WRF Noah)와 다른 점:
  - CASE 202601, MCIP stamp 2025122001 (2025-12-20 01 UTC ~ 2026-02-01 18 UTC 한 벌)
  - PX_VERSION Y, NOAH_VERSION N, CTM_WB_DUST Y (+ 날림먼지 진단 파일)
  - 기간을 환경변수로 받음(하루 단위 연결 실행): START_DATE / END_DATE (기본 CASE 전체)
    CASE 첫날(CASE_START)이면 NEW_START TRUE + ICON, 아니면 전날 CGRID·MEDIA_CONC·MSOILOUT으로 재시작
  - mpirun --mca pml ob1 --mca btl self,vader (무선랜 끊김에 무관한 공유메모리 통신)
  - TEST1H=1 이면 첫날 1시간만 ${OUTDIR}_test1h 에 계산 (시험용 사본 불필요)
Usage: python3 mk_cctm_px.py <official run_cctm_Bench_2018_12NE3_CB6R5.csh> <out run_cctm_busan.csh>"""
import re
import sys

src, out = sys.argv[1:3]
t = open(src).read()
CASE = "/home/woogon/CMAQ_MODEL/CASES/BUSAN/202601"
CASE_START = "2025-12-20"   # first CCTM day (MCIP starts 01 UTC)
CASE_END = "2026-01-31"     # last full CCTM day (MCIP ends 2026-02-01 18 UTC)
HOME = "/home/woogon/CMAQ_MODEL/CMAQv5.5"


def rep(old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, (old, c)
    t = t.replace(old, new)


def env(key, val, n=1):  # setenv KEY value -> new value (keeps the comment)
    global t
    pat = re.compile(r'^(\s*setenv\s+%s\s+)(\S+)' % re.escape(key), re.M)
    assert len(pat.findall(t)) == n, key
    t = pat.sub(lambda x: x.group(1) + val, t)


def var(key, val, n=1):  # set KEY = value
    global t
    pat = re.compile(r'^(\s*set\s+%s\s*=\s*)(\S+)' % re.escape(key), re.M)
    assert len(pat.findall(t)) == n, key
    t = pat.sub(lambda x: x.group(1) + val, t)


def block(start, end, new):  # replace from start through the end of the line containing end
    global t
    assert t.count(start) == 1, start
    i = t.index(start)
    j = t.index('\n', t.index(end, i))
    t = t[:i] + new + t[j:]


# --- 환경과 CASE
rep("   setenv compiler intel\n", "   setenv compiler gcc\n")
rep(" cd ../..\n source ./config_cmaq.csh $compiler $compilerVrsn\n cd CCTM/scripts\n",
    f" cd {HOME}\n source ./config_cmaq.csh $compiler $compilerVrsn\n"
    " if ( ! $?GRID ) setenv GRID 27KM            #> Busan domain: 27KM | 09KM | 03KM | 01KM\n"
    f" set CASE = {CASE}\n"
    " set MCIPSTAMP = 2025122001                #> MCIP file stamp of this CASE\n"
    " if ( $GRID == 27KM ) then                 #> IC/BC source: 27KM = CAMS, nested = parent CCTM (regrid)\n"
    "    set ICBC = cams\n"
    " else\n"
    "    set ICBC = regrid\n"
    " endif\n"
    " cd ${CASE}/CMAQ/scripts\n")
var("APPL", "BUSAN_${GRID}")
env("WORKDIR", "${CASE}/CMAQ/scripts")
env("OUTDIR", "${CASE}/CMAQ/CCTM/${GRID}")
env("INPDIR", "${CASE}")
var("START_DATE", '"2026-08-31"')
var("END_DATE", '"2026-09-01"')
rep('set START_DATE = "2026-08-31"', f'set CASE_START = "{CASE_START}"   #> Busan: first CCTM day of this CASE (ICON day)\n'
    f'if ( ! $?START_DATE ) setenv START_DATE "{CASE_START}"   #> Busan: run period from environment (daily chaining)')
rep('set END_DATE   = "2026-09-01"', f'if ( ! $?END_DATE ) setenv END_DATE "{CASE_END}"')
rep("set STTIME     = 000000            #> beginning GMT time (HHMMSS)\n"
    "set NSTEPS     = 240000            #> time duration (HHMMSS) for this run\n",
    "set STTIME     = 000000            #> beginning GMT time (HHMMSS)\n"
    "set NSTEPS     = 240000            #> time duration (HHMMSS) for this run\n"
    "set DAY1_STTIME = 010000           #> Busan: MCIP starts 2025-12-20 01 UTC, so day 1 starts 01:00\n"
    "set DAY1_NSTEPS = 230000           #>        and runs 23 h (later days 00:00, 24 h)\n"
    "if ( $?TEST1H ) then                #> Busan: TEST1H=1 -> 1-hour test of the first day into ${OUTDIR}_test1h\n"
    "   set DAY1_NSTEPS = 010000\n"
    "   setenv END_DATE $START_DATE\n"
    "   setenv OUTDIR ${OUTDIR}_test1h\n"
    "   setenv LOGDIR ${OUTDIR}/LOGS\n"
    "endif\n")
rep("   @ NPCOL  =  8; @ NPROW =  4\n", "   @ NPCOL  =  2; @ NPROW =  2       #> Busan server: 4 cores\n")
env("GRID_NAME", "${GRID}")
env("GRIDDESC", "${CASE}/MCIP/${GRID}/GRIDDESC_${GRID}")
var("NZ", "34")

# --- 과학 옵션: WRF PX, 날림먼지, EPIC 없음, BEIS 대신 인라인 MEGAN
env("PX_VERSION", "Y")
env("NOAH_VERSION", "N")
env("CTM_WB_DUST", "Y")
env("CTM_DUSTEM_DIAG", "Y")
env("CTM_ABFLUX", "N")
env("CTM_BIDI_FERT_NH3", "F")
env("CTM_BIOGEMIS_BE", "N")
env("CTM_BIOGEMIS_MG", "Y")
rep("setenv BDSNP_MEGAN N         #> turns on BDSNP soil NO emissions [ default: N ]\n",
    "setenv BDSNP_MEGAN N         #> turns on BDSNP soil NO emissions [ default: N ]\n"
    "setenv USE_MEGAN_LAI N       #> Busan: LAI from MCIP\n")

# --- 새 시작 / 재시작: CASE 첫날만 ICON, 그 뒤 날짜로 시작하면 전날 CGRID에서 재시작
rep(" setenv NEW_START TRUE             #> Set to FALSE for model restart\n",
    " #> Busan: NEW_START is set from START_DATE just before the day loop (daily chaining)\n")
rep('set rtarray = ""\n',
    '#> Busan: CASE first day -> new start from ICON; any later START_DATE -> restart from the\n'
    '#>        previous day CGRID / MEDIA_CONC / MSOILOUT already in $OUTDIR\n'
    'if ( "$START_DATE" == "$CASE_START" ) then\n'
    '   setenv NEW_START TRUE\n'
    'else\n'
    '   setenv NEW_START FALSE\n'
    'endif\n'
    'echo "Busan CCTM: GRID $GRID  $START_DATE ~ $END_DATE  NEW_START $NEW_START"\n'
    'set rtarray = ""\n')

# --- 입력 경로
rep("set ICpath    = $INPDIR/icbc", "set ICpath    = ${CASE}/CMAQ/ICBC/${GRID}")  # 첫날만; 재시작은 $OUTDIR
var("BCpath", "${CASE}/CMAQ/ICBC/${GRID}")
var("EMISpath", "${CASE}/EMIS/2023capss_cb6/smoke_out/2023capss_cb6/${GRID}/cmaq_cb6ae7")
var("IN_PTpath", "${CASE}/EMIS/2023capss_cb6/smoke_out/2023capss_cb6/${GRID}/cmaq_cb6ae7")
var("METpath", "${CASE}/MCIP/${GRID}")
var("SZpath", "${CASE}/CMAQ/OCEAN/${GRID}")

# --- 첫날 시작 시각
rep("  set YYYYJJJ = $TODAYJ\n",
    "  set YYYYJJJ = $TODAYJ\n"
    "  if ( $TODAYJ == `date -ud \"${CASE_START}\" +%Y%j` ) then   #> Busan: CASE first day starts at DAY1_STTIME\n"
    "     set STTIME = $DAY1_STTIME; set NSTEPS = $DAY1_NSTEPS\n"
    "  else\n"
    "     set STTIME = 000000; set NSTEPS = 240000\n"
    "  endif\n")

# --- 초기·경계조건 (CAMS 변환)
rep("     setenv ICFILE CCTM_ICON_v54_${MECH}_12NE3_20180701.nc\n",
    "     setenv ICFILE ICON_${ICBC}_${GRID}_${YYYYMMDD}`echo $STTIME | cut -c1-2`.nc   #> Busan: cams | regrid\n")
rep("  set BCFILE = CCTM_BCON_v54_${MECH}_12NE3_${YYYYMMDD}.nc\n",
    "  set BCFILE = BCON_${ICBC}_${GRID}_${YYYYMMDD}.nc     #> Busan: cams | regrid (daily)\n")

# --- MCIP (한 벌이 전 기간을 덮음)
block("  setenv GRID_BDY_2D $METpath/GRIDBDY2D_12NE3_${YYYYMMDD}.nc",
      "  setenv LUFRAC_CRO $METpath/LUFRAC_CRO_12NE3_${YYYYMMDD}.nc",
      "  #> Busan: one MCIP file set covers the whole run (no GRIDCRO3D: not read by this build)\n"
      "  setenv GRID_BDY_2D $METpath/GRIDBDY2D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv GRID_CRO_2D $METpath/GRIDCRO2D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv GRID_DOT_2D $METpath/GRIDDOT2D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv MET_CRO_2D $METpath/METCRO2D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv MET_CRO_3D $METpath/METCRO3D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv MET_DOT_3D $METpath/METDOT3D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv MET_BDY_3D $METpath/METBDY3D_${GRID}.${MCIPSTAMP}.nc\n"
      "  setenv LUFRAC_CRO $METpath/LUFRAC_CRO_${GRID}.${MCIPSTAMP}.nc")
rep("  setenv CMAQ_MASKS $INPDIR/GRIDMASK_STATES_12NE3.nc\n",
    "  #setenv CMAQ_MASKS $INPDIR/GRIDMASK_STATES_12NE3.nc   #> Busan: not used (DESID region EVERYWHERE only)\n")

# --- 배출량: SMOKE 병합 면 배출 1개 + 국내 점오염원(inline) 1개
block("  setenv N_EMIS_GR 2", "  setenv GR_EM_SYM_DATE_002 F",
      "  setenv N_EMIS_GR 1\n"
      "  set EMISfile  = emis_mole_all_${YYYYMMDD}_${GRID}_nobeis_norwc_2023capss_cb6.ncf   #> SMOKE merge (domestic area/mobile/sea + HTAP)\n"
      "  setenv GR_EMIS_001 ${EMISpath}/merged_nobeis_norwc/${EMISfile}\n"
      "  setenv GR_EMIS_LAB_001 GRIDDED_EMIS\n"
      "  setenv GR_EM_SYM_DATE_001 F")
block("  setenv N_EMIS_PT 10", "  setenv STK_EM_SYM_DATE_008 F",
      "  setenv N_EMIS_PT 1           #> Busan: domestic point sources (CAPSS kor_point)\n"
      "  setenv STK_GRPS_001 $IN_PTpath/kor_point/stack_groups_kor_point_${GRID}_2023capss_cb6.ncf\n"
      "  setenv STK_EMIS_001 $IN_PTpath/kor_point/inln_mole_kor_point_${YYYYMMDD}_${GRID}_cmaq_cb6ae7_2023capss_cb6.ncf\n"
      "  setenv STK_EMIS_LAB_001 PT_KOR\n"
      "  setenv STK_EM_SYM_DATE_001 F")

# --- MEGAN 입력과 해양 파일(실행 날짜의 달)
rep("         setenv MEGAN_CTS $SZpath/megan3.2/CT3_CONUS.ncf\n"
    "         setenv MEGAN_EFS $SZpath/megan3.2/EFMAPS_CONUS.ncf\n"
    "         setenv MEGAN_LDF $SZpath/megan3.2/LDF_CONUS.ncf\n",
    "         setenv MEGAN_CTS ${CASE}/EMIS/MEGAN/${GRID}/CT3_${GRID}.ncf\n"
    "         setenv MEGAN_EFS ${CASE}/EMIS/MEGAN/${GRID}/EFMAP_${GRID}.ncf\n"
    "         setenv MEGAN_LDF ${CASE}/EMIS/MEGAN/${GRID}/LDF_${GRID}.ncf\n")
rep("  setenv OCEAN_1 $SZpath/OCEAN_${MM}_L3m_MC_CHL_chlor_a_12NE3.nc #> horizontal grid-dependent ocean file\n",
    "  set OCNMON = `env LC_ALL=C date -ud \"${TODAYG}\" +%b | tr a-z A-Z`   #> Busan: JAN..DEC\n"
    "  setenv OCEAN_1 $SZpath/ocean_${GRID}_dms_${OCNMON}.nc #> OPEN/SURF + monthly DMS\n")

# --- MPI: 공유메모리 통신 (WRF 202601 UCX 끊김 대응)
rep("  ( /usr/bin/time -p mpirun -np $NPROCS $BLD/$EXEC ) |& tee buff_${EXECUTION_ID}.txt\n",
    "  ( /usr/bin/time -p mpirun --mca pml ob1 --mca btl self,vader -np $NPROCS $BLD/$EXEC ) |& tee buff_${EXECUTION_ID}.txt\n")

open(out, 'w').write(t)
print('written', out)
