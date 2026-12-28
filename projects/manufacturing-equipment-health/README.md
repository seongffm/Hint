# 제조 장비 건전성 관리(PHM) 입문

제조 설비의 상태 신호를 분석하고, 이상을 탐지·진단하며, 잔여유효수명(RUL)을 예측하는 3일 과정의 실습 자료입니다. JupyterLab 또는 VS Code에서 실행할 수 있습니다.

## 구성

```text
manufacturing-equipment-health/
├── notebooks/
│   ├── day-02-signal-processing/       # 신호처리 수강생 패키지
│   │   ├── labs/student/                # FFT, Filtering, Envelope/STFT, Order, Feature 실습
│   │   ├── supplementary/               # 제공받은 참고 원본 노트북 (핵심 실습과 분리)
│   │   ├── data/                        # 공개 CWRU 데이터 사용 안내
│   │   ├── maps/                        # PPT와 Notebook Cell 연결표
│   │   └── assets/fonts/                # 실습 시각화용 OFL 글꼴
│   ├── day-03-condition-diagnosis/      # CWRU 기반 이상탐지·상태진단
│   │   └── cwru_features.npz            # 실습 2·3·5·6의 입력 특성
│   └── day-03-prognostics/              # Health Index와 RUL 예지
│       └── sim_hi.npz                   # 실습 3~6의 입력 HI 데이터
├── resources/
│   ├── day-03-supplementary/            # 색인과 주제별 HTML 52개로 이루어진 보조자료
│   └── day-03-cwru-analysis/             # CWRU 분석 보고서와 대화형 시각화 10개
├── requirements.txt
└── .gitignore
```

1일차의 PHM 개념과 과정별 학습 연결은 [`docs/curriculum/manufacturing-equipment-health/`](../../docs/curriculum/manufacturing-equipment-health/)에서 확인합니다.

## 보조 참고 노트북

`notebooks/day-02-signal-processing/supplementary/`에는 핵심 실습본을 대체하지 않는 제공 원본 노트북을 보관합니다. 학습 흐름과 실행 안정성을 위해 `labs/student/`의 정리된 실습본은 수정하지 않았습니다.

- `period-04-05/`: Envelope/STFT와 Variable Speed/Order 참고 노트북
- `period-05-06/`: 별도 버전의 Variable Speed/Order 및 Segmentation/Features 참고 노트북
- `period-07/`: Feature Table 참고 노트북

두 Period 5 노트북은 주제와 파일명은 같지만 내용이 다른 자료이므로, 출처 기간별 디렉터리에 분리해 보존합니다. 상세한 구분은 [`supplementary/README.md`](notebooks/day-02-signal-processing/supplementary/README.md)에서 확인할 수 있습니다.

## 3일차 인터랙티브 보조자료

[`resources/day-03-supplementary/`](resources/day-03-supplementary/README.md)에는 3일차 학습을 돕는 독립 실행형 HTML 자료를 둡니다. 색인 페이지 1개와 주제별 페이지 52개로 구성되며, 이상탐지·특성 추출·머신러닝·딥러닝·수명예지를 교시별 또는 주제별로 탐색할 수 있습니다.

- 시작점: [`index.html`](resources/day-03-supplementary/index.html)
- 별도 설치나 외부 라이브러리 없이 브라우저에서 열 수 있습니다.
- 상세 구성과 이용 방법은 [폴더 README](resources/day-03-supplementary/README.md)에서 확인합니다.

## CWRU 분석 지도와 종합보고서

[`resources/day-03-cwru-analysis/`](resources/day-03-cwru-analysis/README.md)는 P1~P6 실습 결과를 한데 연결한 보조자료입니다. 브라우저에서 [분석 지도](resources/day-03-cwru-analysis/01_시각화_해설/index.html)를 열면 파형·특성·이상탐지·상태진단·오분류·일반화 검증을 순서대로 탐색할 수 있습니다. 별도 서버나 외부 라이브러리 없이 실행되며, 상세 해석과 재현 조건은 [종합보고서](resources/day-03-cwru-analysis/02_종합보고서/CWRU_베어링_이상탐지_및_상태진단_분석보고서.md)에서 확인합니다.

보고서의 성능 수치는 교육용 CWRU 데이터와 명시된 분할 조건에서 얻은 결과입니다. 실제 설비 적용 전에는 설비·부하·센서·고장 이력이 분리된 현장 데이터로 별도 검증해야 합니다.

## 실행 방법

프로젝트 폴더에서 필요한 라이브러리를 설치한 후 JupyterLab을 실행합니다.

```powershell
python -m pip install -r requirements.txt
jupyter lab
```

`day-02-signal-processing/requirements.txt`는 신호처리 수강생 패키지만 실행할 때 사용할 수 있는 축소된 의존성 목록입니다. 루트 `requirements.txt`에는 3일차의 UMAP·부스팅 모델·PyTorch 실습까지 포함되어 있습니다.

## 권장 학습 순서

1. 1일차 핵심 노트에서 PHM의 측정 → 신호 분석 → 상태 분류·예측 → 보수 흐름을 확인합니다.
2. `notebooks/day-02-signal-processing/labs/student/00_PPT_Cell_Index_v2_student.ipynb`에서 실습과 Cell ID를 찾습니다.
3. Sampling/FFT/Filtering → Envelope/STFT → 가변속 Order → Feature Table → 공개 데이터 통합 → 심화 Recipe 순으로 실행합니다.
4. 추가 예제 또는 원본 참고 자료가 필요하면 `notebooks/day-02-signal-processing/supplementary/`를 확인합니다.
5. `notebooks/day-03-condition-diagnosis/`에서 P1부터 P6까지 실행해 특성 생성, 임계치·One-Class 모델·MSET 이상탐지, 지도학습 진단, 특성공간 시각화를 학습합니다.
6. CWRU 결과를 종합하려면 `resources/day-03-cwru-analysis/01_시각화_해설/index.html`을 열어 P1~P6 결과와 부하별 검증을 함께 살펴봅니다.
7. `notebooks/day-03-prognostics/`에서 Q1부터 Q6까지 실행해 물리 모델, Health Index 품질, 외삽·유사도·시계열 기반 RUL 예지를 비교합니다.

`cwru_features.npz`와 `sim_hi.npz`는 후속 실습이 바로 실행되도록 제공됩니다. P1과 Q2는 각각 해당 파일을 다시 만들 수 있습니다. P1 및 2일차의 공개데이터 통합 실습은 외부 공개 데이터를 사용할 수 있으며, 2일차 패키지는 검증된 로컬 데이터·공식 URL·합성 데이터 순으로 동작합니다.

## 자료 관리

- 원본 교육 교재 PDF와 PPT는 저작권 및 재배포 조건에 따라 저장소에 포함하지 않습니다. 과정 제공 경로에서 원문을 확인합니다.
- 노트북은 실행 출력과 실행 횟수를 제거한 상태로 관리합니다.
- 외부 데이터를 내려받아 생성되는 `cwru_cache/`와 선택 실습의 산출물은 커밋하지 않습니다.
