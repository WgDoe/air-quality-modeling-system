#!/usr/bin/env python3
"""CAMS GRIB 파일 점검: 파일마다 GRIB 레코드를 끝까지 읽어 레코드 수, 변수 수, 예보 시간 범위를 출력한다.
전송 중 잘린 파일은 읽기 오류(ERR) 또는 다른 날과 다른 레코드 수로 드러난다.
Usage: python3 cams_check.py <CAMS 월 폴더, 예: DATA/CAMS/EASTASIA/2026/01> > cams_check_202601.txt
정상(202601 CASE): ml_01·ml_02 9408 레코드/12 변수, ml_03 4704/6, sfc 8/1, 예보 0~21시간 8개.
일부 날짜는 다운로드 묶음이 달라 9702/11, 9702/11, 7056/8, 9 (0~24시간)이며 변수 합계 30개는 같다."""
import collections
import glob
import sys

import eccodes

for fn in sorted(glob.glob(sys.argv[1] + '/cams_fc_*.grib')):
    n = 0
    sn = collections.Counter()
    steps = set()
    bad = ''
    try:
        with open(fn, 'rb') as f:
            while True:
                h = eccodes.codes_grib_new_from_file(f, headers_only=True)
                if h is None:
                    break
                n += 1
                sn[eccodes.codes_get(h, 'shortName')] += 1
                steps.add(eccodes.codes_get(h, 'step'))
                eccodes.codes_release(h)
    except Exception as e:
        bad = 'ERR ' + str(e)[:60]
    b = fn.split('/')[-1]
    print(b[8:16], b[19:-5].ljust(5), 'msgs', n, 'vars', len(sn),
          'steps', (min(steps), max(steps)) if steps else '-', 'nsteps', len(steps), bad, flush=True)
