import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib import request, parse, error

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
EXAMPLE_CONFIG_PATH = BASE_DIR / "config.example.json"
DATA_DIR = BASE_DIR / "data"
SNAPSHOT_PATH = DATA_DIR / "latest_snapshot.json"
REPORTS_DIR = DATA_DIR / "reports"


def _ensure_dirs() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    REPORTS_DIR.mkdir(exist_ok=True)


def _read_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(path: Path, value: Any) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def _load_config() -> Dict[str, Any]:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            "config.json 파일이 없습니다. config.example.json을 복사해 config.json을 만든 뒤 값만 채워주세요."
        )
    return _read_json(CONFIG_PATH, default={})


def _http_get_json(url: str, params: Dict[str, Any]) -> Dict[str, Any]:
    query = parse.urlencode({k: v for k, v in params.items() if v is not None})
    full_url = f"{url}?{query}"
    req = request.Request(full_url, headers={"User-Agent": "ad-monitor-dashboard/1.0"})
    with request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_post_json(url: str, payload: Dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "ad-monitor-dashboard/1.0"},
        method="POST",
    )
    with request.urlopen(req, timeout=20):
        return


def _normalize_ads(items: List[Dict[str, Any]], key_field: str) -> Dict[str, Dict[str, Any]]:
    normalized: Dict[str, Dict[str, Any]] = {}
    for item in items:
        key = str(item.get(key_field) or "").strip()
        if not key:
            continue
        normalized[key] = item
    return normalized


def _digest(payload: Dict[str, Any]) -> str:
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _diff(
    previous: Dict[str, Dict[str, Any]],
    current: Dict[str, Dict[str, Any]],
) -> Tuple[List[str], List[str], List[str]]:
    prev_keys = set(previous.keys())
    cur_keys = set(current.keys())
    added = sorted(cur_keys - prev_keys)
    removed = sorted(prev_keys - cur_keys)
    changed = sorted(
        key for key in (prev_keys & cur_keys) if _digest(previous[key]) != _digest(current[key])
    )
    return added, removed, changed


def run() -> int:
    _ensure_dirs()

    try:
        config = _load_config()
    except FileNotFoundError as e:
        print(f"[오류] {e}")
        if EXAMPLE_CONFIG_PATH.exists():
            print("[안내] 먼저 config.example.json을 복사해서 config.json으로 저장해 주세요.")
        return 1

    api_url = config.get("api_url")
    params = config.get("params", {})
    key_field = config.get("key_field", "id")
    notify_webhook_url = config.get("notify_webhook_url")

    if not api_url:
        print("[오류] config.json의 api_url이 비어 있습니다.")
        return 1

    print("[1/4] API 호출 중...")
    try:
        payload = _http_get_json(api_url, params)
    except error.HTTPError as e:
        print(f"[오류] HTTP {e.code}: {e.reason}")
        print("진단 명령 2개만 먼저 실행해 주세요:")
        print("  1) .venv\\Scripts\\python.exe main.py")
        print("  2) type config.json")
        return 1
    except Exception as e:
        print(f"[오류] 네트워크/API 호출 실패: {e}")
        print("진단 명령 2개만 먼저 실행해 주세요:")
        print("  1) .venv\\Scripts\\python.exe main.py")
        print("  2) .venv\\Scripts\\python.exe -m pip list")
        return 1

    items = payload.get("data", [])
    if not isinstance(items, list):
        print("[오류] API 응답에 data 배열이 없습니다.")
        return 1

    current = _normalize_ads(items, key_field=key_field)
    previous_raw = _read_json(SNAPSHOT_PATH, default={}) or {}
    previous = previous_raw.get("items", {}) if isinstance(previous_raw, dict) else {}

    print("[2/4] 변경 사항 계산 중...")
    added, removed, changed = _diff(previous=previous, current=current)

    now = datetime.now(timezone.utc)
    report = {
        "generated_at_utc": now.isoformat(),
        "total_current": len(current),
        "added_count": len(added),
        "removed_count": len(removed),
        "changed_count": len(changed),
        "added": added,
        "removed": removed,
        "changed": changed,
    }

    print("[3/4] 스냅샷/리포트 저장 중...")
    snapshot = {
        "updated_at_utc": now.isoformat(),
        "items": current,
    }
    _write_json(SNAPSHOT_PATH, snapshot)

    report_path = REPORTS_DIR / f"report_{now.strftime('%Y%m%d')}.json"
    _write_json(report_path, report)

    print("[4/4] 결과 출력")
    print("----------------------------------------")
    print(f"현재 광고 수: {report['total_current']}")
    print(f"신규: {report['added_count']} / 중단: {report['removed_count']} / 변경: {report['changed_count']}")
    print(f"리포트: {report_path}")
    print("----------------------------------------")

    if notify_webhook_url:
        try:
            _http_post_json(notify_webhook_url, report)
            print("[알림] 웹훅 전송 완료")
        except Exception as e:
            print(f"[경고] 웹훅 전송 실패: {e}")

    return 0


if __name__ == "__main__":
    raise SystemExit(run())
