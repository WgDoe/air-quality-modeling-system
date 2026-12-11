#!/usr/bin/env python3
# ============================================================
# 기존 OCEAN 파일(MASK, SURF, OPEN)에 월별 DMS를 추가 (CMAQ cb6r5_ae7_aq용)
#
# Usage:
#   add_dms_to_ocean.py ORIG_OCEAN GRIDDOT2D MONTH OUTFILE
#   예: add_dms_to_ocean.py orig/ocean_27KM.nc \
#         /home/woogon/CMAQ_MODEL/CASES/BUSAN/TEST_20260901/MCIP/27KM/GRIDDOT2D_27KM.2026083100.nc \
#         AUG 27KM/ocean_27KM_dms_AUG.nc
#
# 방법 (EPA CMAQ PYTOOLS/dmschlo/CMAQ_DMS_ChlorA.ipynb 과 같은 자료·규칙):
#   - 자료: BODC/SOLAS 해수 DMS 월별 기후값 1도 격자 (DMSclim_<MON>.csv, 단위 nM)
#     /home/woogon/CMAQ_MODEL/DATA/OCEAN_DMS/ (dmsclimatology.zip 압축 해제)
#   - 결측(연안 등)은 원격자에서 가장 가까운 유효값으로 채움 (dmschlo의 setmisstonn 옵션)
#   - CMAQ 격자 평균: 격자 네 꼭짓점(MCIP GRIDDOT2D LATD/LOND) 안의 5x5 점 평균 (remapycon 근사)
#   - 육지(OPEN + SURF = 0)는 0
#   - 원본 MASK, SURF, OPEN 값과 파일 속성은 그대로 두고 변수 DMS만 추가
# ============================================================
import sys

import numpy as np
from netCDF4 import Dataset
from scipy.spatial import cKDTree

DMS_DIR = "/home/woogon/CMAQ_MODEL/DATA/OCEAN_DMS"


def read_dms(month):
    """(180, 360) array, row 0 = 89.5N, col 0 = -179.5E; NaN filled with nearest valid value."""
    a = np.genfromtxt(f"{DMS_DIR}/DMSclim_{month}.csv", delimiter=",")
    if a.shape != (180, 360):
        sys.exit(f"ERROR: unexpected DMS shape {a.shape}")
    a[a < 0] = np.nan  # -999 등 결측 표시값
    lat = 89.5 - np.arange(180)
    lon = -179.5 + np.arange(360)
    LON, LAT = np.meshgrid(lon, lat)

    def xyz(la, lo):
        la, lo = np.radians(la), np.radians(lo)
        return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)

    ok = np.isfinite(a)
    tree = cKDTree(xyz(LAT[ok], LON[ok]))
    _, idx = tree.query(xyz(LAT[~ok], LON[~ok]))
    filled = a.copy()
    filled[~ok] = a[ok][idx]
    return filled


def cell_mean(dms, latd, lond, n=5):
    """Mean of DMS over n x n points inside each CMAQ cell (bilinear between the 4 dot-point corners)."""
    s = (np.arange(n) + 0.5) / n
    acc = 0.0
    for u in s:
        for v in s:
            la = ((1 - u) * (1 - v) * latd[:-1, :-1] + u * (1 - v) * latd[:-1, 1:]
                  + (1 - u) * v * latd[1:, :-1] + u * v * latd[1:, 1:])
            lo = ((1 - u) * (1 - v) * lond[:-1, :-1] + u * (1 - v) * lond[:-1, 1:]
                  + (1 - u) * v * lond[1:, :-1] + u * v * lond[1:, 1:])
            j = np.clip(np.floor(89.5 - la + 0.5).astype(int), 0, 179)
            i = np.mod(np.floor(lo + 179.5 + 0.5).astype(int), 360)
            acc = acc + dms[j, i]
    return acc / (n * n)


def main():
    if len(sys.argv) != 5:
        print("Usage: add_dms_to_ocean.py ORIG_OCEAN GRIDDOT2D MONTH(JAN..DEC) OUTFILE")
        sys.exit(1)
    src, gdot, month, out = sys.argv[1:]
    month = month.upper()

    with Dataset(gdot) as G:
        latd, lond = G["LATD"][0, 0].astype(float), G["LOND"][0, 0].astype(float)
    with Dataset(src) as S:
        ny, nx = S.dimensions["ROW"].size, S.dimensions["COL"].size
        if latd.shape != (ny + 1, nx + 1):
            sys.exit(f"ERROR: GRIDDOT2D {latd.shape} does not match ocean grid ({ny}+1, {nx}+1)")
        ocean = S["OPEN"][0, 0].astype(float) + S["SURF"][0, 0].astype(float)

    dms = cell_mean(read_dms(month), latd, lond)
    dms = np.where(ocean > 0.0, dms, 0.0).astype(np.float32)

    with Dataset(src) as S, Dataset(out, "w", format=S.data_model) as D:
        nv = S.dimensions["VAR"].size + 1
        for name, dim in S.dimensions.items():
            size = nv if name == "VAR" else (None if dim.isunlimited() else dim.size)
            D.createDimension(name, size)
        for name, var in S.variables.items():
            v = D.createVariable(name, var.dtype, var.dimensions)
            v.setncatts({k: var.getncattr(k) for k in var.ncattrs()})
            if name == "TFLAG":
                v[:, :-1, :] = var[:]
                v[:, -1, :] = var[:, -1, :]
            else:
                v[:] = var[:]
        v = D.createVariable("DMS", "f4", S["OPEN"].dimensions)
        v.setncattr("long_name", "DMS".ljust(16))
        v.setncattr("units", "nM".ljust(16))
        v.setncattr("var_desc", f"BODC/SOLAS seawater DMS climatology, {month}, nearest-filled".ljust(80))
        v[0, 0] = dms
        for k in S.ncattrs():
            D.setncattr(k, S.getncattr(k))
        D.setncattr("NVARS", np.int32(nv))
        D.setncattr("VAR-LIST", S.getncattr("VAR-LIST") + "DMS".ljust(16))

    sea = ocean > 0
    print(f"{out}: ocean cells {int(sea.sum())}, DMS {month} mean {dms[sea].mean():.2f} nM "
          f"(min {dms[sea].min():.2f}, max {dms[sea].max():.2f}), zero-DMS ocean cells {int((dms[sea] <= 0).sum())}")


if __name__ == "__main__":
    main()
