# Wafer CNN Classifier

업로드한 웨이퍼 JPG 또는 PNG를 9개 클래스 중 하나로 분류하고 Donut 여부를 표시하는 FastAPI 웹앱입니다.

## 실행

```powershell
python -m pip install -r requirements.txt
python export_model.py --dataset <WM811k_Dataset 경로>
uvicorn app:app --reload
```

브라우저에서 `http://127.0.0.1:8000`을 엽니다.
