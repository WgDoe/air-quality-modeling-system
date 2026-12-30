#!/bin/csh -f
#=======================================================================
#  run_mcip_busan.csh
#  MCIP (CMAQ v5.5) run script for BUSAN 4-nest system (27/9/3/1 km)
#
#  Usage :  ./run_mcip_busan.csh <dom> <start> <end>
#             dom   : d01=27KM, d02=09KM, d03=03KM, d04=01KM
#             start : first MCIP hour [UTC], YYYY-MM-DD-HH
#             end   : last  MCIP hour [UTC], YYYY-MM-DD-HH
#           e.g.  ./run_mcip_busan.csh d01 2025-12-20-01 2026-02-01-18
#
#           Output stamp (MCIPSTAMP for CCTM/ICON/BCON/SMOKE) = start as
#           YYYYMMDDHH, e.g. METCRO3D_27KM.2025122001.nc
#           Log : MCIP/<GRID>/mcip_<dom>_<stamp>.log
#           DRYRUN=1 ./run_mcip_busan.csh ...  -> only prints the wrfout
#           file list and the window, does not run MCIP.
#
#  Input :  all wrfout_<dom>_* files in CASE/WRF whose date (in the file
#           name) is between start-1day and end are passed to MCIP; MCIP
#           itself picks the requested hours.  Works with the 202601 file
#           names after the WRF restart (..._00:00:00 and ..._01:00:00).
#
#  Grid  :  Same CMAQ grids as the previous operational system
#           (coord. EASTASIA, LCC 30/60N, 126E, ref.lat 38N).
#  Layers:  all WRF layers are passed to CMAQ (no layer collapsing in MCIP 5.x).
#  WRF   :  202601 CASE uses PX LSM / ACM2 / PX sfclay; MCIP 5.5 reads the
#           PX fields (LAI_PX, VEGF_PX, soil) automatically from wrfout.
#  History: 2026-10-09 TEST_20260901 version (fixed period)
#           2026-12-24 202601 version: period and stamp from arguments,
#                      automatic wrfout file selection
#=======================================================================

set nonomatch

#-----------------------------------------------------------------------
# Case settings (edit here for a new case)
#-----------------------------------------------------------------------
set ROOT       = /home/woogon/CMAQ_MODEL
set CASE_DIR   = $ROOT/CASES/BUSAN/202601
set InMetDir   = $CASE_DIR/WRF
set InGeoDir   = $CASE_DIR/WPS
set ProgDir    = $ROOT/CMAQv5.5/PREP/mcip/src
set INTVL      = 60                        # [min]

#-----------------------------------------------------------------------
# Arguments
#-----------------------------------------------------------------------
if ( $#argv != 3 ) then
  echo "Usage: $0 d01|d02|d03|d04 YYYY-MM-DD-HH(start) YYYY-MM-DD-HH(end)"
  exit 1
endif
set DOM   = $argv[1]
set START = $argv[2]
set END   = $argv[3]

foreach t ( $START $END )
  if ( `echo $t | grep -cE '^[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{2}$'` != 1 ) then
    echo "Date must be YYYY-MM-DD-HH : $t"
    exit 1
  endif
end

set MCIP_START = ${START}:00:00.0000       # [UTC]
set MCIP_END   = ${END}:00:00.0000         # [UTC]
set DATE_TAG   = `echo $START | tr -d '-'` # YYYYMMDDHH, MCIPSTAMP
set SDAY       = `echo $START | cut -c1-10`
set EDAY       = `echo $END   | cut -c1-10`
set FDAY       = `date -u -d "$SDAY -1 day" +%Y-%m-%d`

#-----------------------------------------------------------------------
# Domain settings (window values derived from old GRIDDESC + namelist.wps)
#-----------------------------------------------------------------------
switch ( $DOM )
  case d01:
    set GridName = 27KM
    set X0 = 1 ; set Y0 = 1 ; set NCOLS = 174 ; set NROWS = 128
    breaksw
  case d02:
    set GridName = 09KM
    set X0 = 7 ; set Y0 = 7 ; set NCOLS = 67  ; set NROWS = 82
    breaksw
  case d03:
    set GridName = 03KM
    set X0 = 2 ; set Y0 = 2 ; set NCOLS = 83  ; set NROWS = 83
    breaksw
  case d04:
    set GridName = 01KM
    set X0 = 3 ; set Y0 = 1 ; set NCOLS = 78  ; set NROWS = 70
    breaksw
  default:
    echo "Unknown domain: $DOM  (use d01, d02, d03 or d04)"
    exit 1
endsw

set CoordName  = EASTASIA         # 16-character maximum
set APPL       = ${GridName}.${DATE_TAG}
set OutDir     = $CASE_DIR/MCIP/$GridName
set WorkDir    = $OutDir/work_${DATE_TAG}

#-----------------------------------------------------------------------
# wrfout files: file-name date between start-1day and end
#-----------------------------------------------------------------------
set InMetFiles = ( `ls $InMetDir/wrfout_${DOM}_* | awk -v s=$FDAY -v e=$EDAY '{n=split($0,a,"/"); d=substr(a[n],12,10); if (d>=s && d<=e) print}'` )

if ( $?DRYRUN ) then
  echo "=== DRYRUN $DOM ($GridName)  $MCIP_START -> $MCIP_END  stamp $DATE_TAG"
  echo "    window X0=$X0 Y0=$Y0 NCOLS=$NCOLS NROWS=$NROWS"
  echo "    $#InMetFiles wrfout files:"
  foreach f ( $InMetFiles )
    echo "      $f:t"
  end
  exit 0
endif

#-----------------------------------------------------------------------
# Re-run this script with its output going to the log file in OutDir
#-----------------------------------------------------------------------
if ( ! $?MCIP_LOGGING ) then
  setenv MCIP_LOGGING 1
  mkdir -p $OutDir
  set LogFile = $OutDir/mcip_${DOM}_${DATE_TAG}.log
  echo "MCIP $DOM ($GridName) $START -> $END running ... log: $LogFile"
  $0 $DOM $START $END >& $LogFile
  set rc = $status
  tail -n 3 $LogFile
  exit $rc
endif

# LANDUSEF is not in wrfout -> read fractional land use from geo_em
set IfGeo      = "T"
set InGeoFile  = $InGeoDir/geo_em.${DOM}.nc

#-----------------------------------------------------------------------
# User control options
#-----------------------------------------------------------------------
set LPV     = 0
set LWOUT   = 0
set LUVBOUT = 1
set IOFORM  = 1            # 1 = Models-3 I/O API
set BTRIM   = -1           # -1 = use window (X0, Y0, NCOLS, NROWS)
set LPRT_COL = 0
set LPRT_ROW = 0
set WRF_LC_REF_LAT = 38.0  # same as old system (GRIDDESC YCENT = 38)

#=======================================================================
# Set up and run MCIP.  Should not need to change anything below here.
#=======================================================================

set PROG = mcip

echo "=== MCIP $DOM ($GridName)  X0=$X0 Y0=$Y0 NCOLS=$NCOLS NROWS=$NROWS"
echo "=== period $MCIP_START -> $MCIP_END  stamp $DATE_TAG  ($#InMetFiles wrfout files)"
date

if ( $#InMetFiles == 0 ) then
  echo "No wrfout files for $DOM between $FDAY and $EDAY in $InMetDir"
  exit 1
endif

if ( ! -d $ProgDir ) then
  echo "No such program directory $ProgDir"
  exit 1
endif

if ( $IfGeo == "T" ) then
  if ( ! -f $InGeoFile ) then
    echo "No such input file $InGeoFile"
    exit 1
  endif
endif

if ( ! -f $ProgDir/${PROG}.exe ) then
  echo "Could not find ${PROG}.exe"
  exit 1
endif

mkdir -p $WorkDir
if ( $status != 0 ) then
  echo "Failed to make work directory, $WorkDir"
  exit 1
endif

cd $WorkDir

if ( $IfGeo == "T" ) then
  set InGeo = $InGeoFile
else
  set InGeo = "no_file"
endif

set FILE_GD  = $OutDir/GRIDDESC_${GridName}

#-----------------------------------------------------------------------
# Create namelist with user definitions.
#-----------------------------------------------------------------------

set Marker = "&END"

cat > $WorkDir/namelist.${PROG} << !

 &FILENAMES
  file_gd    = "$FILE_GD"
  file_mm    = "$InMetFiles[1]",
!

if ( $#InMetFiles > 1 ) then
  @ nn = 2
  while ( $nn <= $#InMetFiles )
    cat >> $WorkDir/namelist.${PROG} << !
               "$InMetFiles[$nn]",
!
    @ nn ++
  end
endif

if ( $IfGeo == "T" ) then
cat >> $WorkDir/namelist.${PROG} << !
  file_geo   = "$InGeo"
!
endif

cat >> $WorkDir/namelist.${PROG} << !
  ioform     =  $IOFORM
 $Marker

 &USERDEFS
  lpv        =  $LPV
  lwout      =  $LWOUT
  luvbout    =  $LUVBOUT
  mcip_start = "$MCIP_START"
  mcip_end   = "$MCIP_END"
  intvl      =  $INTVL
  coordnam   = "$CoordName"
  grdnam     = "$GridName"
  btrim      =  $BTRIM
  lprt_col   =  $LPRT_COL
  lprt_row   =  $LPRT_ROW
  wrf_lc_ref_lat = $WRF_LC_REF_LAT
 $Marker

 &WINDOWDEFS
  x0         =  $X0
  y0         =  $Y0
  ncolsin    =  $NCOLS
  nrowsin    =  $NROWS
 $Marker

!

#-----------------------------------------------------------------------
# Set links to FORTRAN units.
#-----------------------------------------------------------------------

rm -f fort.*
if ( -f $FILE_GD ) rm -f $FILE_GD

ln -s $FILE_GD                   fort.4
ln -s $WorkDir/namelist.${PROG}  fort.8

set NUMFIL = 0
foreach fil ( $InMetFiles )
  @ NN = $NUMFIL + 10
  ln -s $fil fort.$NN
  @ NUMFIL ++
end

#-----------------------------------------------------------------------
# Output file names
#-----------------------------------------------------------------------

setenv IOAPI_CHECK_HEADERS  T
setenv EXECUTION_ID         $PROG

setenv GRID_BDY_2D          $OutDir/GRIDBDY2D_${APPL}.nc
setenv GRID_CRO_2D          $OutDir/GRIDCRO2D_${APPL}.nc
setenv GRID_DOT_2D          $OutDir/GRIDDOT2D_${APPL}.nc
setenv MET_BDY_3D           $OutDir/METBDY3D_${APPL}.nc
setenv MET_CRO_2D           $OutDir/METCRO2D_${APPL}.nc
setenv MET_CRO_3D           $OutDir/METCRO3D_${APPL}.nc
setenv MET_DOT_3D           $OutDir/METDOT3D_${APPL}.nc
setenv LUFRAC_CRO           $OutDir/LUFRAC_CRO_${APPL}.nc
setenv SOI_CRO              $OutDir/SOI_CRO_${APPL}.nc
setenv MOSAIC_CRO           $OutDir/MOSAIC_CRO_${APPL}.nc

foreach f ( $GRID_BDY_2D $GRID_CRO_2D $GRID_DOT_2D $MET_BDY_3D \
            $MET_CRO_2D $MET_CRO_3D $MET_DOT_3D $LUFRAC_CRO \
            $SOI_CRO $MOSAIC_CRO $WorkDir/mcip.nc $WorkDir/mcip_bdy.nc )
  if ( -f $f ) rm -f $f
end

#-----------------------------------------------------------------------
# Execute MCIP.
#-----------------------------------------------------------------------

$ProgDir/${PROG}.exe

if ( $status == 0 ) then
  rm -f fort.*
  echo "=== MCIP $DOM ($GridName) $START -> $END finished normally"
  date
  exit 0
else
  echo "Error running $PROG"
  exit 1
endif
