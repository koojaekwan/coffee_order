"""Supabase(Postgres) 기반 주문 저장소.

- 주문 데이터는 Supabase 의 public.orders 테이블에 저장된다.
- 여러 명이 동시에 접속해도 PostgREST 를 통해 안전하게 읽고 쓴다.
- 접속 정보는 .streamlit/secrets.toml 또는 환경변수에서 읽는다.
"""

from __future__ import annotations

import json
import os
from datetime import datetime

import streamlit as st
from supabase import Client, create_client


def _secret(name):
    try:
        value = st.secrets[name]
    except Exception:
        value = None
    return value or os.environ.get(name)


def is_configured():
    return bool(_secret("SUPABASE_URL") and _secret("SUPABASE_KEY"))


@st.cache_resource(show_spinner=False)
def _create_client(url, key):
    return create_client(url, key)


def get_client() -> Client:
    url = _secret("SUPABASE_URL")
    key = _secret("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError(
            "SUPABASE_URL / SUPABASE_KEY 가 설정되지 않았습니다. "
            ".streamlit/secrets.toml 을 확인해 주세요."
        )
    return _create_client(url, key)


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
