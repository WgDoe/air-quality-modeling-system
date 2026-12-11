#!/usr/bin/env python3
"""BCON(regrid) 2일차 이후 파일 앞에 00시 기록을 붙인다.
BCON_v55 는 STIME=0 을 '지정 안 함'으로 보고 MET_BDY_3D_FIN 시작 시각(01시)으로 바꾼다
(m3_driver.F). 그래서 2일차 이후 파일이 01시부터 시작한다. 00시 값은 전날 파일의
마지막 기록(같은 시각, 같은 상위 도메인 농도)과 같으므로 그것을 앞에 붙인다.
Usage: bcon_add_00z.py PREV_DAY_BCON CUR_DAY_BCON(01시 시작)  -> CUR 파일을 00시 시작으로 교체"""
import os
import sys

import numpy as np
from netCDF4 import Dataset

prev, cur = sys.argv[1:3]
tmp = cur + '.tmp00z'
with Dataset(prev) as P, Dataset(cur) as S:
    sd = S.SDATE
    pd, pt = int(P['TFLAG'][-1, 0, 0]), int(P['TFLAG'][-1, 0, 1])
    if not (pd == S.SDATE and pt == 0 and S.STIME == 10000):
        sys.exit(f'ERROR: expected prev last record {S.SDATE}:000000 and cur start 010000, got {pd}:{pt}, {S.STIME}')
    with Dataset(tmp, 'w', format=S.data_model) as D:
        for n, dim in S.dimensions.items():
            D.createDimension(n, None if dim.isunlimited() else dim.size)
        for n, v in S.variables.items():
            o = D.createVariable(n, v.dtype, v.dimensions)
            o.setncatts({k: v.getncattr(k) for k in v.ncattrs()})
            o[0] = P[n][-1]
            o[1:] = v[:]
        D.setncatts({k: S.getncattr(k) for k in S.ncattrs()})
        D.setncattr('STIME', np.int32(0))
        nt = len(D.dimensions['TSTEP'])
os.replace(tmp, cur)
print(f'{cur}: now starts {sd}:000000, {nt} records')
