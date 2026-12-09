#!/usr/bin/env python3
# ============================================================
# CAMS Global Atmospheric Composition Forecast Download Script
#   (27KM EASTASIA 도메인 CMAQ 초기·경계조건용)
#
# CAMS (ADS: cams-global-atmospheric-composition-forecasts):
#   - 0.4 degree x 0.4 degree, 00 UTC 예보 (3시간 간격), GRIB
#   - 모델층 40~137 (지면 ~ 약 28 hPa; CMAQ 상단 100 hPa는 60층 부근)
#   - 영역: N 55, W 90, S 18, E 162 (27KM EASTASIA 영역 + 1도 이상 여유)
#   - 변수: 지면기압 + 가스 14종 + 에어로졸 16종
#
# Usage:
#   ./download_cams.py YYYYMMDD   YYYYMMDD     (모델 실행 날짜: 시작일 00 UTC ~ 종료일 다음날 00 UTC)
#   ./download_cams.py YYYYMMDDHH YYYYMMDDHH   (정확한 시각, 3시간 간격으로 바깥쪽 맞춤)
#
# Example:
#   ./download_cams.py 20260831 20260901       (2026-08-31 00 ~ 2026-09-02 00 UTC)
#
# 요청 방식 (ADS 대기열이 길어 요청 수를 줄이는 것이 핵심):
#   - 필요한 (변수, 시각) 중 이미 받은 것은 파일을 읽어 확인하고 빼고 요청한다.
#   - 모델층 변수는 ADS 한도(요청당 10,000 필드 = 변수 x 98층 x 시각) 안에서 여러 개를 묶는다.
#     하루(0~21시간) 기준 요청 4개: 지면기압 1 + 모델층 3.
#   - 각 날짜는 그날 00 UTC 예보의 0~21시간을 쓰고, 기간 끝 시각(다음날 00 UTC)은
#     전날 예보의 24시간으로 받는다 (별도 요청을 만들지 않기 위해).
#   - ECMWF 안내에 따라 요청은 하나씩 순서대로 보낸다 (병렬 실행 금지).
#
# Data directory:
#   /home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/YYYY/MM/   (YYYY/MM = 예보 시작 날짜)
#   cams_fc_YYYYMMDD00_sfc[_NN].grib  : 지면기압
#   cams_fc_YYYYMMDD00_ml_NN.grib     : 모델층 변수 묶음
#   (이전 방식 파일 cams_fc_YYYYMMDD00[_f00]_<gas|aer>_<변수>.grib 도 그대로 인식해 다시 받지 않음)
#
# 필요: ~/.cdsapirc (ADS API 토큰), python3 cdsapi, eccodes
# 중단되면 같은 명령을 다시 실행하면 된다 (받은 자료는 건너뜀).
# 요청 계획만 보기: CAMS_DRYRUN=1 ./download_cams.py 20260831 20260901
# ============================================================
import glob
import os
import sys
import time
from datetime import datetime, timedelta

import cdsapi
import eccodes

BASE_DIR = "/home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA"
DATASET = "cams-global-atmospheric-composition-forecasts"
AREA = [55, 90, 18, 162]                      # N, W, S, E
LEVELS = [str(i) for i in range(40, 138)]     # model levels 40-137
MAX_FIELDS = 9800                             # ADS limit 10,000 fields per request
PAUSE = 30                                    # seconds between requests

# ADS variable name -> GRIB shortName (확인: 2026-08-31 파일)
SFC = {"surface_pressure": "sp"}
ML = {
    "ozone": "go3", "carbon_monoxide": "co", "nitrogen_monoxide": "no",
    "nitrogen_dioxide": "no2", "nitric_acid": "hno3", "sulphur_dioxide": "so2",
    "formaldehyde": "hcho", "hydrogen_peroxide": "h2o2", "peroxyacetyl_nitrate": "pan",
    "ethane": "c2h6", "propane": "c3h8", "isoprene": "c5h8", "methane": "ch4_c",
    "hydrogen_chloride": "hcl",
    "sulphate_aerosol_mixing_ratio": "aermr11",
    "nitrate_fine_mode_aerosol_mass_mixing_ratio": "aermr16",
    "nitrate_coarse_mode_aerosol_mass_mixing_ratio": "aermr17",
    "ammonium_aerosol_mass_mixing_ratio": "aermr18",
    "hydrophilic_organic_matter_aerosol_mixing_ratio": "aermr07",
    "hydrophobic_organic_matter_aerosol_mixing_ratio": "aermr08",
    "hydrophilic_black_carbon_aerosol_mixing_ratio": "aermr09",
    "hydrophobic_black_carbon_aerosol_mixing_ratio": "aermr10",
    "anthropogenic_secondary_organic_aerosol_mass_mixing_ratio": "aermr20",
    "biogenic_secondary_organic_aerosol_mass_mixing_ratio": "aermr19",
    "dust_aerosol_0.03-0.55um_mixing_ratio": "aermr04",
    "dust_aerosol_0.55-0.9um_mixing_ratio": "aermr05",
    "dust_aerosol_0.9-20um_mixing_ratio": "aermr06",
    "sea_salt_aerosol_0.03-0.5um_mixing_ratio": "aermr01",
    "sea_salt_aerosol_0.5-5um_mixing_ratio": "aermr02",
    "sea_salt_aerosol_5-20um_mixing_ratio": "aermr03",
}


def usage():
    print("Usage:\n"
          "  download_cams.py YYYYMMDD   YYYYMMDD     (model days: start 00 UTC ~ day after end 00 UTC)\n"
          "  download_cams.py YYYYMMDDHH YYYYMMDDHH   (exact times, rounded outward to 3 h)\n"
          "Example:\n"
          "  download_cams.py 20260831 20260901")
    sys.exit(1)


def parse(arg, is_end):
    try:
        if len(arg) == 8:
            t = datetime.strptime(arg, "%Y%m%d")
            return t + timedelta(days=1) if is_end else t
        if len(arg) == 10:
            t = datetime.strptime(arg, "%Y%m%d%H")
            if is_end:
                return t + timedelta(hours=(-t.hour) % 3)
            return t - timedelta(hours=t.hour % 3)
    except ValueError:
        pass
    print(f"ERROR: Date format must be YYYYMMDD or YYYYMMDDHH (valid date): {arg}")
    sys.exit(1)


def inventory(run_dates):
    """(shortName, valid time) -> number of levels already on disk."""
    have = {}
    for d in run_dates:
        for fn in glob.glob(os.path.join(BASE_DIR, f"{d:%Y}", f"{d:%m}", f"cams_fc_{d:%Y%m%d}00_*.grib")):
            with open(fn, "rb") as f:
                while True:
                    h = eccodes.codes_grib_new_from_file(f, headers_only=True)
                    if h is None:
                        break
                    sn = eccodes.codes_get(h, "shortName")
                    vt = datetime.strptime(f"{eccodes.codes_get(h, 'validityDate')}"
                                           f"{eccodes.codes_get(h, 'validityTime'):04d}", "%Y%m%d%H%M")
                    have[(sn, vt)] = have.get((sn, vt), 0) + 1
                    eccodes.codes_release(h)
    return have


def next_name(outdir, d, kind):
    base = os.path.join(outdir, f"cams_fc_{d:%Y%m%d}00_{kind}")
    if kind == "sfc" and not os.path.exists(base + ".grib"):
        return base + ".grib"
    n = 1
    while os.path.exists(f"{base}_{n:02d}.grib"):
        n += 1
    return f"{base}_{n:02d}.grib"


def main():
    if len(sys.argv) != 3:
        usage()
    start, end = parse(sys.argv[1], False), parse(sys.argv[2], True)
    if start > end:
        print("ERROR: START time is later than END time.")
        sys.exit(1)

    times = []
    t = start
    while t <= end:
        times.append(t)
        t += timedelta(hours=3)

    def run_of(t):  # (run date, lead hour)
        if t == end and t.hour == 0 and t > start:
            return (t - timedelta(days=1)).date(), 24
        return t.date(), t.hour

    run_dates = sorted({run_of(t)[0] for t in times} | {t.date() for t in times})
    have = inventory(run_dates)

    # missing (variable, run) -> leads
    todo = {}   # (kind, run date, leads tuple) -> [ads names]
    n_missing = 0
    for kind, table, nlev in (("sfc", SFC, 1), ("ml", ML, len(LEVELS))):
        for ads, sn in table.items():
            per_run = {}
            for t in times:
                if have.get((sn, t), 0) >= nlev:
                    continue
                r, lead = run_of(t)
                per_run.setdefault(r, set()).add(lead)
                n_missing += 1
            for r, leads in per_run.items():
                todo.setdefault((kind, r, tuple(sorted(leads))), []).append(ads)

    def cap(kind, leads):  # variables per request within the ADS field limit
        return max(1, MAX_FIELDS // (len(leads) * (len(LEVELS) if kind == "ml" else 1)))

    requests = []
    for (kind, r, leads), names in sorted(todo.items()):
        step = cap(kind, leads)
        for i in range(0, len(names), step):
            requests.append([kind, r, leads, names[i:i + step]])
    # 남는 자리 채우기: 시각이 더 많은 요청(상위 집합)에 작은 요청을 합쳐 요청 수를 줄인다
    merged = True
    while merged:
        merged = False
        for a in sorted(requests, key=lambda q: len(q[3])):
            for b in requests:
                if b is a or b[0] != a[0] or b[1] != a[1] or not set(a[2]) <= set(b[2]):
                    continue
                if len(a[3]) + len(b[3]) <= cap(b[0], b[2]):
                    b[3] = b[3] + a[3]
                    requests.remove(a)
                    merged = True
                    break
            if merged:
                break
    requests = [tuple(q) for q in requests]

    print("=" * 60)
    print(" CAMS FORECAST DOWNLOAD (EASTASIA)")
    print("=" * 60)
    print(f" Start : {start:%Y-%m-%d %H} UTC")
    print(f" End   : {end:%Y-%m-%d %H} UTC")
    print(f" Base  : {BASE_DIR}")
    print(f" Missing (variable, time) pairs: {n_missing}")
    print(f" Requests: {len(requests)}")
    for kind, r, leads, names in requests:
        print(f"   {r:%Y-%m-%d} 00 UTC run, {kind}, lead {leads[0]}-{leads[-1]} h ({len(leads)}), {len(names)} var")
    print("=" * 60, flush=True)
    if os.environ.get("CAMS_DRYRUN"):
        print(" CAMS_DRYRUN set: plan only, nothing requested.")
        return

    c = cdsapi.Client(quiet=True, progress=False)
    for i, (kind, r, leads, names) in enumerate(requests, 1):
        outdir = os.path.join(BASE_DIR, f"{r:%Y}", f"{r:%m}")
        os.makedirs(outdir, exist_ok=True)
        fn = next_name(outdir, r, kind)
        req = {"variable": names, "date": [f"{r:%Y-%m-%d}/{r:%Y-%m-%d}"], "time": ["00:00"],
               "leadtime_hour": [str(h) for h in leads], "type": ["forecast"],
               "data_format": "grib", "area": AREA}
        nexp = len(names) * len(leads)
        if kind == "ml":
            req["model_level"] = LEVELS
            nexp *= len(LEVELS)
        for attempt in range(1, 6):
            try:
                t0 = time.time()
                print(f"[{time.strftime('%m-%d %H:%M:%S')}] request {i}/{len(requests)} -> "
                      f"{os.path.basename(fn)} ({len(names)} var, {nexp} fields, try {attempt})", flush=True)
                c.retrieve(DATASET, req, fn + ".part")
                os.rename(fn + ".part", fn)
                with open(fn, "rb") as f:
                    nmsg = eccodes.codes_count_in_file(f)
                flag = "OK" if nmsg == nexp else f"WARNING: expected {nexp} messages"
                print(f"   done {os.path.getsize(fn) / 1e6:.1f} MB, {nmsg} messages, "
                      f"{(time.time() - t0) / 60:.0f} min  {flag}", flush=True)
                break
            except Exception as e:
                print(f"   failed: {e}", flush=True)
                if os.path.exists(fn + ".part"):
                    os.remove(fn + ".part")
                time.sleep(60)
        else:
            print(f"ERROR: Failed request {i} after 5 tries.")
            print("Wait a while, then run the same command again (finished data are skipped).")
            sys.exit(1)
        if i < len(requests):
            time.sleep(PAUSE)

    print("=" * 60)
    print(" CAMS download completed.")
    print("=" * 60, flush=True)


if __name__ == "__main__":
    main()
