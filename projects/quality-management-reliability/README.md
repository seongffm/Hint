# 품질관리기법 및 신뢰성분석 기초

품질관리와 신뢰성분석 기초 과정의 교재와 실습 자료입니다. 실습은 Jupyter Notebook 또는 VS Code에서 열 수 있습니다.

## 구성

```text
quality-management-reliability/
├── course-materials/
│   ├── day-01-quality-control/       # 품질관리기법 1일차 교재
│   ├── day-02-quality-management/    # 품질관리기법 2일차 교재
│   └── day-03-reliability-analysis/  # 신뢰성분석 3일차 교재와 Taguchi 참고 자료
├── notebooks/
│   ├── day-01-quality-control/       # 손실함수, 강건설계, SPC, 관리도 실습
│   └── day-03-lifetime-analysis/     # 수명자료 분석 실습
└── data/
    └── day-03-lifetime-analysis/     # 완전자료와 관측중단 수명자료
```

## 학습 순서

1. `course-materials/day-01-quality-control/`의 교재와 `notebooks/day-01-quality-control/` 실습을 진행합니다.
2. `course-materials/day-02-quality-management/`의 교재로 품질경영 내용을 학습합니다.
3. `course-materials/day-03-reliability-analysis/`의 교재를 참고해 `notebooks/day-03-lifetime-analysis/수명자료분석.ipynb`를 실행합니다.

수명분석 노트북은 `data/day-03-lifetime-analysis/`의 CSV 파일을 입력으로 사용합니다. 노트북을 이동하거나 복제하면 데이터 파일의 상대 경로도 함께 확인하세요.

## 포함 자료

| 구분 | 내용 |
| --- | --- |
| 1일차 | 손실함수와 강건설계, 강건설계 8단계, SPC 검출 규칙, Xbar-R-S 관리도, 특수 관리도 |
| 2일차 | 품질관리기법 및 신뢰성분석 기초 교재 |
| 3일차 | 수명자료 분석, 완전자료와 우측·임의 관측중단자료, Taguchi 품질공학 참고 자료 |
