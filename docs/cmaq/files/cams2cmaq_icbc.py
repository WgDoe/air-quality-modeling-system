#!/usr/bin/env python3
# ============================================================
# CAMS global forecast -> CMAQ 5.5 (cb6r5_ae7_aq) ICON/BCON for the outermost domain
#
# Usage:
#   cams2cmaq_icbc.py CASE_DIR DOMAIN
#   예: cams2cmaq_icbc.py /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901 27KM
#
# 입력:
#   - MCIP: CASE_DIR/MCIP/<DOMAIN>/{METBDY3D,METCRO3D,GRIDBDY2D,GRIDCRO2D}_<DOMAIN>.*.nc
#   - CAMS: /home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA/YYYY/MM/cams_fc_*.grib (download_cams.py)
#   - EPA 기본 프로파일(CAMS에 없는 가스용):
#     CMAQ_REPO/PREP/bcon/src/profile/avprofile_cb6r3m_ae7_kmtbr_hemi2016_v53beta2_m3dry_col051_row068.csv
# 출력 (CASE_DIR/CMAQ/ICBC/<DOMAIN>/):
#   - ICON_cams_<DOMAIN>_YYYYMMDDHH.nc : MCIP 첫 시각의 초기조건 (GRID3D)
#   - BCON_cams_<DOMAIN>_YYYYMMDD.nc   : UTC 날짜별 경계조건 (BNDY3D, 그날 첫 시각 ~ 다음날 00 UTC, 1시간)
#
# 방법:
#   - 수평: CAMS 0.4도 격자 -> 격자 중심 위경도 쌍선형 보간
#   - 연직: CAMS 모델층 기압(a + b*ps) -> MCIP PRES, 로그 기압 선형 보간 (범위 밖은 끝값)
#   - 시간: CAMS 3시간 -> 1시간 선형 보간 (같은 시각 자료가 여럿이면 예보 시간이 짧은 것 사용)
#   - 가스 kg/kg -> ppmV (공기 28.9628 g/mol), 에어로졸 kg/kg x MCIP DENS -> ug/m3
#   - 해염은 80% RH 질량이므로 /4.3 (건조)
#   - 입자 크기 배분: 황사 1·2구간 J, 3구간 J 11% / K 89%; 해염 1구간 J, 2구간 J 40% / K 60%, 3구간 K
#     (CAMS 자체 PM2.5 공식의 구간 비율), 황사·해염 성분비는 CMAQ AERO_DATA.F 값
#   - OM/OC = 1.8 (APOC = OM/1.8, APNCOM = OM - APOC), SOA 인위 -> AOLGAJ, 생물 -> AOLGBJ
#   - 황산염·암모늄·EC I/J = 1%/99%
#   - CAMS에 없는 가스: EPA 기본 프로파일(기압 기준 연직 보간). CAMS에 대응 없는 에어로졸: 0
#   - 입자 수·표면적(NUM*, SRF*): 0 -> CCTM이 질량과 기본 모드 크기로 계산 (AERO_DATA.F)
# ============================================================
import csv
import glob
import os
import sys
from datetime import datetime, timedelta

import eccodes
import numpy as np
from netCDF4 import Dataset

CAMS_DIR = "/home/woogon/CMAQ_MODEL/DATA/CAMS/EASTASIA"
PROFILE = ("/home/woogon/CMAQ_MODEL/src/CMAQ_REPO/PREP/bcon/src/profile/"
           "avprofile_cb6r3m_ae7_kmtbr_hemi2016_v53beta2_m3dry_col051_row068.csv")
MAIR = 28.9628

# CMAQ cb6r5_ae7_aq transported species (benchmark CGRID, RHOJ 제외)
GAS = ("NO2 NO O O3 NO3 O1D OH HO2 H2O2 N2O5 HNO3 HONO PNA SO2 SULF SULRXN C2O3 MEO2 RO2 PAN PACD AACD "
       "CXO3 ALD2 XO2H PANX FORM MEPX MEOH ROOH XO2 XO2N XPAR XPRP NTR1 NTR2 FACD CO HCO3 ALDX GLYD GLY "
       "MGLY ETHA ETOH KET PAR ACET PRPA ROR ETHY ETH OLE IOLE ISOP ISO2 ISOPRXN ISPD INTR ISPX HPLD OPO3 "
       "EPOX IEPOXP EPX2 TERP APIN TERPNRO2 MTNO3 TRPRXN BENZENE CRES BZO2 OPEN BENZRO2 TOL TO2 TOLRO2 "
       "XOPN XYLMN XLO2 XYLRO2 NAPH PAHRO2 CRO CAT1 CRON OPAN ECH4 CL2 CL HOCL CLO FMCL HCL CLNO2 CLNO3 "
       "SESQ SESQRXN SOAALK H2NO3PIJ H2NO3PK VLVPO1 VSVPO1 VSVPO2 VSVPO3 VIVPO1 VLVOO1 VLVOO2 VSVOO1 "
       "VSVOO2 VSVOO3 PCVOC PCSOARXN FORM_PRIMARY ALD2_PRIMARY BUTADIENE13 ACROLEIN ACRO_PRIMARY TOLU HG "
       "HGIIAER HGIIGAS SVAVB1 SVAVB2 SVAVB3 SVAVB4 DMS MSA").split()
AERO = ("ASO4I ASO4J ASO4K ANH4I ANH4J ANH4K ANO3I ANO3J ANO3K ANAI ANAJ ACLI ACLJ ACLK AISO1J AISO2J "
        "ASQTJ AORGCJ AECI AECJ AOTHRI AOTHRJ AFEJ AALJ ASIJ ATIJ ACAJ AMGJ AKJ AMNJ ACORS ASOIL NUMATKN "
        "NUMACC NUMCOR SRFATKN SRFACC SRFCOR AORGH2OJ AH2OI AH2OJ AH2OK AH3OPI AH3OPJ AH3OPK ASEACAT "
        "AISO3J AOLGAJ AOLGBJ AGLYJ AMTNO3J AMTHYDJ APOCI APOCJ APNCOMI APNCOMJ APCSOJ ALVPO1I ALVPO1J "
        "ASVPO1I ASVPO1J ASVPO2I ASVPO2J ASVPO3J AIVPO1J ALVOO1I ALVOO1J ALVOO2I ALVOO2J ASVOO1I ASVOO1J "
        "ASVOO2I ASVOO2J ASVOO3J AAVB1J AAVB2J AAVB3J AAVB4J AMT1J AMT2J AMT3J AMT4J AMT5J AMT6J").split()
NR = "NH3 SVISO1 SVISO2 SVSQT LVPCSOG SVMT1 SVMT2 SVMT3 SVMT4 SVMT5 SVMT6".split()
ALL = GAS + AERO + NR
GASLIKE = set(GAS) | set(NR)

# CAMS gas (shortName) -> (CMAQ species, molecular weight g/mol)
GAS_MAP = {"go3": ("O3", 48.0), "co": ("CO", 28.0), "no": ("NO", 30.0), "no2": ("NO2", 46.0),
           "hno3": ("HNO3", 63.0), "so2": ("SO2", 64.0), "hcho": ("FORM", 30.0),
           "h2o2": ("H2O2", 34.0), "pan": ("PAN", 121.0), "c2h6": ("ETHA", 30.1),
           "c3h8": ("PRPA", 44.1), "c5h8": ("ISOP", 68.1), "hcl": ("HCL", 36.5)}
# methane (ch4_c): not used (CB6 uses fixed CH4; ECH4 is an emission tracer)

# CAMS aerosol (shortName) -> list of (CMAQ species, mass fraction). Sea salt already /4.3 below.
DUST_J = {"ASO4J": 0.02250, "ANO3J": 0.00020, "ACLJ": 0.00945, "ANH4J": 0.00005, "ANAJ": 0.03935,
          "ACAJ": 0.07940, "AMGJ": 0.01900, "AKJ": 0.03770, "APOCJ": 0.01075, "APNCOMJ": 0.00430,
          "ALVPO1J": 0.01501, "ALVOO1J": 2.23e-5, "AFEJ": 0.03355, "AALJ": 0.05695, "ASIJ": 0.19425,
          "ATIJ": 0.00280, "AMNJ": 0.00115, "AOTHRJ": 0.48319}          # H2O, air toxics 제외
DUST_K = {"ASO4K": 0.02655, "ANO3K": 0.00160, "ACLK": 0.01190, "ASOIL": 0.95358}
# 물(H2O)·대기독성 금속을 뺀 나머지 성분으로 합이 1이 되게 정규화 (질량 보존)
DUST_J = {k: v / sum(DUST_J.values()) for k, v in DUST_J.items()}
DUST_K = {k: v / sum(DUST_K.values()) for k, v in DUST_K.items()}
SEA_J = {"ASO4J": 0.07760, "ACLJ": 0.55380, "ANAJ": 0.30860, "ACAJ": 0.01180, "AMGJ": 0.03680,
         "AKJ": 0.01140}
SEA_K = {"ASO4K": 0.07760, "ACLK": 0.55380, "ASEACAT": 0.36860}
SEA_J = {k: v / sum(SEA_J.values()) for k, v in SEA_J.items()}
SEA_K = {k: v / sum(SEA_K.values()) for k, v in SEA_K.items()}
OMOC = 1.8


def scale(d, f):
    return {k: v * f for k, v in d.items()}


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = out.get(k, 0.0) + v
    return out


AER_MAP = {
    "aermr11": {"ASO4I": 0.01, "ASO4J": 0.99},                       # sulphate
    "aermr16": {"ANO3J": 1.0},                                        # nitrate fine
    "aermr17": {"ANO3K": 1.0},                                        # nitrate coarse
    "aermr18": {"ANH4I": 0.01, "ANH4J": 0.99},                       # ammonium
    "aermr09": {"AECI": 0.01, "AECJ": 0.99},                         # BC hydrophilic
    "aermr10": {"AECI": 0.01, "AECJ": 0.99},                         # BC hydrophobic
    "aermr07": {"APOCJ": 1 / OMOC, "APNCOMJ": 1 - 1 / OMOC},         # OM hydrophilic
    "aermr08": {"APOCJ": 1 / OMOC, "APNCOMJ": 1 - 1 / OMOC},         # OM hydrophobic
    "aermr20": {"AOLGAJ": 1.0},                                       # anthropogenic SOA
    "aermr19": {"AOLGBJ": 1.0},                                       # biogenic SOA
    "aermr04": DUST_J,                                                # dust r 0.03-0.55 um
    "aermr05": DUST_J,                                                # dust r 0.55-0.9 um
    "aermr06": merge(scale(DUST_J, 0.11), scale(DUST_K, 0.89)),       # dust r 0.9-20 um
    "aermr01": scale(SEA_J, 1 / 4.3),                                 # sea salt r80 0.03-0.5
    "aermr02": scale(merge(scale(SEA_J, 0.40), scale(SEA_K, 0.60)), 1 / 4.3),  # r80 0.5-5
    "aermr03": scale(SEA_K, 1 / 4.3),                                 # r80 5-20
}


# ------------------------------------------------------------ CAMS index / reading
class Cams:
    def __init__(self, t0, t1):
        self.idx = {}          # (shortName, valid time) -> (lead, [(file, offset), ...])
        self.pv = None
        days = {(t0 + timedelta(days=i)).date() for i in range(-1, (t1 - t0).days + 2)}
        files = []
        for d in days:
            files += glob.glob(os.path.join(CAMS_DIR, f"{d:%Y}", f"{d:%m}", f"cams_fc_{d:%Y%m%d}00_*.grib"))
        for fn in sorted(files):
            with open(fn, "rb") as f:
                while True:
                    h = eccodes.codes_grib_new_from_file(f, headers_only=True)
                    if h is None:
                        break
                    sn = eccodes.codes_get(h, "shortName")
                    vt = datetime.strptime(f"{eccodes.codes_get(h, 'validityDate')}"
                                           f"{eccodes.codes_get(h, 'validityTime'):04d}", "%Y%m%d%H%M")
                    lead = eccodes.codes_get(h, "step")
                    off = eccodes.codes_get_message_offset(h)
                    if self.pv is None and eccodes.codes_get(h, "PVPresent"):
                        self.pv = np.array(eccodes.codes_get_array(h, "pv"))
                        self.ni, self.nj = eccodes.codes_get(h, "Ni"), eccodes.codes_get(h, "Nj")
                        self.lat0 = eccodes.codes_get(h, "latitudeOfFirstGridPointInDegrees")
                        self.lon0 = eccodes.codes_get(h, "longitudeOfFirstGridPointInDegrees")
                        self.dlat = eccodes.codes_get(h, "jDirectionIncrementInDegrees")
                        self.dlon = eccodes.codes_get(h, "iDirectionIncrementInDegrees")
                    key = (sn, vt)
                    cur = self.idx.get(key)
                    if cur is None or lead < cur[0]:
                        self.idx[key] = (lead, [])
                        cur = self.idx[key]
                    if lead == cur[0]:
                        cur[1].append((fn, off))
                    eccodes.codes_release(h)
        n = len(self.pv) // 2
        self.a, self.b = self.pv[:n], self.pv[n:]

    def times(self):
        return sorted({vt for (sn, vt) in self.idx if sn == "sp"})

    def field(self, sn, vt):
        """Return (levels, Nj, Ni) array sorted by model level (top -> bottom), plus level numbers."""
        if (sn, vt) not in self.idx:
            raise KeyError(f"CAMS {sn} at {vt:%Y-%m-%d %H} UTC not found")
        recs = {}
        for fn, off in self.idx[(sn, vt)][1]:
            with open(fn, "rb") as f:
                f.seek(off)
                h = eccodes.codes_grib_new_from_file(f)
                lev = eccodes.codes_get(h, "level")
                recs[lev] = eccodes.codes_get_values(h).reshape(self.nj, self.ni)
                eccodes.codes_release(h)
        levs = sorted(recs)
        return np.stack([recs[l] for l in levs]), np.array(levs)


# ------------------------------------------------------------ interpolation helpers
def bilinear_weights(cams, lat, lon):
    """lat/lon: 1-D target points. CAMS grid: lat from lat0 decreasing, lon from lon0 increasing."""
    y = (cams.lat0 - lat) / cams.dlat
    x = (lon - cams.lon0) / cams.dlon
    if y.min() < 0 or y.max() > cams.nj - 1 or x.min() < 0 or x.max() > cams.ni - 1:
        sys.exit("ERROR: target grid outside CAMS area")
    j0 = np.clip(np.floor(y).astype(int), 0, cams.nj - 2)
    i0 = np.clip(np.floor(x).astype(int), 0, cams.ni - 2)
    wy, wx = y - j0, x - i0
    return j0, i0, wy, wx


def hinterp(arr, w):
    """arr (..., Nj, Ni) -> (..., npts)"""
    j0, i0, wy, wx = w
    return ((1 - wy) * (1 - wx) * arr[..., j0, i0] + (1 - wy) * wx * arr[..., j0, i0 + 1]
            + wy * (1 - wx) * arr[..., j0 + 1, i0] + wy * wx * arr[..., j0 + 1, i0 + 1])


def vinterp(src_p, src_v, tgt_p):
    """log-pressure linear interpolation per column.
    src_p, src_v: (nsrc, npts), pressure increasing with index. tgt_p: (ntgt, npts). Out-of-range -> end value."""
    ls, lt = np.log(src_p), np.log(tgt_p)
    nsrc, npts = ls.shape
    k = np.sum(ls[None, :, :] < lt[:, None, :], axis=1)            # (ntgt, npts) number of src levels above
    k = np.clip(k, 1, nsrc - 1)
    cols = np.arange(npts)[None, :]
    p0, p1 = ls[k - 1, cols], ls[k, cols]
    v0, v1 = src_v[k - 1, cols], src_v[k, cols]
    w = np.clip((lt - p0) / (p1 - p0), 0.0, 1.0)
    return v0 + w * (v1 - v0)


def read_profile():
    prof, units = {}, {}
    with open(PROFILE) as f:
        rows = [r for r in csv.reader(l for l in f if not l.startswith("#"))]
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        vals = [float(x) for x in r[2:] if x.strip() != ""]
        prof[r[0].strip('"')] = np.array(vals)
        units[r[0].strip('"')] = r[1]
    return prof


# ------------------------------------------------------------ conversion
def columns(cams, w, vt, cache):
    """CAMS columns at target points for one CAMS time (cached): {shortName: (src_p, src_v)}."""
    key = (vt, id(w))
    if key in cache:
        return cache[key]
    ps = hinterp(cams.field("sp", vt)[0][0], w)                      # (npts,) Pa
    cols = {}
    for sn in list(GAS_MAP) + list(AER_MAP):
        v, levs = cams.field(sn, vt)
        a, b = cams.a, cams.b
        src_p = 0.5 * ((a[levs - 1][:, None] + b[levs - 1][:, None] * ps[None, :])
                       + (a[levs][:, None] + b[levs][:, None] * ps[None, :]))
        cols[sn] = (src_p, hinterp(v, w))
    # keep only the two most recent CAMS times per target set
    for k in [k for k in cache if k[1] == id(w)][:-1]:
        del cache[k]
    cache[key] = cols
    return cols


def convert(cols, tgt_p, dens, prof, prof_logp):
    """Return dict species -> (ntgt_lay, npts) from CAMS columns."""
    out = {}
    for sn, (spc, mw) in GAS_MAP.items():
        src_p, src_v = cols[sn]
        out[spc] = vinterp(src_p, src_v, tgt_p) * (MAIR / mw) * 1.0e6               # ppmV
    for sn, parts in AER_MAP.items():
        src_p, src_v = cols[sn]
        ug = np.maximum(vinterp(src_p, src_v, tgt_p), 0.0) * dens * 1.0e9            # ug/m3
        for spc, frac in parts.items():
            out[spc] = out.get(spc, 0.0) + ug * frac
    lt = np.log(tgt_p)
    for spc in ALL:
        if spc in out:
            continue
        if spc in GASLIKE and spc in prof:
            # profile pressure decreases with layer -> reverse for np.interp
            out[spc] = np.interp(lt.ravel(), prof_logp[::-1], prof[spc][::-1]).reshape(lt.shape)
        else:
            out[spc] = np.zeros_like(tgt_p)
    return {k: np.maximum(v, 0.0).astype(np.float32) for k, v in out.items()}


def at_time(cams, w, t, tgt_p, dens, prof, prof_logp, cache):
    """Species at hour t: CAMS columns at the bracketing CAMS times, vertical interp to MCIP pressure at t,
    then linear in time."""
    ct = cams.times()
    tgt_p, dens = np.asarray(tgt_p, dtype=np.float64), np.asarray(dens, dtype=np.float64)
    if t in ct:
        return convert(columns(cams, w, t, cache), tgt_p, dens, prof, prof_logp)
    lo = max(c for c in ct if c < t)
    hi = min(c for c in ct if c > t)
    a = convert(columns(cams, w, lo, cache), tgt_p, dens, prof, prof_logp)
    b = convert(columns(cams, w, hi, cache), tgt_p, dens, prof, prof_logp)
    f = (t - lo).total_seconds() / (hi - lo).total_seconds()
    return {k: ((1 - f) * a[k] + f * b[k]).astype(np.float32) for k in a}


# ------------------------------------------------------------ IOAPI writer
def units_of(spc):
    if spc in GASLIKE:
        return "ppmV"
    if spc.startswith("NUM"):
        return "m-3"
    if spc.startswith("SRF"):
        return "m2 m-3"
    return "ug m-3"                       # EPA CCTM_ICON/BCON 파일과 같은 단위 문자열


def write_ioapi(path, tmpl, ftype, times, data, desc):
    """tmpl: MCIP netCDF (METBDY3D for BNDY3D, METCRO3D for GRID3D). data: list (per time) of dict spc -> array."""
    nv = len(ALL)
    with Dataset(tmpl) as T, Dataset(path, "w", format="NETCDF3_64BIT_OFFSET") as D:
        D.createDimension("TSTEP", None)
        D.createDimension("DATE-TIME", 2)
        D.createDimension("LAY", T.dimensions["LAY"].size)
        D.createDimension("VAR", nv)
        if ftype == 2:
            D.createDimension("PERIM", T.dimensions["PERIM"].size)
            spatial = ("LAY", "PERIM")
        else:
            D.createDimension("ROW", T.dimensions["ROW"].size)
            D.createDimension("COL", T.dimensions["COL"].size)
            spatial = ("LAY", "ROW", "COL")
        tf = D.createVariable("TFLAG", "i4", ("TSTEP", "VAR", "DATE-TIME"))
        tf.setncattr("units", "<YYYYDDD,HHMMSS>".ljust(16))
        tf.setncattr("long_name", "TFLAG".ljust(16))
        tf.setncattr("var_desc", "Timestep-valid flags:  (1) YYYYDDD or (2) HHMMSS".ljust(80))
        vs = {}
        for spc in ALL:
            v = D.createVariable(spc, "f4", ("TSTEP",) + spatial)
            v.setncattr("long_name", spc.ljust(16))
            v.setncattr("units", units_of(spc).ljust(16))
            v.setncattr("var_desc", f"{spc} from CAMS forecast / EPA profile".ljust(80)[:80])
            vs[spc] = v
        for k in T.ncattrs():
            if k not in ("VAR-LIST", "NVARS"):
                D.setncattr(k, T.getncattr(k))
        D.setncattr("FTYPE", np.int32(ftype))
        D.setncattr("NVARS", np.int32(nv))
        D.setncattr("VAR-LIST", "".join(s.ljust(16) for s in ALL))
        D.setncattr("SDATE", np.int32(int(times[0].strftime("%Y%j"))))
        D.setncattr("STIME", np.int32(int(times[0].strftime("%H%M%S"))))
        D.setncattr("TSTEP", np.int32(10000))
        D.setncattr("UPNAM", "CAMS2CMAQ".ljust(16))
        D.setncattr("FILEDESC", desc.ljust(80 * 60)[:80 * 60])
        D.setncattr("HISTORY", "")
        for it, (t, d) in enumerate(zip(times, data)):
            tf[it, :, 0] = int(t.strftime("%Y%j"))
            tf[it, :, 1] = int(t.strftime("%H%M%S"))
            for spc in ALL:
                arr = d[spc]
                vs[spc][it] = arr if ftype == 2 else arr.reshape(vs[spc].shape[1:])


def mcip_times(ds):
    sdate, stime, tstep = int(ds.SDATE), int(ds.STIME), int(ds.TSTEP)
    t0 = datetime.strptime(f"{sdate:07d}{stime:06d}", "%Y%j%H%M%S")
    dt = timedelta(hours=tstep // 10000, minutes=(tstep // 100) % 100)
    return [t0 + i * dt for i in range(ds.dimensions["TSTEP"].size)]


def main():
    if len(sys.argv) != 3:
        print("Usage: cams2cmaq_icbc.py CASE_DIR DOMAIN")
        sys.exit(1)
    case, dom = sys.argv[1].rstrip("/"), sys.argv[2]
    mdir = os.path.join(case, "MCIP", dom)
    pick = lambda p: sorted(glob.glob(os.path.join(mdir, f"{p}_{dom}.*.nc")))[0]
    f_bdy3, f_cro3, f_gbdy, f_gcro = pick("METBDY3D"), pick("METCRO3D"), pick("GRIDBDY2D"), pick("GRIDCRO2D")
    outdir = os.path.join(case, "CMAQ", "ICBC", dom)
    os.makedirs(outdir, exist_ok=True)

    with Dataset(f_bdy3) as B:
        btimes = mcip_times(B)
        bpres, bdens = B["PRES"][:], B["DENS"][:]                    # (t, lay, perim)
    with Dataset(f_gbdy) as G:
        blat, blon = G["LAT"][0, 0], G["LON"][0, 0]
    with Dataset(f_cro3) as C:
        ctimes = mcip_times(C)
        cpres, cdens = C["PRES"][0], C["DENS"][0]                     # first time (lay, row, col)
    with Dataset(f_gcro) as G:
        clat, clon = G["LAT"][0, 0].ravel(), G["LON"][0, 0].ravel()
    nlay = cpres.shape[0]

    print(f"MCIP {dom}: {btimes[0]:%Y-%m-%d %H} ~ {btimes[-1]:%Y-%m-%d %H} UTC, {len(btimes)} h, "
          f"{nlay} layers, perimeter {bpres.shape[2]}", flush=True)
    cams = Cams(btimes[0], btimes[-1])
    ct = cams.times()
    print(f"CAMS: {ct[0]:%Y-%m-%d %H} ~ {ct[-1]:%Y-%m-%d %H} UTC, {len(ct)} times", flush=True)
    if ct[0] > min(btimes[0], ctimes[0]) or ct[-1] < btimes[-1]:
        sys.exit("ERROR: CAMS data do not cover the MCIP period. Run download_cams.py first.")

    prof = read_profile()
    prof_logp = np.log(prof.pop("PRES"))
    for k in ("ZH", "ZF"):
        prof.pop(k, None)
    cams_gas = {v[0] for v in GAS_MAP.values()}
    n_prof = sum(1 for s in ALL if s in GASLIKE and s in prof and s not in cams_gas)
    zero_gas = [s for s in ALL if s in GASLIKE and s not in prof and s not in cams_gas]
    print(f"Gases from CAMS: {len(GAS_MAP)}, from EPA profile: {n_prof}, zero (not in profile): {zero_gas}",
          flush=True)

    # ---------------- ICON (first MCIP time)
    t = ctimes[0]
    wc = bilinear_weights(cams, clat, clon)
    d = at_time(cams, wc, t, cpres.reshape(nlay, -1), cdens.reshape(nlay, -1), prof, prof_logp, {})
    fn = os.path.join(outdir, f"ICON_cams_{dom}_{t:%Y%m%d%H}.nc")
    write_ioapi(fn, f_cro3, 1, [t], [d],
                f"CMAQ ICON from CAMS global forecast (ADS), {dom}, {t:%Y-%m-%d %H} UTC, cams2cmaq_icbc.py")
    print(f"ICON -> {fn}", flush=True)

    # ---------------- BCON (per UTC day, hourly, day start ~ next day 00)
    wb = bilinear_weights(cams, blat, blon)
    days = sorted({t.date() for t in btimes if not (t.hour == 0 and t == btimes[-1])})
    for day in days:
        d0 = datetime(day.year, day.month, day.day)
        tlist = [t for t in btimes if d0 <= t <= d0 + timedelta(days=1)]
        data, cache = [], {}
        for t in tlist:
            i = btimes.index(t)
            data.append(at_time(cams, wb, t, bpres[i], bdens[i], prof, prof_logp, cache))
        fn = os.path.join(outdir, f"BCON_cams_{dom}_{day:%Y%m%d}.nc")
        write_ioapi(fn, f_bdy3, 2, tlist, data,
                    f"CMAQ BCON from CAMS global forecast (ADS), {dom}, {tlist[0]:%Y-%m-%d %H} ~ "
                    f"{tlist[-1]:%Y-%m-%d %H} UTC, cams2cmaq_icbc.py")
        print(f"BCON -> {fn} ({len(tlist)} h)", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
