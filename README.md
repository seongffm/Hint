# Hint

개인 프로젝트와 학습 자료를 목적별로 관리하는 저장소입니다.

## 프로젝트

| 프로젝트 | 설명 | 경로 |
| --- | --- | --- |
| [AI 기반 제조 데이터 분석](./projects/ai-manufacturing-data/README.md) | 제조 데이터 분석 실습 노트북과 웹 애플리케이션 | `projects/ai-manufacturing-data/` |
| [품질관리기법 및 신뢰성분석 기초](./projects/quality-management-reliability/README.md) | 품질관리·공정관리·수명분석 실습 자료와 실습 패키지 | `projects/quality-management-reliability/` |
| [제조 장비 건전성 관리(PHM) 입문](./projects/manufacturing-equipment-health/README.md) | 신호처리, 이상탐지·상태진단, 예지보전 실습과 3일차 인터랙티브 보조자료 | `projects/manufacturing-equipment-health/` |
| [제조 장비 건전성 관리 시스템 구축·운영](./projects/equipment-health-system-operations/README.md) | 설비 상태 모니터링, 경보, 정비요청 연계를 익히는 실습 | `projects/equipment-health-system-operations/` |
| [제조 장비 건전성 관리 시스템 설계](./projects/equipment-health-system-design/README.md) | C-MAPSS 기반 특성 선정, 이상 판정, RUL 예측 실습 | `projects/equipment-health-system-design/` |
| [취준 루틴](./projects/chwijun-routine/README.md) | 취업 준비 기록과 알림 서비스 | `projects/chwijun-routine/` |

## 학습 문서

[학습 핵심 노트](./docs/README.md)에서 교육 교재와 연결한 자체 작성 노트를 확인할 수 있습니다. 교육 교재 PDF 원문은 저장소에 포함하지 않습니다.

## 저장소 구조

```text
Hint/
├── projects/                         # 독립적으로 실행하거나 학습하는 프로젝트
│   ├── ai-manufacturing-data/
│   ├── quality-management-reliability/
│   ├── manufacturing-equipment-health/
│   ├── equipment-health-system-operations/
│   ├── equipment-health-system-design/
│   └── chwijun-routine/
└── docs/                             # 공개 가능한 문서와 학습 핵심 노트
    └── curriculum/                   # 원본 교재를 요약한 자체 작성 노트
```

각 프로젝트의 `README.md`에는 목적, 구성, 실행 또는 사용 방법을 기록합니다. 환경 변수·인증 정보·개인정보가 포함된 파일은 커밋하지 않습니다. 교육 자료는 재배포 권한을 확인한 항목만 추가하고, 개인 증명서·이력서·동의서 등은 `private/`에만 보관합니다. 추가 기준과 점검 절차는 [CONTRIBUTING.md](./CONTRIBUTING.md)를 따릅니다.
