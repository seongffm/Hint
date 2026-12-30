# 17일차 실습 · 수명 예측과 정비 시점 정하기

> 이 경로는 공개 가능한 **학생용** 확장 실습 배포본입니다. 강사용 정답·완성 작업문서, 원본 교육 교재 PDF, 원본 데이터와 함께 배포된 참고 문서는 포함하지 않습니다.

이 실습은 같은 방법을 세 자료에 적용합니다. C-MAPSS 터보팬의 남은수명(RUL), NASA 리튬이온 배터리의 현재 용량, 절삭 공구의 마모를 예측하고 예측구간을 사용해 정비·교체 시점을 정합니다. 기존 프로젝트의 간결한 5개 C-MAPSS PHM 설계 노트북과 달리, 이 키트는 학생이 직접 작업문서와 모델을 완성하는 00–12 및 추가 실습 4개를 제공합니다.

## 시작하기

1. Python 3.10 이상 환경에서 아래 명령을 실행합니다.

   ```powershell
   cd projects/equipment-health-system-design/practice-kits/day-17-rul-maintenance
   python -m pip install -r requirements.txt
   jupyter lab .
   ```

2. 원본 자료를 공식 출처에서 직접 받은 뒤, [데이터 배치 안내](데이터/README.md)의 파일명과 위치대로 넣습니다. 저장소에는 원본 데이터가 없습니다.
3. `D17_실습00_작업문서_만들기.ipynb`부터 순서대로 진행합니다. C-MAPSS는 01–05, 배터리는 06–09, 공구는 10–12이고, `D17_추가_` 노트북은 기본 실습 뒤에 진행합니다.
4. 실습 00·06·10에서 만드는 `분석_Persona/`, `작업문서/`, 실행 결과 `내결과/`는 학습자별 산출물이며 Git에서 제외됩니다.

각 노트북은 설명과 빈 코드 칸을 함께 제공합니다. `AGENTS.md`, 해당 자료의 `자료설명서.md`, 원본 파일을 AI 도구에 제공해 코드를 작성하고, 받은 코드를 빈 칸에서 실행하는 방식으로 진행합니다.

## 구성

```text
day-17-rul-maintenance/
├─ D17_실습00_…ipynb                 작업문서 만들기
├─ D17_실습01_… ~ D17_실습05_…       C-MAPSS RUL·정비 시점
├─ D17_실습06_… ~ D17_실습09_…       배터리 용량·교체 시점
├─ D17_실습10_… ~ D17_실습12_…       절삭 공구 마모·교체 시점
├─ D17_추가_…ipynb                   엔진 100대·튜닝·공구 강철 추가 실습
├─ 도구/CMAPSS_준비.py               C-MAPSS 준비 코드
├─ 데이터/
│  ├─ README.md                       원본 데이터 확보·배치 안내
│  ├─ CMAPSS/자료설명서.md
│  ├─ 배터리/자료설명서.md
│  └─ 공구/자료설명서.md
├─ AGENTS.md                          AI 협업 규칙
└─ requirements.txt
```

## 실행 환경 참고

- `xgboost` 또는 TensorFlow가 없는 환경에서는 해당 모델 비교 부분만 건너뛰고 나머지 실습을 진행할 수 있습니다.
- Windows Jupyter 환경의 joblib 권한 오류를 피하기 위해 C-MAPSS Random Forest는 단일 프로세스(`n_jobs=1`)로 설정했습니다. 병렬 실행보다 느릴 수 있습니다.
- 원본 파일은 수정하지 말고, 자료별 `자료설명서.md`에 적힌 학습·검증·시험 분할을 지킵니다. 특히 배터리 B0018과 공구 9–12번 기록은 최종 확인용으로만 사용합니다.

## 자료 출처와 사용 범위

원본 데이터는 공식 페이지에서 내려받을 수 있지만, 이 저장소는 재배포 조건을 별도로 확인·승계하지 않았습니다. 따라서 원본 데이터·원본 `README.txt`·PDF는 커밋하지 않았습니다. 사용 전 각 출처의 현재 조건을 확인한 뒤 직접 내려받으세요.

- [NASA C-MAPSS Jet Engine Simulated Data](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)
- [NASA Li-ion Battery Aging Datasets](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)
- [NASA Milling Wear](https://data.nasa.gov/dataset/milling-wear)

C-MAPSS는 실제 항공기 운항 기록이 아니라 열화 시뮬레이션 자료입니다. 이 실습에서 정한 RUL 임계값과 정비 기준은 학습용 가정이므로 실제 정비 의사결정에 그대로 사용하면 안 됩니다.
