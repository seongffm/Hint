# 3일차 인터랙티브 보조자료

제조 장비 건전성 관리(PHM) 입문 과정의 3일차 학습을 돕는 정적 HTML 자료입니다. [목록 페이지](./index.html)에서 주제별 또는 교시별로 52개 학습 페이지를 찾아볼 수 있습니다.

## 시작하기

모든 페이지는 CSS, JavaScript, SVG를 파일 안에 포함한 독립 실행형 자료입니다. 저장소를 내려받은 뒤 `index.html`을 브라우저로 열면 바로 사용할 수 있습니다.

로컬 웹 서버로 열고 싶다면 저장소 루트에서 다음 명령을 실행합니다.

```powershell
python -m http.server --directory projects/manufacturing-equipment-health/resources/day-03-supplementary 8000
```

그런 다음 브라우저에서 `http://localhost:8000`을 엽니다.

## 구성

- `index.html`: 전체 용어·교시별 탐색 화면
- `01_혼동행렬과_F1.html` ~ `52_모델_드리프트와_재학습.html`: 주제별 인터랙티브 학습 페이지

색인은 다음 영역을 묶어 제공합니다.

| 영역 | 주요 내용 |
| --- | --- |
| 이상탐지 기초 | 혼동행렬, F1, ROC/PR, EWMA, CUSUM |
| 특성·통계 기반 진단 | 시간·주파수 특성, 마할라노비스 거리, MSET, One-Class 모델 |
| 지도·비지도 학습 | DBSCAN, 결정트리, 앙상블, 데이터 분할과 일반화 |
| 딥러닝·차원축소 | MLP, CNN, RNN/LSTM, Transformer, 오토인코더, PCA, t-SNE, UMAP |
| 수명예지 | RUL/EOL, Health Index, Paris 법칙, 외삽·유사도 예측, 불확실성 |
| 심화 | 생존분석, 칼만·파티클 필터, 물리·데이터 결합모형, 모델 드리프트 |

교시별 실습 노트북은 [상태진단](../../notebooks/day-03-condition-diagnosis/)과 [수명예지](../../notebooks/day-03-prognostics/) 디렉터리에서 확인할 수 있습니다.

## 관리 원칙

- 제공받은 HTML의 파일명과 내부 상대 링크를 유지해 색인과 각 페이지를 그대로 오갈 수 있게 보관합니다.
- 외부 라이브러리·데이터 다운로드·API 키가 필요하지 않아 오프라인에서도 실행할 수 있습니다.
- 이 자료의 이용과 재배포는 원본 제공 조건 및 사용 권한 범위에 따라야 합니다.
