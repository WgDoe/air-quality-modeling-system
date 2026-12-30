# 표준 WPS/WRF/OBSGRID CASE 반복 실행 (설치 이후)

신규 CMAQ 5.5 운영 표준은 OBSGRID·PX 및 날림먼지를 필수로 포함한다. 2026-12-24 기준 1월 CASE 관측·WPS·OBSGRID d01~d04·PX real.exe·**PX wrf.exe(1050시간, restart 1회)**·MCIP 4개 도메인 완료, 202601 SMOKE 국내 4부문(12-25)·HTAP 8묶음(12-26)·병합(12-27, 176개 합계 검사 통과) 완료, 27KM CAMS ICON·BCON 생성 및 PX CCTM 1시간 시험 성공(12-30). 날림먼지 초기화 확인(첫 1시간 배출 0); 4도메인 일별 연결·실제 날림먼지 배출 및 성능 검증은 예정. 이 표준은 FNL 과거 재현 CASE용이며, GFS 예보 체계는 기존 Noah를 유지한다([§1.3](../wrf/WRF_WPS_Installation_Guide.md#scope-forecast)). 설치·컴파일은 [설치 목차](INSTALLATION_INDEX.md)를 따른다.

| 순서 | 작업 | 원문 |
|---|---|---|
| 1 | 환경·CASE 생성, 정적자료, FNL 및 지상관측 다운로드 | [§15](../wrf/WRF_WPS_Installation_Guide.md#case-run) |
| 2 | CASE 기간·격자·namelist 설정, PX/ACM2 설정 확정 | [§16](../wrf/WRF_WPS_Installation_Guide.md#16-모델링-case-설정) |
| 3 | geogrid(필요 시), ungrib, metgrid → CASE/OBSGRID | [§17](../wrf/WRF_WPS_Installation_Guide.md#17-wps-실행-geogrid--ungrib--metgrid) |
| 4 | 관측 링크, namelist.oa, OBSGRID d01~d04, metoa_em·wrfsfdda 확인 | [§18](../wrf/WRF_WPS_Installation_Guide.md#obsgrid-run) |
| 5 | PX 입력·runtime 확인 및 real.exe | [§19](../wrf/WRF_WPS_Installation_Guide.md#real-run) |
| 6 | WRF(PX), 정상 종료·Times·restart 검증 | [§20](../wrf/WRF_WPS_Installation_Guide.md#wrf-run) |
| 7 | MCIP 및 기상 의존 배출량, CMAQ 날림먼지 연계 | [§21](../wrf/WRF_WPS_Installation_Guide.md#wrf-mcip-link) |

CASE마다 날짜·스핀업·UTC/KST·격자·경로·자료 목록·실제 namelist 및 로그를 확인한다. OBSGRID의 진단 출력 기본값은 .FALSE.이며 필요한 경우 .TRUE.로 확인한다. PX `namelist.input`은 [1월 CASE 사용본](../wrf/files/obsgrid/202601/namelist.input)을 기준으로 날짜·모의 길이·FDDA 시간창·restart 및 입력자료 기간·개수를 함께 확인하고 필요한 값을 수정한다. 이 PX 설정은 202601에서 wrf.exe 정상 종료로 검증되었다. wrf.exe는 `nohup mpirun --mca pml ob1 --mca btl self,vader -np 4`로 실행하고(무선랜 끊김 대비), 중간에 멈추면 [§20.4](../wrf/WRF_WPS_Installation_Guide.md#wrf-restart) restart 절차와 [§20.5](../wrf/WRF_WPS_Installation_Guide.md#wrf-restart-overlap) wrfout 겹침 점검을 따른다. 이전 Noah 시험은 [부록 B](../wrf/WRF_WPS_Installation_Guide.md#legacy-noah-case)에 보존한다.
