13일차 신호처리 코딩 실습 — 수강생용
========================================

이 패키지는 PowerPoint와 연결된 6개 핵심 Notebook과 PPT/Cell 찾아보기를 제공합니다.
모든 핵심 Notebook은 코드를 먼저 고치지 않고 위에서 아래로 Run All할 수 있습니다.

빠른 시작
---------
로컬 환경:
1. 압축을 푼 최상위 폴더에서 현재 Python 실행기로 `-m pip install -r requirements.txt`를 실행합니다.
2. labs/student의 원하는 핵심 Notebook을 열고 Run All합니다.
3. 첫 설정 Cell의 `[DAY13 ENV]`에서 실행환경, package root, output root,
   `default_writes=off`를 확인합니다.

Colab:
1. 패키지 전체를 업로드해 압축을 풀거나 Notebook 하나만 업로드합니다.
2. Notebook을 열고 Run All합니다. 필요한 모듈이 없으면 첫 설정 Cell이 현재 Python에 맞는
   설치 명령을 안내합니다.
3. Notebook만 업로드한 경우에도 합성 데이터 fallback으로 기본 흐름을 실행할 수 있습니다.

실행 순서
---------
각 Notebook은 독립 실행이 가능하지만, 강의에서는 Sampling/FFT/Filter → Envelope/STFT →
가변속 Order → Feature Table → 공개데이터 통합 → 심화 Recipe 순서를 권장합니다.

선택 실험
---------
각 핵심 Notebook 마지막의 `선택 실험 | 코드를 바꿔 테스트하는 방법`을 사용합니다.
기본 설정은 `enabled=False`이며 기본 Run All 결과에는 영향을 주지 않습니다. 실험할 때는
변수 하나만 바꾸고 안내된 설정 Cell과 대상 Cell을 다시 실행해 비교한 뒤 복원값으로 되돌립니다.

PPT 연동
--------
각 연결 카드의 페이지와 Cell ID를 확인하거나 PPT/Cell 찾아보기 Notebook 및
maps/PPT_CELL_MAP.json을 사용합니다. PowerPoint 파일 자체는 이 ZIP에 포함되지 않습니다.
함께 사용할 파일명과 페이지 범위는 PPT_REFERENCE.txt에 있습니다.

데이터와 저장
-------------
CWRU 원본 MAT는 재배포하지 않습니다. Lab E는 검증된 CWRU_DIR 또는 package 밖 runtime cache를
먼저 사용하고, 없으면 공식 대학 URL에서 직접 받아 SHA-256과 SciPy 구조를 검증합니다. 네트워크가
없거나 검증에 실패하면 synthetic fallback으로 Run All을 계속합니다. 자세한 출처·해시·Colab/로컬
설정은 data/CWRU_README.txt를 확인하십시오. 그림과 CSV 저장은 기본 비활성이고, 저장을 켠 경우에만
DAY13_OUTPUT_ROOT가 가리키는 별도 폴더를 사용합니다.
