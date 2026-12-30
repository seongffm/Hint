# 17일차 · PHM 시스템 설계 실습 안내

이 안내는 원본 교재를 대체하지 않습니다. 공개 출처의 NASA C-MAPSS FD001 자료를 이용해 PHM 설계에서 필요한 판단을 직접 해 보는 실습의 범위만 설명합니다.

## 실습 연결

[`projects/equipment-health-system-design/`](../../../../projects/equipment-health-system-design/README.md)의 다섯 노트북은 다음 순서로 구성됩니다.

1. 데이터 구조 확인과 센서 시각화
2. 단조성·추세성·예측성 기반 특성 선정
3. 엔진 단위 분할을 지킨 정상·이상 분류와 평가
4. RUL 상한 및 윈도우 기반 회귀 자료 준비
5. RUL 회귀 모델과 RMSE·비대칭 정비 점수 해석

## 확장 학생용 실습 패키지

[17일차 RUL·정비 실습 키트](../../../../projects/equipment-health-system-design/practice-kits/day-17-rul-maintenance/README.md)는 위 다섯 개의 간결한 C-MAPSS 노트북과 별도로 제공됩니다. 학생이 작업문서를 만들고 C-MAPSS·NASA 리튬이온 배터리·절삭 공구 자료를 사용해 00–12 및 추가 실습을 완성하는 구성입니다.

강사용 정답, 원본 교육 PDF, 원본 데이터와 원본 참고 문서는 저장소에 포함하지 않습니다. 실행하려면 [데이터 배치 안내](../../../../projects/equipment-health-system-design/practice-kits/day-17-rul-maintenance/데이터/README.md)에 적힌 파일을 각 공식 출처에서 직접 확보해 배치하세요.

## 데이터 사용

`train_FD001.txt` 원본은 저장소에 포함하지 않습니다. [NASA C-MAPSS 데이터 포털](https://data.nasa.gov/dataset/c-mapss-aircraft-engine-simulator-data)에서 배포 상태와 조건을 확인한 뒤 직접 확보해 노트북 옆 `CMAPSSData/`에 배치하십시오. 노트북의 자동 내려받기 기능을 쓸 때도 외부 미러의 파일 해시와 출처를 확인하십시오.

C-MAPSS는 실제 항공기 운항 기록이 아닌 시뮬레이션 자료입니다. RUL 임계값과 지표의 비용 가중치는 학습용 선택이며, 실제 정비 기준은 운전 조건·고장 비용·정비 리드타임으로 별도로 검증해야 합니다.
