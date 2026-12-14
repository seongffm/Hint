# Hint

개인 프로젝트와 학습 자료를 목적별로 관리하는 저장소입니다.

## 프로젝트

| 프로젝트 | 설명 | 경로 |
| --- | --- | --- |
| [AI 기반 제조 데이터 분석](./projects/ai-manufacturing-data/README.md) | 제조 데이터 분석 실습 노트북과 웨이퍼 이미지 분류 웹앱 | `projects/ai-manufacturing-data/` |
| [품질관리기법 및 신뢰성분석](./projects/quality-management-reliability/README.md) | 품질관리, 공정관리, 수명분석 학습 자료와 실습 | `projects/quality-management-reliability/` |
| [취준 루틴](./projects/chwijun-routine/README.md) | 취업 준비 기록과 알림 서비스 | `projects/chwijun-routine/` |

## 학습 문서

[학습 문서 색인](./docs/README.md)에는 현재 프로젝트와 직접 연결되는 교육 PDF 15개를 정리했습니다.

## 저장소 구조

```text
Hint/
├── projects/                         # 독립적으로 실행하거나 학습하는 프로젝트
│   ├── ai-manufacturing-data/
│   ├── quality-management-reliability/
│   └── chwijun-routine/
└── docs/                             # 프로젝트와 직접 연결되는 교육·참고 문서
    └── curriculum/
        ├── ai-manufacturing-data/
        ├── quality-management/
        └── smart-manufacturing/
```

각 프로젝트의 `README.md`에는 목적, 구성, 실행 또는 활용 방법을 기록합니다. 환경 변수와 인증 정보, 개인 정보가 포함된 파일은 커밋하지 않습니다. PDF는 수강·열람 권한이 확인된 자료만 추가하고, 개인 증명서·이력서·동의서 등은 `private/`에만 보관합니다.
