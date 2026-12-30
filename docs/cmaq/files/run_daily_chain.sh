#!/bin/bash
# =====================================================================
# Busan CASE 202601: daily chaining of CCTM over the 4 nested domains (2026-12-31 revision)
#   for each day:  27KM CCTM
#                  -> 09KM (ICON on the first day) BCON -> 09KM CCTM
#                  -> 03KM (ICON on the first day) BCON -> 03KM CCTM
#                  -> 01KM (ICON on the first day) BCON -> 01KM CCTM
#   27KM ICON/BCON are made beforehand from CAMS (cams2cmaq_icbc.py).
#   Status: 27KM first-day CCTM completed (server record); full chain / day 2 still pending.
#   This revised wrapper has not yet been tested on the modeling server.
#
# Checks after each step (stop on failure; a retry may remove partial output)
#   ICON : exit code, 1 record at CASE first day 01:00
#   BCON : exit code, first day 24 records 01:00 ~ next 00:00; later days 25 records 00:00 ~ next 00:00
#          and the 00:00 record equals the last record of the previous day file (bcon_add_00z.py)
#   CCTM : 4 PE logs "PROGRAM COMPLETED SUCCESSFULLY"; CGRID, MSOILOUT readable (MEDIA_CONC only
#          when CTM_ABFLUX or CTM_HGBIDI is Y in run_cctm_busan.csh: CCTM writes it only then);
#          ACONC with the expected hours (23 on the first day, 24 later) starting at the right hour;
#          AELMO and DUSTEMIS readable with that many hours (+1 allowed);
#          parent CONC 24/25 records from first hour through next 00 UTC for nested IC/BC
#
# Output kept (per domain and day; ACONC/AELMO/DUSTEMIS(+DRYDEP/WETDEP1 for 01KM) compressed to
# netCDF-4 lossless; the compressed copy replaces the original only after TFLAG/variables/values match)
#   27/09/03KM : ACONC, AELMO, DUSTEMIS, BUDGET(txt), LOGS
#   01KM       : ACONC, AELMO, DUSTEMIS, DRYDEP, WETDEP1, BUDGET(txt), LOGS
# Removed only when the whole day (all 4 domains) has finished, and only with KEEP_ALL=0:
#   CONC (3-D) of all domains for that day, DRYDEP/WETDEP1 of 27/09/03KM for that day,
#   nested BCON of the previous day, restart files (CGRID/MEDIA_CONC/MSOILOUT) of the previous day
#
# Each finished step is written to CCTM/chain_done.txt ("DATE GRID step"); a rerun continues
# from the first step not done. A CCTM day whose outputs already pass the checks (e.g. a run that
# finished but whose chain stopped afterwards) is adopted without rerunning. A lock file prevents
# two chains on the same CASE.
# History: 2026-12-30 first revision; 2026-12-31 MEDIA_CONC check only with ABFLUX/HGBIDI (the
#          12/20 27KM run stopped on this), adopt valid CCTM outputs on rerun;
#          accept whitespace/quoted flags and check parent CONC before nested IC/BC.
#
# Usage (from CMAQ/scripts):
#   KEEP_ALL=1 ./run_daily_chain.sh 2025-12-20 2025-12-20   # first tests: nothing deleted
#   ./run_daily_chain.sh --clean 2025-12-20                 # tidy a finished day afterwards
#   ./run_daily_chain.sh                                    # first unfinished day ~ CASE_END
#   ./run_daily_chain.sh 2025-12-22 2025-12-31              # a given period
# Needs in this folder: run_cctm_busan.csh (mk_cctm_px.py), run_icon_busan.csh and
#   run_bcon_busan.csh (mk_icbc_px.py), bcon_add_00z.py; nccopy on PATH when COMPRESS=1
# =====================================================================
set -u
C=/home/woogon/CMAQ_MODEL/CASES/BUSAN/202601/CMAQ
CASE_START=2025-12-20
CASE_END=2026-01-31
MIN_FREE_GB=${MIN_FREE_GB:-30}   # stop before a step if /home has less free space than this
COMPRESS=${COMPRESS:-1}          # 1: compress kept outputs (lossless netCDF-4)
KEEP_ALL=${KEEP_ALL:-0}          # 1: delete nothing (first tests); tidy later with --clean
TAG=v55_gcc_BUSAN
GRIDS="27KM 09KM 03KM 01KM"

cd $C/scripts || exit 1
unset TEST1H                     # never let the 1-hour test switch reach a real run
LOGD=$C/CCTM/chain_logs; mkdir -p $LOGD
STATE=$C/CCTM/chain_done.txt; touch $STATE

ymd()    { date -ud "$1" +%Y%m%d; }
yj()     { date -ud "$1" +%Y%j; }
isdone() { grep -qx "$1 $2 $3" $STATE; }
mark()   { echo "$1 $2 $3" >> $STATE; }
parent() { case $1 in 09KM) echo 27KM;; 03KM) echo 09KM;; 01KM) echo 03KM;; esac; }
say()    { echo "=== $(date '+%m-%d %H:%M:%S') $*"; }
stop()   { say "STOP-ERROR $*"; echo "##### ALL DONE (stopped: $*)"; exit 1; }
freegb() { df -BG --output=avail /home | tail -1 | tr -dc 0-9; }

# ---- netCDF checks (python): rec FILE N SDATE STIME [EDATE ETIME] | nrec FILE N1 N2 | z00 PREV CUR | same ORIG COPY
nccheck() {
python3 - "$@" <<'PY'
import sys
import numpy as np
from netCDF4 import Dataset
m, a = sys.argv[1], sys.argv[2:]
try:
    if m == 'rec':
        d = Dataset(a[0]); t = d['TFLAG'][:, 0, :]; n = t.shape[0]
        ok = n == int(a[1]) and (int(t[0, 0]), int(t[0, 1])) == (int(a[2]), int(a[3]))
        if len(a) > 4:
            ok = ok and (int(t[-1, 0]), int(t[-1, 1])) == (int(a[4]), int(a[5]))
        msg = f"n={n} first={int(t[0,0])}:{int(t[0,1]):06d} last={int(t[-1,0])}:{int(t[-1,1]):06d}"
    elif m == 'nrec':
        n = Dataset(a[0])['TFLAG'].shape[0]; ok = int(a[1]) <= n <= int(a[2]); msg = f"n={n}"
    elif m == 'z00':
        p, c = Dataset(a[0]), Dataset(a[1]); vs = [v for v in c.variables if v != 'TFLAG']
        ok = all(np.array_equal(np.asarray(p[v][-1]), np.asarray(c[v][0])) for v in vs)
        msg = f"00z record equals previous last record for {len(vs)} variables: {ok}"
    elif m == 'same':
        o, c = Dataset(a[0]), Dataset(a[1])
        ok = list(o.variables) == list(c.variables) and np.array_equal(o['TFLAG'][:], c['TFLAG'][:]) \
             and all(np.array_equal(np.asarray(o[v][:]), np.asarray(c[v][:])) for v in o.variables)
        msg = f"copy identical: {ok}"
    else:
        ok, msg = False, 'unknown mode'
except Exception as e:
    ok, msg = False, f"read error: {e}"
print(msg)
sys.exit(0 if ok else 1)
PY
}

squeeze() {   # compress one file in place, replace only if the copy is identical
  local f=$1
  [ "$COMPRESS" = 1 ] && [ -s "$f" ] || return 0
  if nccopy -k nc4 -d 4 -s "$f" "$f.nc4tmp" && nccheck same "$f" "$f.nc4tmp" > /dev/null; then
    mv -f "$f.nc4tmp" "$f"
  else
    rm -f "$f.nc4tmp"; say "WARNING compress skipped (original kept): $f"
  fi
}

media_required() {  # literal flags in the generated C shell script
  grep -Eq "^[[:blank:]]*setenv[[:blank:]]+CTM_(ABFLUX|HGBIDI)[[:blank:]]+(Y|'Y'|\"Y\")([[:blank:]]|[;#]|$)" "$C/scripts/run_cctm_busan.csh"
}

parent_conc_ok() {  # date grid: exact IOAPI time span needed by nested ICON/BCON
  local D=$1 G=$2 Y=$(ymd "$1") J=$(yj "$1") NJ=$(yj "$1 +1 day") N ST
  if [ "$D" = "$CASE_START" ]; then N=24; ST=10000; else N=25; ST=0; fi
  nccheck rec "$C/CCTM/$G/CCTM_CONC_${TAG}_${G}_${Y}.nc" "$N" "$J" "$ST" "$NJ" 0
}

cctm_ok() {   # date grid : PE logs, restart files, hourly outputs
  local D=$1 G=$2 Y=$(ymd $1) J=$(yj $1) O=$C/CCTM/$2 H ST
  local n=$(grep -l "PROGRAM COMPLETED SUCCESSFULLY" $O/LOGS/CTM_LOG_00?.${TAG}_${G}_${Y} 2>/dev/null | wc -l)
  [ "$n" -eq 4 ] || { say "CCTM check: $n of 4 PE logs completed"; return 1; }
  local RST="CGRID MSOILOUT"
  if media_required; then RST="$RST MEDIA_CONC"; fi
  for k in $RST; do
    nccheck nrec $O/CCTM_${k}_${TAG}_${G}_${Y}.nc 1 1 > /dev/null || { say "CCTM check: $k missing/unreadable"; return 1; }
  done
  if [ $D = $CASE_START ]; then H=23; ST=10000; else H=24; ST=0; fi
  nccheck rec $O/CCTM_ACONC_${TAG}_${G}_${Y}.nc $H $J $ST || { say "CCTM check: ACONC hours"; return 1; }
  for k in AELMO DUSTEMIS; do
    nccheck nrec $O/CCTM_${k}_${TAG}_${G}_${Y}.nc $H $((H+1)) > /dev/null || { say "CCTM check: $k hours"; return 1; }
  done
  if [ "$G" != 01KM ]; then
    parent_conc_ok "$D" "$G" || { say "CCTM check: parent CONC time span"; return 1; }
  fi
}

cleanup_day() {   # date : tidy a day whose 4 domains are all done
  local D=$1 Y=$(ymd $1) PY=$(date -ud "$1 -1 day" +%Y%m%d) G
  for G in $GRIDS; do isdone $D $G cctm || { say "clean $D skipped: $G not done"; return 1; }; done
  for G in $GRIDS; do
    rm -f $C/CCTM/$G/CCTM_CONC_${TAG}_${G}_${Y}.nc
    [ $G != 01KM ] && rm -f $C/CCTM/$G/CCTM_{DRYDEP,WETDEP1}_${TAG}_${G}_${Y}.nc
    rm -f $C/CCTM/$G/CCTM_{CGRID,MEDIA_CONC,MSOILOUT}_${TAG}_${G}_${PY}.nc
    [ $G != 27KM ] && rm -f $C/ICBC/$G/BCON_regrid_${G}_${PY}.nc
  done
  mark $D ALL clean; say "$D cleaned (free $(freegb)G)"
}

# ---- one chain per CASE
exec 9> $C/CCTM/chain.lock
flock -n 9 || { echo "Another run_daily_chain.sh is running for this CASE (lock $C/CCTM/chain.lock)"; exit 1; }

# ---- clean-only mode
if [ "${1:-}" = "--clean" ]; then
  [ -n "${2:-}" ] || { echo "Usage: $0 --clean YYYY-MM-DD"; exit 1; }
  cleanup_day $2; exit $?
fi

# ---- preflight
for f in run_cctm_busan.csh run_icon_busan.csh run_bcon_busan.csh; do [ -x $f ] || stop "missing or not executable: $f"; done
[ -r run_cctm_busan.csh ] || stop "unreadable run_cctm_busan.csh"
[ -s bcon_add_00z.py ] || stop "missing bcon_add_00z.py"
[ "$COMPRESS" = 1 ] && ! command -v nccopy > /dev/null && stop "nccopy not found (or set COMPRESS=0)"
python3 -c "import netCDF4, numpy" || stop "python3 netCDF4/numpy not available"

# ---- start date: argument, or the first day whose 01KM CCTM is not done
S=${1:-}
E=${2:-$CASE_END}
if [ -z "$S" ]; then
  S=$CASE_START
  while isdone $S 01KM cctm; do S=$(date -ud "$S +1 day" +%F); done
fi
say "chain $S ~ $E  KEEP_ALL=$KEEP_ALL COMPRESS=$COMPRESS  (state $STATE)"

D=$S
while [ $(ymd $D) -le $(ymd $E) ]; do
  Y=$(ymd $D); J=$(yj $D); PY=$(date -ud "$D -1 day" +%Y%m%d); NJ=$(yj "$D +1 day")
  for G in $GRIDS; do
    if isdone $D $G cctm; then say "$D $G skip(done)"; continue; fi
    F=$(freegb); [ $F -lt $MIN_FREE_GB ] && stop "disk ${F}G < ${MIN_FREE_GB}G before $D $G"

    # ---- nested domains: IC (first day) and BC from the parent CONC of this day
    if [ $G != 27KM ]; then
      # A parent marked done may have been cleaned or manually moved; do not run regrid
      # without its valid CONC. Stop rather than silently changing existing state.
      if ! isdone "$D" "$G" bcon || { [ "$D" = "$CASE_START" ] && ! isdone "$D" "$G" icon; }; then
        P=$(parent "$G")
        parent_conc_ok "$D" "$P" || stop "parent CONC $P $D missing/invalid for $G; restore it before retrying"
      fi
      if [ $D = $CASE_START ] && ! isdone $D $G icon; then
        say "$D $G ICON start"
        GRID=$G START_DATE=$D END_DATE=$D ./run_icon_busan.csh > $LOGD/icon_${G}_${Y}.log 2>&1; rc=$?
        [ $rc -eq 0 ] || stop "ICON $G $D exit=$rc (see $LOGD/icon_${G}_${Y}.log)"
        nccheck rec $C/ICBC/$G/ICON_regrid_${G}_${Y}01.nc 1 $J 10000 || stop "ICON $G $D record check"
        mark $D $G icon
      fi
      if ! isdone $D $G bcon; then
        say "$D $G BCON start"
        GRID=$G START_DATE=$D END_DATE=$D ./run_bcon_busan.csh > $LOGD/bcon_${G}_${Y}.log 2>&1; rc=$?
        [ $rc -eq 0 ] || stop "BCON $G $D exit=$rc (see $LOGD/bcon_${G}_${Y}.log)"
        B=$C/ICBC/$G/BCON_regrid_${G}_${Y}.nc
        if [ $D = $CASE_START ]; then
          nccheck rec $B 24 $J 10000 $NJ 0 || stop "BCON $G $D record check"
        else
          nccheck rec $B 25 $J 0 $NJ 0 || stop "BCON $G $D record check"
          nccheck z00 $C/ICBC/$G/BCON_regrid_${G}_${PY}.nc $B || stop "BCON $G $D 00 UTC record check"
        fi
        mark $D $G bcon
      fi
    fi

    # ---- CCTM for this domain and day: adopt outputs that already pass the checks,
    #      otherwise remove partial output of this day and run
    if cctm_ok $D $G > /dev/null 2>&1; then
      say "$D $G CCTM outputs found and valid - adopted without rerun"
    else
      rm -f $C/CCTM/$G/CCTM_*_${TAG}_${G}_${Y}.nc $C/CCTM/$G/LOGS/CTM_LOG_00?.${TAG}_${G}_${Y}
      say "$D $G CCTM start (free ${F}G)"
      GRID=$G START_DATE=$D END_DATE=$D ./run_cctm_busan.csh > $LOGD/cctm_${G}_${Y}.log 2>&1
      cctm_ok $D $G || stop "CCTM $G $D (see $LOGD/cctm_${G}_${Y}.log)"
      say "$D $G CCTM done ($(grep -m1 'Total Time' $LOGD/cctm_${G}_${Y}.log | tr -s ' '))"
    fi

    # ---- compress kept outputs of this domain and day
    KEEP="ACONC AELMO DUSTEMIS"; [ $G = 01KM ] && KEEP="$KEEP DRYDEP WETDEP1"
    for k in $KEEP; do squeeze $C/CCTM/$G/CCTM_${k}_${TAG}_${G}_${Y}.nc; done
    mark $D $G cctm
  done
  say "$D all domains done (free $(freegb)G)"
  if [ "$KEEP_ALL" = 1 ]; then say "$D kept (KEEP_ALL=1); tidy later: $0 --clean $D"; else cleanup_day $D; fi
  D=$(date -ud "$D +1 day" +%F)
done
echo "##### ALL DONE $(date)"
