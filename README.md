# EeumCube

이음큐브(eeumcube.daum.net) AI 채팅 요청을 터미널에서 호출해 질문하고 답변을 받는 **비공식 개인 실험**입니다. 공식 도구가 아니며 약관에 어긋날 수 있으니 개인 실험용으로만 사용하세요.

## 자세한 사용방법은 manual_short.docx에 작성하였습니다.

## 준비
- Python 3, `pip install requests`

## 사용 방법
1. 크롬에서 eeumcube.daum.net 접속 → AI 채팅창 → `F12` → Network 탭 → 아무 질문 입력
2. `stream?profile=AURORA_CHAT` 요청 우클릭 → Copy → **Copy as cURL (cmd)**
3. 붙여넣은 내용을 `curl.txt`로 저장 (형식은 `curl_example.txt` 참고)
4. 실행

```powershell
python extract.py              # curl.txt에서 config.json 생성
python eeumcube.py "안녕?"      # 질문하고 답변 받기
```

파이썬 코드에서는 `from eeumcube import ask`로 `ask("질문")`을 호출할 수 있습니다.

출력은 답변 텍스트만 나오며, 답변 속 `[cite-1]` 같은 출처 표시는 지워서 보여줍니다.

같은 대화(thread)에 이어서 질문하는 방식이며, 질문할 때마다 `turn` 번호가 `config.json`에 자동 저장됩니다. 새 대화로 시작하려면 새 채팅창에서 1~4번을 다시 하세요.

## 오류가 날 때
- `config.json이 없습니다` → `python extract.py` 먼저 실행
- `인증 오류 401/403` → 쿠키 만료. 1~4번을 다시 해서 쿠키 갱신
- `대화 ID(thread_id)` 또는 `turn` 값을 찾지 못했습니다 → 목록에서 `stream` 요청을 복사했는지 확인
- `파일이 없습니다` → 파일명이 `curl.txt.txt`인지 확인
- 응답 오류가 계속 나옴 → turn 번호가 어긋났을 수 있으니 1~4번을 다시 실행

## 주의
`curl.txt`, `config.json`에는 로그인 쿠키가 들어 있으니 **공유하거나 올리지 마세요.** 자세한 화면은 `manual_short.docx`를 참고하세요.
