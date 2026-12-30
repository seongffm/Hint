# 제조 장비 건전성 관리 시스템 구축·운영

설비 상태 모니터링 결과를 경보·정비요청으로 연결하고, 공정·설비 이상을 탐지하는 교육용 실습입니다. 15일차 오후 노트북은 외부 데이터 없이 생성한 3라인 컨베이어 감속기 5대의 진동 RMS 시계열을 사용하므로, 설치 후 바로 실행할 수 있습니다. 16일차 패키지는 공개 조건을 명시한 TEP·HAI 자료를 사용합니다.

## 포함 자료와 원본 교재 정책

- 포함: 15일차 오후 `설비상태모니터링과_경보정비연계` Jupyter Notebook과 16일차 학생용 이상 감지 실습 패키지
- 안내: 15·16일차 교재의 범위와 원문 접근 방법은 [`docs/curriculum/equipment-health-system-operations/`](../../docs/curriculum/equipment-health-system-operations/README.md)에 정리했습니다.
- 제외: 원본 교육 교재 PDF는 재배포 조건이 확인되지 않아 저장소에 포함하지 않습니다.

## 구성

```text
equipment-health-system-operations/
├── notebooks/
│   └── day-15-monitoring-maintenance/
│       └── 15일차_오후_실습_설비상태모니터링과_경보정비연계.ipynb
├── practice-kits/
│   └── day-16-anomaly-detection/    # TEP·HAI 학생용 실습, 데이터·출처 포함
├── requirements.txt
└── .gitignore
```

## 실습 흐름

1. 60일치 시간별 진동 RMS를 만들고 설비별 분포·최댓값을 확인합니다.
2. 24시간 이동평균으로 부하 변동과 잡음보다 긴 열화 추세를 봅니다.
3. 주의·경보·트립의 세 임계값을 직접 정하고 상태를 판정합니다.
4. 경보·트립을 정비요청으로 만들되, 같은 설비의 중복 경보를 시간 창으로 묶습니다.
5. 현재 상태, 최초 이상, 정비요청 수를 대시보드 형태로 정리하고 임계값별 조기발견 시간과 오탐 건수를 비교합니다.

## 16일차 이상 감지 패키지

[`practice-kits/day-16-anomaly-detection/`](./practice-kits/day-16-anomaly-detection/README.md)는 학생용 실습만 담습니다. TEP 화학공정과 HAI 보일러 제어 설비 자료로 관리도, Isolation Forest, 회귀, Random Forest, LSTM을 비교합니다. 강사용 정답·완성 프롬프트·원본 교재 PDF는 포함하지 않습니다.

실습 패키지 폴더에서 별도의 의존성을 설치한 뒤 노트북을 엽니다.

```powershell
cd projects/equipment-health-system-operations/practice-kits/day-16-anomaly-detection
python -m pip install -r requirements.txt
jupyter lab
```

TEP 데이터는 같은 폴더의 `데이터/TEP/LICENSE`를 보존해야 하며, HAI 원본·파생 자료에는 [`데이터/HAI/출처와_라이선스.md`](./practice-kits/day-16-anomaly-detection/데이터/HAI/출처와_라이선스.md)의 출처 및 CC BY-SA 4.0 조건이 적용됩니다. 학습자가 만드는 `작업문서/`, `내결과/`는 추적하지 않습니다.

학습자가 채우는 값은 임계값 3개와 중복 경보 병합 시간입니다. 나머지 셀은 위에서부터 실행하도록 설계되어 있습니다.

## 실행

프로젝트 폴더에서 다음을 실행한 뒤 노트북을 엽니다.

```powershell
python -m pip install -r requirements.txt
jupyter lab
```

`notebooks/day-15-monitoring-maintenance/15일차_오후_실습_설비상태모니터링과_경보정비연계.ipynb`를 열고 순서대로 실행합니다. 처음에는 예시인 `주의 2.8`, `경보 3.5`, `트립 4.2`, 중복 경보 병합 `24시간`으로 시작한 뒤 결과를 비교해 보십시오.

## 적용 시 주의

이 노트북의 설비명·측정값·고장 이력은 학습을 위해 생성된 시나리오입니다. 실제 운영에서는 측정 단위와 센서 위치, 운전 조건, 경보의 미검출·오경보 비용, 정비 리드타임을 바탕으로 임계값과 병합 규칙을 검증해야 합니다. 경보 발생만으로 고장을 확정하지 말고, 담당자 확인과 현장 판정 결과를 다시 데이터에 기록해야 합니다.
