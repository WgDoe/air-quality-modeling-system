#!/usr/bin/env python3
"""부산 표준 CASE 202601용 ICON/BCON(regrid) 실행 스크립트 생성기 (mk_icbc.py의 202601판).
mk_icbc.py(TEST_20260901)와 다른 점: CASE 202601, MCIP stamp 2025122001, 기간을 환경변수
START_DATE / END_DATE로 받음(하루 단위 연결 실행), 00시 보완은 CASE 첫날(CASE_START)이 아닌
모든 날에 전날 BCON 파일로 수행.
공식 PREP/icon/scripts/run_icon.csh, PREP/bcon/scripts/run_bcon.csh 를 고친 사본을 만든다.
고칠 줄은 모두 정확히 한 번씩 일치해야 하며, 아니면 멈춘다(공식 스크립트가 바뀌면 바로 드러남).
하위 도메인(09KM, 03KM, 01KM) 전용이다. 27KM IC/BC는 CAMS 변환(cams2cmaq_icbc.py)으로 만든다.
Usage: python3 mk_icbc.py <CMAQ_HOME> <out dir>
       -> <out dir>/run_icon_busan.csh, <out dir>/run_bcon_busan.csh"""
import sys

HOME, OUT = sys.argv[1:3]
CASE = "/home/woogon/CMAQ_MODEL/CASES/BUSAN/202601"

CASE_BLOCK = (
    " popd\n"
    "\n"
    "#> Busan CASE: target domain and its parent domain (one-way nesting)\n"
    "#>   run: setenv GRID 09KM (03KM | 01KM) before running this script\n"
    " if ( ! $?GRID ) setenv GRID 09KM\n"
    " switch ( $GRID )\n"
    "    case 09KM:\n"
    "       set PARENT = 27KM\n"
    "       breaksw\n"
    "    case 03KM:\n"
    "       set PARENT = 09KM\n"
    "       breaksw\n"
    "    case 01KM:\n"
    "       set PARENT = 03KM\n"
    "       breaksw\n"
    "    default:\n"
    "       echo \"GRID must be 09KM | 03KM | 01KM (27KM IC/BC are made from CAMS)\"\n"
    "       exit 1\n"
    " endsw\n"
    f" set CASE       = {CASE}\n"
    " set MCIPSTAMP  = 2025122001           #> MCIP file stamp of this CASE\n"
    " set CASE_START = \"2025-12-20\"         #> first CCTM day of this CASE\n"
    " if ( ! $?START_DATE ) setenv START_DATE \"2025-12-20\"   #> period from environment (daily chaining)\n"
    " if ( ! $?END_DATE ) setenv END_DATE \"2026-01-31\"\n"
    " set DAY1_HH    = 01                   #> first MCIP/CCTM hour (UTC) of START_DATE\n"
)


def edit(t, pairs):
    for old, new in pairs:
        assert t.count(old) == 1, (old, t.count(old))
        t = t.replace(old, new)
    return t


def common(t):
    return edit(t, [
        (" setenv compiler intel \n", " setenv compiler gcc \n"),
        (" pushd ../../../\n", f" pushd {HOME}\n"),
        (" popd\n", CASE_BLOCK),
        (" set APPL     = 2016_12SE1              #> Application Name",
         " set APPL     = BUSAN_${GRID}           #> Application Name"),
        (" setenv GRID_NAME SE53BENCH               #> check GRIDDESC file for GRID_NAME options",
         " setenv GRID_NAME ${GRID}                 #> check GRIDDESC file for GRID_NAME options"),
        (" setenv GRIDDESC /work/MOD3DATA/SE53BENCH/met/mcipv4.5/GRIDDESC",
         " setenv GRIDDESC ${CASE}/MCIP/${GRID}/GRIDDESC_${GRID}"),
    ])


# ---------------- ICON
t = open(f"{HOME}/PREP/icon/scripts/run_icon.csh").read()
t = common(t)
t = edit(t, [(" set OUTDIR   = $CMAQ_HOME/data/icon       #> output file directory",
              " set OUTDIR   = ${CASE}/CMAQ/ICBC/${GRID}  #> output file directory")])
i = t.index('    set DATE = "2016-07-01"\n'); j = t.index(' if ( ! -d "$OUTDIR" ) mkdir -p $OUTDIR')
assert t.count('    set DATE = "2016-07-01"\n') == 1
t = t[:i] + (
    "    set DATE = ${START_DATE}                    #> Busan: IC at the first CCTM hour\n"
    "    set YYYYJJJ  = `date -ud \"${DATE}\" +%Y%j`   #> Convert YYYY-MM-DD to YYYYJJJ\n"
    "    set YYYYMMDD = `date -ud \"${DATE}\" +%Y%m%d` #> Convert YYYY-MM-DD to YYYYMMDD\n"
    "    setenv SDATE           ${YYYYJJJ}\n"
    "    setenv STIME           ${DAY1_HH}0000\n"
    "\n"
    " if ( $ICON_TYPE == regrid ) then\n"
    "    setenv CTM_CONC_1 ${CASE}/CMAQ/CCTM/${PARENT}/CCTM_CONC_v55_${compilerString}_BUSAN_${PARENT}_${YYYYMMDD}.nc\n"
    "    setenv MET_CRO_3D_CRS ${CASE}/MCIP/${PARENT}/METCRO3D_${PARENT}.${MCIPSTAMP}.nc\n"
    "    setenv MET_CRO_3D_FIN ${CASE}/MCIP/${GRID}/METCRO3D_${GRID}.${MCIPSTAMP}.nc\n"
    "    set ICFILE = ${OUTDIR}/ICON_regrid_${GRID}_${YYYYMMDD}${DAY1_HH}.nc\n"
    "    if ( ! -d \"$OUTDIR\" ) mkdir -p $OUTDIR\n"
    "    rm -f $ICFILE                                #> Busan: always write a new file\n"
    "    setenv INIT_CONC_1    \"$ICFILE -v\"\n"
    " endif\n"
    " \n"
    "#>- - - - - - - - - - - - - - - - - - - - - - - - - - - - - -\n"
    "\n") + t[j:]
open(f"{OUT}/run_icon_busan.csh", "w").write(t)

# ---------------- BCON (loops over the CCTM period, one file per day)
t = open(f"{HOME}/PREP/bcon/scripts/run_bcon.csh").read()
t = common(t)
t = edit(t, [(" set OUTDIR   = $CMAQ_HOME/data/bcon       #> output file directory",
              " set OUTDIR   = ${CASE}/CMAQ/ICBC/${GRID}  #> output file directory")])
assert t.count('    set DATE = "2016-07-01"\n') == 1
i = t.index('    set DATE = "2016-07-01"\n')
t = t[:i] + (
    " if ( ! -d \"$OUTDIR\" ) mkdir -p $OUTDIR\n"
    " ls -l $BLD/$EXEC; size $BLD/$EXEC\n"
    " unlimit\n"
    " limit\n"
    "\n"
    "#> Busan: one BCON file per CCTM day, from the parent CCTM CONC file of that day\n"
    " set DATE  = ${START_DATE}\n"
    " set TODAYJ = `date -ud \"${DATE}\" +%Y%j`\n"
    " set STOPJ  = `date -ud \"${END_DATE}\" +%Y%j`\n"
    " while ( $TODAYJ <= $STOPJ )\n"
    "    set YYYYJJJ  = `date -ud \"${DATE}\" +%Y%j`   #> Convert YYYY-MM-DD to YYYYJJJ\n"
    "    set YYYYMMDD = `date -ud \"${DATE}\" +%Y%m%d` #> Convert YYYY-MM-DD to YYYYMMDD\n"
    "    setenv SDATE           ${YYYYJJJ}\n"
    "    setenv STIME ${DAY1_HH}0000          #> BCON treats STIME=0 as unset (-> MET start hour)\n"
    "    @ RL = 24 - $DAY1_HH; setenv RUNLEN ${RL}0000   #> DAY1_HH .. next-day 00 UTC\n"
    "\n"
    "    if ( $BCON_TYPE == regrid ) then \n"
    "       setenv CTM_CONC_1 ${CASE}/CMAQ/CCTM/${PARENT}/CCTM_CONC_v55_${compilerString}_BUSAN_${PARENT}_${YYYYMMDD}.nc\n"
    "       setenv MET_CRO_3D_CRS ${CASE}/MCIP/${PARENT}/METCRO3D_${PARENT}.${MCIPSTAMP}.nc\n"
    "       setenv MET_BDY_3D_FIN ${CASE}/MCIP/${GRID}/METBDY3D_${GRID}.${MCIPSTAMP}.nc\n"
    "       set BCFILE = ${OUTDIR}/BCON_regrid_${GRID}_${YYYYMMDD}.nc\n"
    "       rm -f $BCFILE                             #> Busan: always write a new file\n"
    "       setenv BNDY_CONC_1    \"$BCFILE -v\"\n"
    "    endif\n"
    "\n"
    "#> Executable call:\n"
    "    time $BLD/$EXEC\n"
    "\n"
    "    set progstat = ${status}\n"
    "    if ( ${progstat} ) then\n"
    "      echo \"ERROR ${progstat} in $BLD/$EXEC\"\n"
    "      exit( ${progstat} )\n"
    "    endif\n"
    "\n"
    "#> Busan: when the CCTM day 1 starts after 00 UTC (MCIP starts at DAY1_HH), later days\n"
    "#>        need the 00 UTC record; it equals the last record of the previous day file.\n"
    "    if ( $DATE != $CASE_START && $DAY1_HH != 00 ) then\n"
    "       set PREV = `date -ud \"${DATE}-1days\" +%Y%m%d`\n"
    "       python3 ${CASE}/CMAQ/scripts/bcon_add_00z.py ${OUTDIR}/BCON_regrid_${GRID}_${PREV}.nc $BCFILE\n"
    "       if ( $status ) exit 1\n"
    "    endif\n"
    "    set PREV   = ${YYYYMMDD}\n"
    "    set DATE   = `date -ud \"${DATE}+1days\" +%Y-%m-%d`\n"
    "    set TODAYJ = `date -ud \"${DATE}\" +%Y%j`\n"
    " end\n"
    "\n"
    " exit() \n")
open(f"{OUT}/run_bcon_busan.csh", "w").write(t)
print("written run_icon_busan.csh run_bcon_busan.csh")
