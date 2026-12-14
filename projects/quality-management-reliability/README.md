# 품질관리기법 및 신뢰성분석 기초

품질관리와 신뢰성분석 기초 과정의 실습 노트북과 데이터입니다. 실습은 Jupyter Notebook 또는 VS Code에서 열 수 있습니다.

## 구성

```text
quality-management-reliability/
├── notebooks/
│   ├── day-01-quality-control/       # 손실함수, 강건설계, SPC, 관리도 실습
│   └── day-03-lifetime-analysis/     # 수명자료 분석 실습
└── data/
    └── day-03-lifetime-analysis/     # 완전자료와 관측중단 수명자료
```

## 학습 순서

1. `notebooks/day-01-quality-control/`의 노트북으로 손실함수, 강건설계, SPC, 관리도를 실습합니다.
2. `notebooks/day-03-lifetime-analysis/수명자료분석.ipynb`를 실행해 수명 데이터를 분석합니다.

수명분석 노트북은 `data/day-03-lifetime-analysis/`의 CSV 파일을 입력으로 사용합니다. 노트북을 이동하거나 복제하면 데이터 파일의 상대 경로도 함께 확인하세요.

## 포함 자료

| 구분 | 내용 |
| --- | --- |
| 1일차 | 손실함수와 강건설계, 강건설계 8단계, SPC 검출 규칙, Xbar-R-S 관리도, 특수 관리도 |
| 3일차 | 수명자료 분석과 완전자료, 우측·임의 관측중단자료 |

## 교재

품질경영·품질관리 교재와 품질관리기법·신뢰성분석 교재는 [`docs/curriculum/quality-management/`](../../docs/curriculum/quality-management/)에 과정 일차별로 정리했습니다. Taguchi 참고 자료도 함께 제공합니다.
