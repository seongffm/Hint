# 실습 01. 주조 품질보증 데이터 분석

다이캐스팅 주조 공정 데이터를 이용해 Shot 단위의 정상 상태와 Exfoliation(박리) 불량을 구분하는 전 과정을 실습합니다. 원본 데이터 로딩부터 전처리, 탐색적 분석, 데이터 분할, 모델 학습, 독립 Test 평가까지 5개 Notebook을 순서대로 실행합니다.

## 배포 자료 구성

```text
실습01_주조_품질보증/
├─ README.md
├─ requirements.txt
├─ 데이터/
│  └─ source/
│     └─ DieCasting_Quality_Raw_Data.csv
├─ 실습_코드/
│  ├─ 01_데이터로딩_Shot전처리_상세설명.ipynb
│  ├─ 02_Exfoliation_EDA_상세설명.ipynb
│  ├─ 03_데이터분할_SMOTE_상세설명.ipynb
│  ├─ 04_GradientBoosting_모델학습_상세설명.ipynb
│  └─ 05_독립Test_성능평가_상세설명.ipynb
└─ 분석_Persona/
   └─ 주조_품질분석_Persona.md
```

배포 자료에는 원본 데이터, 5개 Notebook, 분석 Persona, 실행 환경 파일과 본 안내 문서가 포함됩니다. 전처리 데이터, 분석 결과, 그림, 모델은 Notebook 실행 과정에서 자동으로 생성됩니다.

## 실행 환경

- Python 3.10 이상
- Jupyter Notebook, JupyterLab 또는 VS Code
- 64-bit Python 권장

실습 폴더를 터미널의 현재 위치로 지정한 뒤 필요한 패키지를 설치합니다.

```powershell
python -m pip install -r requirements.txt
jupyter lab
```

Notebook은 상대경로를 사용합니다. `실습01_주조_품질보증` 폴더 또는 `실습_코드` 폴더를 기준으로 실행해야 합니다.

## 분석 순서

Notebook을 반드시 01번부터 05번까지 순서대로 실행합니다.

| 순서 | Notebook | 주요 작업 | 자동 생성 자료 |
|---:|---|---|---|
| 01 | `01_데이터로딩_Shot전처리_상세설명.ipynb` | 원본 로딩, Cavity 판정 통합, 결측 Shot 제외 | 전체 Shot 데이터, 메타데이터, 제외 목록 |
| 02 | `02_Exfoliation_EDA_상세설명.ipynb` | 정상·Exfoliation 기초통계, 분포, 상관관계, PCA·K-Means | EDA 통계표와 그림 |
| 03 | `03_데이터분할_SMOTE_상세설명.ipynb` | 원본 Shot 기준 Train/Test 분할, SMOTE 조건 확인 | Train·Test 데이터 |
| 04 | `04_GradientBoosting_모델학습_상세설명.ipynb` | Train OOF 예측, 임계값 선정, 모델 학습 | 모델 2개, 설정, OOF 결과 |
| 05 | `05_독립Test_성능평가_상세설명.ipynb` | 저장 모델의 독립 Test 성능 비교 | 최종 평가표, 예측 결과, 혼동행렬 |

단계별 연결 관계는 다음과 같습니다.

```text
원본 CSV
  → 01 전처리 데이터·메타데이터
  → 02 EDA 결과
  → 03 Train·Test 데이터
  → 04 학습 모델·설정
  → 05 독립 Test 평가 결과
```

앞 단계의 출력이 다음 단계의 입력이므로 중간 Notebook부터 실행하면 필수 파일이 없어 오류가 발생할 수 있습니다.

## Notebook별 입력과 산출물

각 Notebook은 아래 파일을 읽고 정해진 상대경로에 결과를 저장합니다. 같은 Notebook을 다시 실행하면 동일한 이름의 산출물은 최신 실행 결과로 덮어씁니다.

| 순서 | 주요 입력 | 생성·갱신 폴더 | 생성·갱신 파일 |
|---:|---|---|---|
| 01 | `데이터/source/DieCasting_Quality_Raw_Data.csv` | `데이터/processed`, `데이터/metadata` | `01_shot_all.csv`, `excluded_missing_shots.csv`, `casting_quality_shot.json` |
| 02 | `데이터/processed/01_shot_all.csv`, `데이터/metadata/casting_quality_shot.json` | `결과/eda`, `결과/figures/eda` | `normal_vs_exfoliation_statistics.csv`, 분포·상관관계·PCA/K-Means 그림 3개 |
| 03 | `데이터/processed/01_shot_all.csv`, `데이터/metadata/casting_quality_shot.json` | `데이터/processed` | `02_shot_train.csv`, `03_shot_test.csv` |
| 04 | `데이터/processed/02_shot_train.csv`, `데이터/metadata/casting_quality_shot.json` | `결과/model`, `모델` | OOF 성능표·예측값·임계값 탐색 결과, 학습 설정, Gradient Boosting 모델 2개 |
| 05 | `데이터/processed/03_shot_test.csv`, `데이터/metadata/casting_quality_shot.json`, `모델`의 학습 설정·모델 2개 | `결과/evaluation`, `결과/figures/evaluation` | `final_test_summary.csv`, `final_test_predictions.parquet`, `confusion_matrices.png` |

02번 그림의 정확한 파일명은 `normal_vs_exfoliation_histograms.png`, `normal_vs_exfoliation_correlations.png`, `actual_vs_kmeans_same_pca_space.png`입니다. 04번은 `gradient_boosting_training_oof_metrics.csv`, `gradient_boosting_exfoliation_oof.parquet`, `gradient_boosting_threshold_search.csv`, `training_config.json`, `gradient_boosting_exfoliation_original.joblib`, `gradient_boosting_exfoliation_smote25.joblib`을 생성합니다.

## 자동 생성되는 폴더

전체 실행 후 다음 폴더가 자동으로 추가됩니다.

```text
데이터/
├─ processed/
│  ├─ 01_shot_all.csv
│  ├─ 02_shot_train.csv
│  └─ 03_shot_test.csv
└─ metadata/
   ├─ excluded_missing_shots.csv
   └─ casting_quality_shot.json
결과/
├─ eda/
│  └─ normal_vs_exfoliation_statistics.csv
├─ model/
│  ├─ gradient_boosting_training_oof_metrics.csv
│  ├─ gradient_boosting_exfoliation_oof.parquet
│  └─ gradient_boosting_threshold_search.csv
├─ evaluation/
│  ├─ final_test_summary.csv
│  └─ final_test_predictions.parquet
└─ figures/
   ├─ eda/
   │  ├─ normal_vs_exfoliation_histograms.png
   │  ├─ normal_vs_exfoliation_correlations.png
   │  └─ actual_vs_kmeans_same_pca_space.png
   └─ evaluation/
      └─ confusion_matrices.png
모델/
├─ gradient_boosting_exfoliation_original.joblib
├─ gradient_boosting_exfoliation_smote25.joblib
└─ training_config.json
```

## 분석 Persona 사용법

`분석_Persona/주조_품질분석_Persona.md`는 Notebook 실행에 필요한 코드 파일은 아니지만, 결과를 일관되게 해석하기 위한 기준 문서입니다.

05번 평가까지 완료한 후 Persona를 참고하여 다음을 확인합니다.

- 불량 재현율과 Balanced Accuracy를 중심으로 해석했는가
- 불량 검출 증가와 정상 오탐 증가를 함께 설명했는가
- Test 데이터를 학습이나 임계값 선정에 사용하지 않았는가
- 상관관계를 원인 관계로 단정하지 않았는가
- 모델 결과를 현장 운영 기준으로 바로 확정하지 않고 한계를 제시했는가

## 주요 분석 원칙

- 분석 단위는 개별 Cavity가 아니라 Shot입니다.
- 정상 Shot과 Exfoliation이 포함된 Shot을 비교합니다.
- 데이터 분할과 모델의 난수 기준은 `random_state=1234`입니다.
- SMOTE는 Train의 교차검증 학습 Fold 내부에서만 적용합니다.
- 독립 Test 데이터에는 SMOTE를 적용하지 않습니다.
- 일반 Accuracy만 사용하지 않고 재현율, Balanced Accuracy, 정상 오탐을 함께 확인합니다.

## 완료 확인

- [ ] 01번 Notebook에서 전처리 데이터와 메타데이터가 생성됨
- [ ] 02번 Notebook에서 EDA 통계표와 그림이 생성됨
- [ ] 03번 Notebook에서 Train·Test 데이터가 생성됨
- [ ] Train과 Test의 Shot ID가 중복되지 않음
- [ ] 04번 Notebook에서 두 조건의 모델과 설정 파일이 생성됨
- [ ] 임계값이 Train OOF 예측에서 선정됨
- [ ] 05번 Notebook에서 독립 Test 평가표와 혼동행렬이 생성됨
- [ ] Persona 기준에 따라 성능과 한계를 함께 설명할 수 있음

## 문제 해결

- `FileNotFoundError`: 01번부터 순서대로 실행했는지와 현재 실행 폴더를 확인합니다.
- `ModuleNotFoundError`: `python -m pip install -r requirements.txt`를 다시 실행합니다.
- 한글 글꼴 경고: Windows에서 `맑은 고딕` 설치 여부를 확인합니다.
- 결과가 기준과 다름: Notebook 실행 순서와 `random_state=1234` 설정을 확인합니다.
