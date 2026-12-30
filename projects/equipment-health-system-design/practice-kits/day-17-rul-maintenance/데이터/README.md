# 원본 데이터 확보와 배치

이 키트는 원본 데이터와 원본 참고 문서를 저장소에 포함하지 않습니다. 공식 데이터 페이지에서 현재 이용 조건을 확인하고 직접 내려받아, 아래 파일명을 **그대로** `데이터/` 아래에 배치하세요. 내려받은 파일은 `.gitignore`로 제외됩니다.

## C-MAPSS

공식 출처: [NASA C-MAPSS Jet Engine Simulated Data](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)

```text
데이터/CMAPSS/
├─ train_FD001.txt
├─ test_FD001.txt
└─ RUL_FD001.txt
```

기본 실습 01–05는 `train_FD001.txt`를 사용합니다. `test_FD001.txt`와 `RUL_FD001.txt`는 엔진 100대 추가 실습의 최종 확인용입니다.

## 리튬이온 배터리

공식 출처: [NASA Li-ion Battery Aging Datasets](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

```text
데이터/배터리/
├─ B0005.mat
├─ B0006.mat
├─ B0007.mat
└─ B0018.mat
```

06–09 실습은 B0005·B0006·B0007로 모델을 비교하고, B0018은 교체시점 최종 확인에만 사용합니다. 원본 `README.txt`는 필요하면 공식 배포본과 함께 로컬에 둘 수 있지만 저장소에는 추가하지 않습니다.

## 절삭 공구 마모

공식 출처: [NASA Milling Wear](https://data.nasa.gov/dataset/milling-wear)

```text
데이터/공구/
└─ mill.mat
```

10–12 실습은 공구 1–4 기록으로 학습·검증하고 9–12 기록을 최종 확인에 사용합니다. 원본 PDF 설명서는 필요하면 공식 배포본에서 확인하되 저장소에 추가하지 않습니다.

## 확인

파일 배치 뒤에는 각 자료 폴더의 `자료설명서.md`를 먼저 읽습니다. 파일명이나 폴더를 바꾸면 노트북이 자료를 찾지 못할 수 있습니다. 원본 파일은 수정하지 마세요.
