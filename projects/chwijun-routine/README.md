# 취준 루틴

취업 준비 기록을 관리하는 Vercel 기반 웹 대시보드입니다.

- 서비스: https://chwijun-routine-auto.vercel.app
- 런타임: Node.js 20 이상
- 화면: `index.html`
- API: `api/index.js` (Vercel Functions)
- 데이터: Vercel Blob Private

## 배포

Vercel 프로젝트의 Root Directory를 `projects/chwijun-routine`으로 지정합니다. Private Blob Store를 연결하고 다음 환경 변수를 Vercel에 설정합니다.

- `BLOB_READ_WRITE_TOKEN`
- `API_TOKEN`

실제 환경 변수 값은 저장소에 커밋하지 않습니다. 로컬 설정은 `.env.example`을 참고합니다.
