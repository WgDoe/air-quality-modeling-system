#!/bin/bash

# ============================================================
# NCEP ADP Global Surface Observations (ds461.0, little_r) Download Script
#
# ds461.0 little_r:
#   - global surface observations (SYNOP, METAR, ship, buoy ...)
#   - 6-hour interval (00, 06, 12, 18 UTC), about 145 MB per file
#   - used by OBSGRID (surface analysis -> wrfsfdda, PX soil nudging)
#
# For each analysis time this script:
#   1) downloads the global file into tmp/
#   2) cuts it to the BUSAN EASTASIA 27KM domain (+ 5 deg margin)
#      with OBSGRID/util/window_obs.exe (lat 15~60, lon 85~165)
#   3) saves the cut file as EASTASIA/YYYY/MM/SURFACE_OBS_YYYYMMDDHH
#      (':' in the original name is replaced by '_' so that the file
#       can be copied to a Windows (NTFS) external disk)
#   4) deletes the global file
#
# Usage:
#   ./download_sfcobs.sh YYYYMMDD   YYYYMMDD     (whole days: start 00 UTC ~ end 18 UTC)
#   ./download_sfcobs.sh YYYYMMDDHH YYYYMMDDHH   (exact analysis times)
#
# Example:
#   ./download_sfcobs.sh 20251220 20260201       (2025-12-20 00 ~ 2026-02-01 18 UTC)
#   ./download_sfcobs.sh 2026010100 2026010118
#
# Data directory:
#   /home/woogon/CMAQ_MODEL/DATA/MET/OBS/SFC_LITTLE_R/EASTASIA/YYYY/MM/
# Log:
#   /home/woogon/CMAQ_MODEL/DATA/MET/OBS/SFC_LITTLE_R/logs/
# ============================================================

set -e

BASE_DIR="/home/woogon/CMAQ_MODEL/DATA/MET/OBS/SFC_LITTLE_R"
OUT_BASE="${BASE_DIR}/EASTASIA"
TMP_DIR="${BASE_DIR}/tmp"
LOG_DIR="${BASE_DIR}/logs"

WINDOW_EXE="/home/woogon/CMAQ_MODEL/OBSGRID/util/window_obs.exe"

BASE_URL="https://osdf-director.osg-htc.org/ncar/gdex/d461000/little_r"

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
    echo "  $0 20251220 20260201"
    echo "  $0 2026010100 2026010118"
    echo
    exit 1
fi

if [ ! -x "$WINDOW_EXE" ]; then
    echo "ERROR: $WINDOW_EXE not found. Compile window_obs first."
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

# 관측 파일 시각(00/06/12/18 UTC)만 허용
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


mkdir -p "$OUT_BASE" "$TMP_DIR" "$LOG_DIR"

LOG="${LOG_DIR}/download_sfcobs_${START}_${END}.log"

# 실행마다 따로 쓰는 작업 폴더 (fort.10 / fort.11 충돌 방지), 끝나면 지움
WORK=$(mktemp -d "${TMP_DIR}/run_XXXXXX")
trap 'rm -rf "$WORK"' EXIT


echo
echo "============================================================"
echo " NCEP ADP SURFACE OBS (ds461.0 little_r) DOWNLOAD + WINDOW"
echo "============================================================"
echo " Start  : $START UTC"
echo " End    : $END UTC"
echo " Output : $OUT_BASE"
echo " Window : lat 15~60, lon 85~165 (window_obs.exe)"
echo " Log    : $LOG"
echo "============================================================"
echo

echo "# $(date '+%Y-%m-%d %H:%M:%S') start $START end $END" >> "$LOG"
echo "# time        global_obs  kept_obs  kept_size(bytes)" >> "$LOG"


# ------------------------------------------------------------
# Download every 6 hours
# ------------------------------------------------------------

while [ "$CURRENT" -le "$END_SEC" ]; do

    YYYY=$(date -u -d "@$CURRENT" +%Y)
    MM=$(date -u -d "@$CURRENT" +%m)
    DD=$(date -u -d "@$CURRENT" +%d)
    HH=$(date -u -d "@$CURRENT" +%H)

    YMDH="${YYYY}${MM}${DD}${HH}"

    OUTDIR="${OUT_BASE}/${YYYY}/${MM}"
    mkdir -p "$OUTDIR"

    OUTFILE="SURFACE_OBS_${YMDH}"
    URL="${BASE_URL}/${YYYY}/SURFACE_OBS:${YMDH}"
    GLOBAL="${WORK}/SURFACE_OBS_${YMDH}.global"

    echo "------------------------------------------------------------"
    echo "Time : $YMDH UTC"
    echo "Path : $OUTDIR/$OUTFILE"

    # 잘라낸 파일이 이미 있으면 건너뜀
    #   (잘라내기가 끝난 뒤에만 최종 이름으로 옮기므로, 있으면 완성된 파일이다)
    if [ -s "$OUTDIR/$OUTFILE" ]; then
        echo "Already done - skip"
        CURRENT=$((CURRENT + 21600))
        continue
    fi

    # 1) 전 세계 원본 받기
    #    GDEX/OSDF 요청 제한 대응: 실패하면 60초 쉬고 최대 5번 다시 시도
    OK=0
    for TRY in 1 2 3 4 5; do
        rm -f "$GLOBAL"
        if wget -q --show-progress -O "$GLOBAL" "$URL" && [ -s "$GLOBAL" ]; then
            OK=1
            break
        fi
        echo "Download failed (try $TRY/5). Waiting 60 s before retry..."
        sleep 60
    done

    if [ "$OK" -ne 1 ]; then
        echo "ERROR: Failed to download SURFACE_OBS:${YMDH} after 5 tries."
        echo "Wait a while, then run the same command again (finished times are skipped)."
        echo "$YMDH  DOWNLOAD_FAILED" >> "$LOG"
        exit 1
    fi

    NGLOBAL=$(grep -c "FM-" "$GLOBAL" || true)
    if [ "$NGLOBAL" -eq 0 ]; then
        echo "ERROR: Downloaded file has no observations (not little_r?): $URL"
        echo "$YMDH  NOT_LITTLE_R" >> "$LOG"
        exit 1
    fi

    # 2) 도메인 범위로 잘라내기 (window_obs: fort.10 읽고 fort.11 씀)
    ( cd "$WORK" && rm -f fort.10 fort.11 && ln -s "$GLOBAL" fort.10 && "$WINDOW_EXE" )

    NKEPT=$(grep -c "FM-" "$WORK/fort.11" 2>/dev/null || true)
    if [ ! -s "$WORK/fort.11" ] || [ "${NKEPT:-0}" -eq 0 ]; then
        echo "ERROR: window_obs produced no observations for $YMDH"
        echo "$YMDH  WINDOW_FAILED" >> "$LOG"
        exit 1
    fi

    # 3) 보관 폴더로 옮기기 (임시 이름으로 옮긴 뒤 최종 이름으로 바꿈)
    mv "$WORK/fort.11" "$OUTDIR/${OUTFILE}.part"
    mv "$OUTDIR/${OUTFILE}.part" "$OUTDIR/$OUTFILE"
    KSIZE=$(stat -c %s "$OUTDIR/$OUTFILE")

    # 4) 전 세계 원본 지우기
    rm -f "$WORK/fort.10" "$GLOBAL"

    echo "Obs  : global $NGLOBAL -> kept $NKEPT ($KSIZE bytes)"
    printf "%s  %10s  %8s  %s\n" "$YMDH" "$NGLOBAL" "$NKEPT" "$KSIZE" >> "$LOG"

    sleep 5

    CURRENT=$((CURRENT + 21600))

done


echo
echo "============================================================"
echo " Surface obs download completed."
echo "============================================================"
echo
echo "# $(date '+%Y-%m-%d %H:%M:%S') completed" >> "$LOG"


# ------------------------------------------------------------
# Summary of files in the requested period
# ------------------------------------------------------------

NFILE=0
CUR=$(date -d "$START_DATE" +%s)
while [ "$CUR" -le "$END_SEC" ]; do
    F="${OUT_BASE}/$(date -u -d "@$CUR" +%Y/%m)/SURFACE_OBS_$(date -u -d "@$CUR" +%Y%m%d%H)"
    [ -s "$F" ] && NFILE=$((NFILE + 1))
    CUR=$((CUR + 21600))
done
NEXPECT=$(( (END_SEC - $(date -d "$START_DATE" +%s)) / 21600 + 1 ))

echo " Files in period : $NFILE / $NEXPECT"
echo " Log             : $LOG"
echo
