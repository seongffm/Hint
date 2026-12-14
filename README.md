# Hint

개인 프로젝트와 학습 자료를 관리하는 모노레포입니다.

## 프로젝트

| 프로젝트 | 설명 | 경로 |
|---|---|---|
| [AI 기반 제조 데이터 분석](./projects/ai-manufacturing-data/README.md) | 제조 데이터 분석 실습 노트북 33개 | `projects/ai-manufacturing-data/` |
| [취준 루틴](./projects/chwijun-routine/README.md) | 취업 준비 기록 대시보드 | `projects/chwijun-routine/` |

## 구조

```text
Hint/
├── projects/  # 독립적으로 실행·배포하는 프로젝트
├── docs/      # 프로젝트 간 공유하는 문서
└── assets/    # 프로젝트 간 공유하는 리소스
```

각 프로젝트는 자체 `README.md`에 목적, 구성, 실행 또는 배포 방법을 기록합니다. 환경 변수와 접근 토큰 등 민감한 값은 커밋하지 않습니다.
