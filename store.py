"""Supabase(Postgres) 기반 주문 저장소.

- 주문 데이터는 Supabase 의 public.orders 테이블에 저장된다.
- 접속 정보 우선순위: 환경변수 SUPABASE_URL / SUPABASE_KEY
  (Vercel 배포 시 사용), 없으면 로컬 개발용 .streamlit/secrets.toml.
- Streamlit 에 의존하지 않으므로 FastAPI(Vercel)에서도 그대로 쓴다.
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path

from supabase import Client, create_client

_URL_NAMES = ("SUPABASE_URL",)
_KEY_NAMES = ("SUPABASE_KEY", "SUPABASE_PUBLISHABLE_KEY", "SUPABASE_ANON_KEY")

_client_cache: dict[tuple[str, str], Client] = {}


def _read_secrets_file() -> dict:
    path = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
    if not path.is_file():
        return {}
    try:
        import tomllib  # Python 3.11+

        with path.open("rb") as fh:
            data = tomllib.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        pass
    try:
        import toml  # 로컬 Streamlit 환경에 있을 수 있다

        with path.open(encoding="utf-8") as fh:
            data = toml.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        pass
    # 최후 fallback: "KEY = \"value\"" 형태만 단순 파싱
    result = {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        match = re.match(r'\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"]*)"', line)
        if match:
            result[match.group(1)] = match.group(2)
    return result


def _secret(names) -> str | None:
    for name in names:
        value = os.environ.get(name)
        if value:
            return value
    file_values = _read_secrets_file()
    for name in names:
        value = file_values.get(name)
        if value:
            return str(value)
    return None


def is_configured() -> bool:
    return bool(_secret(_URL_NAMES) and _secret(_KEY_NAMES))


def get_client() -> Client:
    url = _secret(_URL_NAMES)
    key = _secret(_KEY_NAMES)
    if not url or not key:
        raise RuntimeError(
            "SUPABASE_URL / SUPABASE_KEY 가 설정되지 않았습니다. "
            "Vercel 환경변수 또는 로컬 .streamlit/secrets.toml 을 확인해 주세요."
        )
    cache_key = (url, key)
    if cache_key not in _client_cache:
        _client_cache[cache_key] = create_client(url, key)
    return _client_cache[cache_key]


def add_order(name, menu, category, temp, qty, unit_price, options, note):
    get_client().table("orders").insert(
        {
            "name": name,
            "menu": menu,
            "category": category,
            "temp": temp,
            "qty": int(qty),
            "unit_price": float(unit_price),
            "options": list(options),
            "note": note,
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
    ).execute()


def _normalize(row):
    order = dict(row)
    order["id"] = int(order["id"])
    order["qty"] = int(order.get("qty") or 1)
    order["unit_price"] = float(order.get("unit_price") or 0)
    order["note"] = order.get("note") or ""

    options = order.get("options")
    if options is None:
        options = []
    elif isinstance(options, str):
        try:
            options = json.loads(options)
        except (TypeError, ValueError):
            options = []
    order["options"] = list(options)
    return order


def list_orders():
    response = get_client().table("orders").select("*").order("id").execute()
    return [_normalize(row) for row in (response.data or [])]


def delete_order(order_id):
    get_client().table("orders").delete().eq("id", int(order_id)).execute()


def clear_orders():
    # PostgREST 는 필터 없는 전체 삭제를 막으므로 항상 참인 조건을 준다.
    get_client().table("orders").delete().neq("id", 0).execute()
