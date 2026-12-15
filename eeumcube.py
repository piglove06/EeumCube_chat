"""이음큐브(eeumcube.daum.net) AI에 질문하고 답변 받기 (파일 하나)

직접 실행:   python eeumcube.py
            python eeumcube.py "안녕?"
다른 코드:   from eeumcube import ask
            answer = ask("안녕?")
"""
import json
import re
import sys
import uuid
from pathlib import Path

import requests

CONFIG_FILE = Path(__file__).resolve().parent / "config.json"
URL = "https://eeumcube.daum.net/ai/moai/stream"
PROFILE = "AURORA_CHAT"
CITE_MARK = re.compile(r"[ \t]*(?:\[cite-\d+\])+")  # 답변 속 출처 표시 [cite-1] 제거용


def _read_config() -> dict:
    """extract.py가 만든 config.json 읽기"""
    try:
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise RuntimeError("config.json이 없습니다. curl.txt를 만든 뒤 python extract.py를 실행하세요.")
    except ValueError:
        raise RuntimeError("config.json 형식이 잘못됐습니다. python extract.py를 다시 실행하세요.")


def _save_turn(turn: int) -> None:
    """다음 질문에 쓸 turn 번호를 config.json에 저장 (다른 값은 그대로 유지)"""
    config = _read_config()
    config["turn"] = turn
    CONFIG_FILE.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")


def ask(question: str) -> str:
    """질문을 보내고 답변 문자열을 돌려줌. 실패하면 RuntimeError."""
    config = _read_config()
    try:
        cookie, thread_id, turn = config["cookie"], config["thread_id"], int(config["turn"])
    except (KeyError, ValueError):
        raise RuntimeError("config.json 형식이 잘못됐습니다. python extract.py를 다시 실행하세요.")

    headers = {
        "Accept": "text/event-stream",
        "Content-Type": "application/json",
        "Origin": "https://eeumcube.daum.net",
        "Referer": f"https://eeumcube.daum.net/moai?w=ai&tid={thread_id}",
        "Cookie": cookie,
        "x-requested-with": "XMLHttpRequest",
    }
    if config.get("expected_user"):
        headers["x-ai-expected-user"] = config["expected_user"]
    payload = {
        "q": question,
        "turn": turn,
        "delivery": "delta",
        "keep_running": True,
        "thread_id": thread_id,
        "client_message_id": str(uuid.uuid4()),  # 요청마다 새 ID
    }

    answer, turn_seq = "", None
    with requests.post(URL, params={"profile": PROFILE}, headers=headers,
                       json=payload, stream=True, timeout=120) as response:
        if response.status_code in (401, 403):
            raise RuntimeError(f"인증 오류 {response.status_code} (쿠키 만료 여부 확인)")
        if response.status_code != 200:
            raise RuntimeError(f"응답 오류 {response.status_code}")

        response.encoding = "utf-8"
        for line in response.iter_lines(decode_unicode=True):
            if not line or not line.startswith("data:"):
                continue
            try:
                data = json.loads(line[5:].strip())
            except json.JSONDecodeError:
                continue
            turn_seq = data.get("turn_seq") or (data.get("item") or {}).get("turn_seq") or turn_seq
            answer = answer or _extract(data)

    if not answer:
        raise RuntimeError("답변을 찾지 못했습니다.")
    _save_turn(turn_seq if turn_seq else turn + 1)  # 서버가 알려준 turn_seq가 다음 turn
    return answer


def _extract(data: dict) -> str:
    """완성된 답변 이벤트(thread.item.done)에서 답변 텍스트 추출. 아니면 빈 문자열."""
    item = data.get("item") or {}
    if data.get("type") == "thread.item.done" and item.get("type") == "assistant_message":
        text = "".join(c.get("text", "") for c in item.get("content", []) if c.get("type") == "output_text")
        return CITE_MARK.sub("", text).strip()
    return ""


def _print_answer(question: str) -> None:
    try:
        print("\n답변:", ask(question))
    except (RuntimeError, requests.RequestException) as e:
        print("오류:", e)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp949 콘솔에서 이모지로 죽지 않게
    if len(sys.argv) > 1:
        _print_answer(" ".join(sys.argv[1:]))
    else:
        while True:
            q = input("\n질문 (종료: 엔터): ").strip()
            if not q:
                break
            _print_answer(q)
