# 품질문제 해결 실습 패키지

품질 문제 해결 과정에서 사용하는 세 가지 독립 실습 패키지입니다. 각 패키지는 데이터, Notebook, 실행 환경과 분석 안내를 한곳에 두어 개별적으로 실행할 수 있습니다.

| 패키지 | 주제 | 주요 입력 자료 |
| --- | --- | --- |
| `Exercise_Diecasting/` | 다이캐스팅 Shot 단위 품질보증 분석 | 원본·가공 CSV, Notebook 5개, 모델·결과 |
| `02-model-car-alt/` | 모형자동차 가속수명시험(ALT) | Excel, Notebook 2개, 공통 Python 모듈 |
| `03-accelerated-life-modeling/` | 온도 가속수명모델 적합 | CSV 2개, Notebook 2개 |

## 실행 방법

실행할 패키지 폴더에서 필요한 라이브러리를 설치한 뒤 Jupyter를 엽니다.

```powershell
python -m pip install -r requirements.txt
jupyter lab
```

Notebook은 각 패키지 안의 `실습_코드` 또는 `실습코드` 폴더에서 실행하세요. `03-accelerated-life-modeling`을 다른 위치에서 실행할 때는 `LIFETIME_PRACTICE_DIR` 환경 변수에 해당 패키지 경로를 지정할 수 있습니다.

## 파일 관리

- 입력 CSV와 Excel, Notebook, 분석 안내 문서는 저장소에 포함합니다.
- 실행 중 생성되는 `결과`, `모델`, 전처리 데이터와 캐시는 `.gitignore`로 제외합니다.
- Notebook은 실행 출력과 개인 식별 가능 실행 메타데이터를 제거한 상태로 관리합니다.
- `Exercise_Diecasting/`은 사용자가 추가한 완성형 분석 폴더이므로, 해당 폴더 안의 `Data`, `model`, `results` 자료를 함께 보존합니다.

교재 PDF의 대체 참고 노트는 [`docs/curriculum/quality-management/quality-problem-solving/`](../../../docs/curriculum/quality-management/quality-problem-solving/)에서 확인할 수 있습니다.
