Lab E CWRU 공식 데이터 사용 안내
================================

1. 패키지에 원본 MAT를 넣지 않은 이유
------------------------------------
Case Western Reserve University Bearing Data Center는 공개 다운로드 페이지와 원본 MAT 링크를
제공하지만, 해당 페이지에서 원본 파일의 재배포를 명시적으로 허용하는 라이선스 문구는 확인되지
않았습니다. 따라서 이 교육 패키지는 원본 MAT를 복제해 포함하지 않고, 사용자가 실행할 때 공식
대학 서버에서 직접 내려받도록 구성했습니다.

공식 안내: https://engineering.case.edu/bearingdatacenter/download-data-file
정상 데이터: https://engineering.case.edu/bearingdatacenter/normal-baseline-data
12 kHz Drive-End 결함 데이터:
https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data

2. Run All 동작 순서
--------------------
Lab E의 e01-load-contract 셀은 다음 순서로 데이터 소스를 선택합니다.

1) CWRU_DIR로 지정했거나 Notebook과 함께 올린 로컬 폴더의 검증된 파일
2) package 밖 runtime cache에 이미 있는 검증된 파일
3) CWRU 공식 URL에서 직접 다운로드한 뒤 검증한 파일
4) 네트워크/의존성/검증 오류 시 deterministic synthetic fallback

자동 다운로드는 기본으로 켜져 있습니다. 인터넷 사용을 원하지 않으면 Notebook 실행 전에
환경변수 DAY13_CWRU_FETCH=0을 설정하십시오. 코드를 수정할 필요는 없습니다.

Colab 예:
    import os
    os.environ["DAY13_CWRU_FETCH"] = "0"   # offline 실행 때만 선택

로컬 PowerShell 예:
    $env:DAY13_CWRU_FETCH = "0"

3. 고정 검증 목록
-----------------
조건        파일      bytes      SHA-256
Normal      97.mat    3903344    16bf48babcf1c7ac224bc1a81cd9eafdb27e42d5cf559761907e067e8eeadf3c
InnerRace   105.mat   2910768    f80b0ea04fd06b372a0eaec7c056543ea37e4bb4727a5b173d2a5bacd2aa9cab
Ball        118.mat   2942112    b00628f8dd8d1d930af77fa465d1e5cdb385fe259489053f91f3680bda7f640e

공식 원본 URL:
https://engineering.case.edu/sites/default/files/97.mat
https://engineering.case.edu/sites/default/files/105.mat
https://engineering.case.edu/sites/default/files/118.mat

예상 핵심 변수:
97.mat  : X097_DE_time (243938,1), X097RPM (1,1)
105.mat : X105_DE_time (121265,1), X105RPM (1,1)
118.mat : X118_DE_time (122571,1), X118RPM (1,1)

Notebook은 파일 크기와 SHA-256을 먼저 확인하고, SciPy whosmat으로 변수명/shape/type을 확인한
다음 loadmat으로 finite numeric signal과 scalar RPM을 다시 확인합니다. 모든 관문을 통과한
파일만 실제 데이터로 사용합니다. partial 파일은 검증 성공 후에만 원자적으로 cache 파일명이
되며, checksum이나 key 검증 실패 시 partial 파일은 삭제됩니다.

4. Cache 위치와 package 무변경 원칙
-----------------------------------
Colab: /content/.cache/day13_cwru_official
로컬: Python tempfile.gettempdir()/day13_signal_processing_cache/cwru

cache는 압축을 푼 package, assets, data, DAY13_OUTPUT_ROOT 안에 만들어지지 않습니다. 따라서
Run All 후에도 송부 package와 Notebook 파일은 바뀌지 않습니다. Colab runtime을 초기화하면
cache가 사라질 수 있으므로 다음 session에서는 다시 공식 다운로드하거나 Google Drive의 별도
폴더를 CWRU_DIR로 지정할 수 있습니다.

5. 수동 업로드 또는 보관 데이터 사용
-------------------------------------
아래처럼 세 파일을 한 폴더에 두고 CWRU_DIR를 지정합니다.

<CWRU_DIR>/97.mat
<CWRU_DIR>/105.mat
<CWRU_DIR>/118.mat

Colab에서 세 파일을 /content/cwru에 올린 경우:
    import os
    os.environ["CWRU_DIR"] = "/content/cwru"

로컬에서는 운영체제 환경변수 CWRU_DIR에 해당 폴더를 지정합니다. 이 경로의 파일도 같은
SHA-256과 SciPy 구조 검증을 통과해야 하며, 실패하면 사용하지 않습니다.

6. 의존성과 fallback 해석
-------------------------
실제 MAT 검증에는 scipy>=1.11이 필요합니다. 패키지 전체를 사용하는 경우 requirements.txt를
먼저 설치하십시오. Colab 기본 환경에는 보통 SciPy가 포함되어 있습니다. SciPy가 없거나
네트워크가 차단되어도 Lab E Run All은 synthetic_fallback으로 끝까지 실행됩니다. 화면에
[FALLBACK]이 보이면 그 결과는 코드 흐름 학습용이며 실제 CWRU 분석 결과로 인용하지 않습니다.
