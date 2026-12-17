# 표준 WPS/WRF/OBSGRID CASE 반복 실행 (설치 이후)

신규 CMAQ 5.5 운영 표준은 OBSGRID·PX 및 날림먼지를 필수로 포함한다. 2026-12-17 기준 1월 CASE 관측·WPS·d01 OBSGRID 완료, d02~d04 및 PX WRF 이후는 검증 예정이다. 설치·컴파일은 [설치 목차](INSTALLATION_INDEX.md)를 따른다.

| 순서 | 작업 | 원문 |
|---|---|---|
| 1 | 환경·CASE 생성, 정적자료, FNL 및 지상관측 다운로드 | [§15](../wrf/WRF_WPS_Installation_Guide.md#case-run) |
| 2 | CASE 기간·격자·namelist 설정, PX/ACM2 설정 확정 | [§16](../wrf/WRF_WPS_Installation_Guide.md#16-모델링-case-설정) |
| 3 | geogrid(필요 시), ungrib, metgrid → CASE/OBSGRID | [§17](../wrf/WRF_WPS_Installation_Guide.md#17-wps-실행-geogrid--ungrib--metgrid) |
| 4 | 관측 링크, namelist.oa, OBSGRID d01~d04, metoa_em·wrfsfdda 확인 | [§18](../wrf/WRF_WPS_Installation_Guide.md#obsgrid-run) |
| 5 | PX 입력·runtime 확인 및 real.exe | [§19](../wrf/WRF_WPS_Installation_Guide.md#19-realexe-실행-표준-px-입력-검증-전) |
| 6 | WRF(PX), 정상 종료·Times·restart 검증 | [§20](../wrf/WRF_WPS_Installation_Guide.md#20-wrf-실행-pxacm2-검증-전) |
| 7 | MCIP 및 기상 의존 배출량, CMAQ 날림먼지 연계 | [§21](../wrf/WRF_WPS_Installation_Guide.md#21-mcip-연계-및-자료-관리) |

CASE마다 날짜·스핀업·UTC/KST·격자·경로·자료 목록·실제 namelist 및 로그를 확인한다. OBSGRID의 진단 출력 기본값은 .FALSE.이며 필요한 경우 .TRUE.로 확인한다. PX namelist 및 runtime은 아직 최종 검증 전이므로 확정 이전에는 real.exe/WRF를 실행하지 않는다. 이전 Noah 시험은 [부록 B](../wrf/WRF_WPS_Installation_Guide.md#legacy-noah-case)에 보존한다.
