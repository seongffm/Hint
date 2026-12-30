# 제조 장비 건전성 관리 시스템 설계 실습

NASA C-MAPSS FD001 터보팬 열화 시뮬레이션 자료로 데이터 탐색, 특성 선정, 정상·이상 판정, RUL(잔여수명) 예측을 이어서 다루는 17일차 PHM 설계 실습입니다. 원본 교육 교재 PDF는 재배포 조건을 확인하지 못했으므로 포함하지 않습니다.

## 구성

```text
equipment-health-system-design/
├── notebooks/
│   └── day-17-phm-design/
│       ├── 17일차_오전_노트북1_데이터탐색과_센서시각화.ipynb
│       ├── 17일차_오전_노트북2_특성인자_추출과_선정.ipynb
│       ├── 17일차_오전_노트북3_정상이상_분류와_평가.ipynb
│       ├── 17일차_오후_노트북4_고장예측_데이터준비.ipynb
│       └── 17일차_오후_노트북5_RUL예측모델과_성능해석.ipynb
├── practice-kits/
│   └── day-17-rul-maintenance/      17개 학생용 확장 실습 노트북
├── requirements.txt
└── .gitignore
```

## 17일차 확장 학생용 실습 패키지

[`practice-kits/day-17-rul-maintenance/`](practice-kits/day-17-rul-maintenance/README.md)는 기존의 간결한 5개 C-MAPSS PHM 설계 노트북과 별도로 제공하는 학생용 확장 키트입니다. C-MAPSS·리튬이온 배터리·절삭 공구 자료를 사용해 RUL/용량/마모 예측과 정비·교체 시점 결정을 00–12 및 추가 실습에서 다룹니다.

강사용 정답과 원본 교육 교재 PDF는 포함하지 않습니다. 원본 데이터와 원본 참고 문서도 재배포 조건을 확인하지 않아 제외했으므로, 실행 전 [데이터 배치 안내](practice-kits/day-17-rul-maintenance/데이터/README.md)를 따라 공식 출처에서 직접 받아야 합니다.

```powershell
cd projects/equipment-health-system-design/practice-kits/day-17-rul-maintenance
python -m pip install -r requirements.txt
jupyter lab .
```

## 학습 흐름

1. 엔진·운전 조건·센서 열을 확인하고, 엔진별 센서 시계열을 그립니다.
2. 상수 센서를 제거한 뒤 단조성·추세성·예측성으로 특성 후보를 비교합니다.
3. 엔진 단위로 자료를 나누어 정상·이상 분류와 평가 지표를 비교합니다.
4. RUL 상한과 윈도우 특성을 정해 회귀용 자료를 만듭니다.
5. Random Forest 회귀와 Ridge를 비교하고 RMSE 및 비대칭 정비 점수로 해석합니다.

## 실행

```powershell
cd projects/equipment-health-system-design
python -m pip install -r requirements.txt
jupyter lab notebooks/day-17-phm-design
```

노트북은 `CMAPSSData/train_FD001.txt`를 찾습니다. 없으면 첫 준비 셀이 기존 수업 자료에 설정된 공개 GitHub 미러에서 내려받기를 시도합니다. 네트워크를 사용하지 않으려면 직접 받은 `train_FD001.txt`를 해당 경로에 넣은 뒤 실행하십시오.

Windows의 Jupyter 환경에서 안정적으로 실행되도록 Random Forest는 `n_jobs=1`로 설정했습니다. 병렬 실행보다 느릴 수 있지만, 일부 환경에서 발생하는 joblib 프로세스 권한 오류를 피합니다.

## 데이터 출처와 관리

- 데이터: [NASA C-MAPSS Aircraft Engine Simulator Data](https://data.nasa.gov/dataset/c-mapss-aircraft-engine-simulator-data), NASA PCoE Turbofan Engine Degradation Simulation (FD001).
- 원본 데이터는 이 저장소에 넣지 않습니다. NASA 포털의 배포 상태와 재배포 조건을 먼저 확인하고, 원본에서 직접 내려받아 사용하십시오. 2026년 12월 기준 NASA 포털은 C-MAPSS의 다운로드 가능 여부를 검토 중이라고 안내합니다.
- 이 실습을 준비할 때 확인한 `train_FD001.txt`의 SHA-256은 `963B5E22825B34D8B21C69E1AEB4AF3E647050EB672EE8834BA4B5D91D2DE0F8`입니다. 외부 미러에서 내려받았다면 실행 전에 해시를 확인하십시오.
- `CMAPSSData/`와 노트북 실행 중 생성되는 `work/`는 Git에서 제외합니다.

이 데이터는 실제 항공기 기록이 아니라 C-MAPSS 기반의 열화 시뮬레이션입니다. 실습에서 정한 이상 기준, RUL 상한, 검증 분할은 실제 정비 의사결정에 그대로 적용할 수 없습니다.
