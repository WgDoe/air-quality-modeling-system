# SMOKE 문서 읽는 순서 (2026-11-25)

> **재작업 시작점:** 새 컴퓨터에서 재구축하면 01부터 순서대로 검토합니다. SMOKE 설치·공식 예제를 이미 검증한 현재 부산 사례를 이어서 실행하려면 **03 개선 계획을 확인한 후 국내는 04 §9, 국외는 05 §9의 완료 현황을 보고 미완료 단계부터** 진행합니다.

| 순서 | 문서 | 읽는 목적 |
|---|---|---|
| **01 필수(초기 구축)** | [SMOKE 5.3 설치·컴파일 및 공식 예제 검증](01_SMOKE_Installation_Guide.md) | 프로그램 설치 및 실행환경·공식 예제 검증 |
| **02 배경자료** | [기존 SMOKE 2.7 배출량 처리체계 분석](02_Legacy_SMOKE27_Emission_Processing.md) | 과거 운영 입력과 CAPSS 2023 전환 원칙의 근거 |
| **03 필수(배출량 기준)** | [CAPSS 2023 / HTAP 배출량 개선 계획 (국외 HTAP_v3.2 적용)](03_SMOKE_Emission_Improvement_Plan.md) | 자료 선정·단위·SCC·공간·시간·종분배 기준 |
| **04 필수(현재 작업)** | [부산 실제사례 실행 가이드](04_SMOKE_Busan_Case_Run_Guide.md) | 국내 CAPSS 2023 4부문·4도메인 실행과 Grdmat 패치; 국외 절차는 05로 이관 |
| **05 필수(국외 재현)** | [HTAP_v3.2 국외 배출량 처리 가이드](05_HTAP_v32_Reproduction_Checklist.md) | 국외 원자료·생성·패치·실행·검증(27·09·03KM), 01KM 제외 근거 |
| **06 필수(병합)** | [부문 병합(Mrggrid) 가이드](06_SMOKE_Busan_Sector_Merge_Guide.md) | 국내·국외 지면 배출 병합 → CMAQ 입력, 예제 대비 수정 사항(§4), 합계 검증 |
| **90 필요 시 참고** | [procar2pt.f 포인터 초기화 수정 기록](90_SMOKE_procar2pt_Fix.md) | 설치·컴파일 문제 발생 시 수정 이력 |
| **91 필요 시 참고** | [smkinven.f 오류 수정](91_SMOKE_smkinven_Fix.md) | 국외 격자 인벤토리 NONPOINT 초기화 수정 |

## 현재 작업 재개 위치

- **완료·다음:** 국내 CAPSS 2023 점·면·이동·바다 4부문 × 27·09·03·01KM 완료(기존 사용자 실행 기록). **2026-11-11 국외 HTAP_v3.2 2020년 0.1° 자료의 27·09·03KM 각 8개 묶음 완료, 01KM 제외**(사용자 제공 실행 기록 기준). 국외 재현은 05 처리 가이드를 따른다. **2026-11-24 국내·국외 부문 병합 4개 도메인 완료(06, 부문 합계 일치). 2026-11-25 CCTM 메커니즘 `cb6r5_ae7_aq` 확정, 국내 `SOAALK` 종분배 추가 후 국내 4부문·병합 재실행([03 §7.3](03_SMOKE_Emission_Improvement_Plan.md#busan-mechanism)).** CMAQ 연계는 별도. **생물성은 SMOKE에서 처리하지 않고 CMAQ 인라인 MEGAN 3.2로 결정(2026-11-11, [03 §9](03_SMOKE_Emission_Improvement_Plan.md#busan-inline-megan)).**
- **MEGAN:** [MEGAN 문서](../megan/00_README_First.md)에서 부산 4개 도메인의 입력 생성 및 수정 변환기 검증 절차를 확인한다. 운영 LDF와 사례 수정본의 일치 확인은 완료되었으며, CCTM 인라인 MEGAN 연결·시험 실행 완료(2026-12-11); 식생배출량 정량 진단은 남아 있다.
- **재설치:** 04 §7.1의 genagmat.f CYCLE 패치와 05 [§6.1](05_HTAP_v32_Reproduction_Checklist.md#htap-install-once)의 smkinven.f 초기화 패치·재컴파일; 새 CASE마다 [§6.2](05_HTAP_v32_Reproduction_Checklist.md#htap-case-install)의 ASSIGNS.emf·실행 스크립트·HTAP 입력 설치를 적용한다. 이전 sizgmat.f 여유 배열 패치는 폐기했다. 전체 신규 설치 재현은 별도 검증 대상이다.
- **설치·생성 파일:** [files/busan/2023capss/](files/busan/2023capss/)에 설치 스크립트·생성기·실행 스크립트를 보관. 대용량 FF10·대리자료는 저장소에 없으며 설치 ZIP 또는 생성기로 만든다.
- **외부 참조파일:** 재현에는 CAPSS 코드리스트 2개 및 운영체계 참조 6개가 필요하다. 8개 파일 모두 [reference/](files/busan/2023capss/reference/)에 등록했다(2026-10-22).

> 번호는 **읽는 순서**를 의미하며 모델 실행의 Phase 번호와는 별개입니다. 이 폴더의 `files/`는 설치용 파일이므로 문서 순서에 포함하지 않습니다.
