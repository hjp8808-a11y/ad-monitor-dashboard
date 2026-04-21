# Windows 빠른 실행 안내 (비개발자용)

작업 폴더: `C:\Users\seunguk\Desktop\황승욱\codex`

## 0) 1회 준비 (복붙 1회)
아래 명령을 **명령 프롬프트에서 한 번만** 실행하세요.

```bat
copy /Y config.example.json config.json
```

그 다음 `config.json` 파일을 열어서 아래 2개만 입력하세요.
- `access_token` (Meta 토큰)
- `search_terms` (경쟁사명 또는 키워드)

## 1) 매일 수동 실행 (가장 쉬움)
- `start_here.bat` 더블클릭

## 2) 매일 자동 실행 (원하면)
- `setup_daily_task.bat` 더블클릭
- 작업 스케줄러에 `AdMonitorDaily`가 등록되어 매일 오전 9시에 실행됩니다.

## 실행 결과
- 최신 스냅샷: `data\latest_snapshot.json`
- 일자별 변경 리포트: `data\reports\report_YYYYMMDD.json`
- 웹훅 주소를 넣으면 변경 요약이 자동 전송됩니다.

## 문제 생기면
각 배치파일이 보여주는 **진단 명령 1~2개만 먼저** 실행해서 결과를 공유해 주세요.
