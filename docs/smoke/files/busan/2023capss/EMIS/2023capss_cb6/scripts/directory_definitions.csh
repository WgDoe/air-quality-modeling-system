#!/bin/csh -f
# Busan SMOKE case: based on SMOKE-ExampleCase-v3 directory_definitions.csh
# Location: CASES/BUSAN/202601/EMIS/2023capss_cb6/scripts

if (! $?SECTOR ) setenv SECTOR ''

## Domain (MCIP grid name: 27KM, 09KM, 03KM, 01KM)
if (! $?GRID ) setenv GRID "09KM"

setenv INSTALL_DIR "/home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/EMIS"
setenv MET_ROOT    "$INSTALL_DIR/met/$GRID"
setenv MET_ROOT_3D $MET_ROOT

## MCIP GRIDCRO2D of this domain (used by Grdmat for lat-lon gridded inventories such as HTAP;
##   smoke5.2/assigns/ASSIGNS.emf keeps this value - Busan patch 2026-11-10)
set _gc = ( `find -L $MET_ROOT/ -maxdepth 1 -name "GRIDCRO2D_${GRID}.*.nc" | sort` )
if ( $#_gc > 0 ) then
  setenv GRID_CRO_2D $_gc[1]
endif

setenv CASE "2023capss_cb6"

setenv REGION                "Busan $GRID"
setenv REGION_ABBREV         "$GRID"      # affects filename labeling
setenv REGION_IOAPI_GRIDNAME "$GRID"      # must match GRIDDESC
setenv EMF_SPC               "cmaq_cb6ae7"

setenv SMOKE_LOCATION /home/woogon/CMAQ_MODEL/SMOKEv5.3/subsys/smoke/Linux2_x86_64gfort10
setenv IOAPI_LOCATION /home/woogon/CMAQ_MODEL/libs/ioapi-3.2-20200828/Linux2_x86_64gfort10

setenv MODEL_LABEL  "SMOKE5.2"
setenv PROJECT      "$CASE"
setenv OUT_ROOT     "$INSTALL_DIR"
setenv PROJECT_ROOT "$INSTALL_DIR"
setenv CASE_ROOT    "$PROJECT_ROOT/$CASE"
setenv IMD_ROOT     "$PROJECT_ROOT/$CASE/intermed/$GRID"
setenv DAT_ROOT     $PROJECT_ROOT
setenv SMK_HOME     "$INSTALL_DIR"
setenv CASEINPUTS   "$INSTALL_DIR/$CASE/inputs"
setenv GE_DAT       "$INSTALL_DIR/ge_dat"
setenv CASESCRIPTS  "$PROJECT_ROOT/$CASE/scripts"
setenv RUNSCRIPTS   "$INSTALL_DIR/smoke5.2/scripts"
setenv RUNSET       "$CASESCRIPTS/run_settings.txt"
setenv ASSIGNS_FILE "$INSTALL_DIR/smoke5.2/assigns/ASSIGNS.emf"

setenv EMF_CLIENT false
setenv EMF_AQM "CMAQ v5.2"
setenv EMF_JOBNAME "Annual_area"
setenv EMF_SCRIPTDIR  "${CASESCRIPTS}"
setenv EMF_SCRIPTNAME "${CASESCRIPTS}/${EMF_JOBNAME}.csh"
setenv EMF_LOGNAME    "${CASESCRIPTS}/logs/$EMF_SCRIPTNAME.log"
setenv EMF_JOBKEY "busan_2023capss_cb6"
setenv EMF_LOGGERPYTHONDIR "$EMF_SCRIPTDIR/case_logs_python"
setenv EMF_JOBID "1"

## Run period from MCIP (all domains share the same period; read from the selected domain)
##   RUN_SDATE/RUN_EDATE (YYYYDDD) limit the "all" dates in smoke5.2/scripts/run/set_days_v5.csh (Busan patch)
##   Year-split runs (Busan patch 2026-12-24): before running a script, set
##     setenv SMK_PERIOD "2025354 2025365"   (part 1, BASE_YEAR 2025)
##     setenv SMK_PERIOD "2026001 2026032"   (part 2, BASE_YEAR 2026)
##   Without SMK_PERIOD the whole MCIP period is used (it must then lie in one year).
if ( $?SMK_PERIOD ) then
  set _per = ( `python3 $CASESCRIPTS/utils/mcip_period.py $MET_ROOT $SMK_PERIOD` )
else
  set _per = ( `python3 $CASESCRIPTS/utils/mcip_period.py $MET_ROOT` )
endif
if ( $#_per < 4 ) then
  echo "ERROR: cannot read run period from MCIP files in $MET_ROOT"; exit 1
endif
setenv RUN_SDATE  $_per[1]
setenv RUN_EDATE  $_per[2]
setenv BASE_YEAR  $_per[3]
setenv RUN_MONTHS "$_per[4-]"
if ( $RUN_SDATE / 1000 != $RUN_EDATE / 1000 ) then
  echo "ERROR: run period $RUN_SDATE - $RUN_EDATE crosses a year; set SMK_PERIOD (see directory_definitions.csh)"; exit 1
endif
echo "Run period: $RUN_SDATE - $RUN_EDATE (BASE_YEAR $BASE_YEAR, months: $RUN_MONTHS)"
