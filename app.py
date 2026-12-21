"""CACHI 주문 취합 - FastAPI 앱 (Vercel 진입점).

Vercel Python 런타임은 이 파일의 최상위 ``app`` 변수(FastAPI 인스턴스)를
ASGI 핸들러로 로드한다. Streamlit 스크립트(구 app.py)는 streamlit_app.py
로 보존되어 있으며 로컬 개발용으로만 쓴다.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

import menu as M
import report
import store

BASE_DIR = Path(__file__).resolve().parent
STATIC_INDEX = BASE_DIR / "static" / "index.html"

app = FastAPI(title="CACHI 주문 취합")


# ── 입력 모델 ─────────────────────────────────────────────────

class OrderIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=20)
    menu: str = Field(..., min_length=1, max_length=60)
    temp: str = Field(default="ICE", max_length=10)
    qty: int = Field(default=1, ge=1, le=20)
    options: List[str] = Field(default_factory=list)
    note: str = Field(default="", max_length=60)


# ── 헬퍼 ──────────────────────────────────────────────────────

def _supabase_error(exc: Exception) -> HTTPException:
    return HTTPException(
        status_code=503,
        detail=f"Supabase 연결 실패: {exc}",
    )


def _allowed_options(item: dict) -> List[str]:
    allowed: List[str] = []
    if item["coffee"]:
        allowed += ["디카페인", "샷 추가"]
    if item["milk"]:
        allowed += ["두유", "오트밀크"]
    if item["syrup"]:
        allowed += ["카라멜 시럽", "바닐라 시럽", "헤이즐넛 시럽"]
    return allowed


def price_for(item: dict, options: List[str]) -> float:
    """메뉴 기본가(천원 단위)에 선택 옵션 수 × ADDON_PRICE 를 더한 단가."""
    return item["price"] + M.ADDON_PRICE * len(options)


def validate_order(payload: OrderIn) -> dict:
    """입력 검증 + 서버측 단가 계산. 검증 실패 시 HTTPException."""
    item = next((it for it in M.ITEMS if it["name"] == payload.menu), None)
    if item is None:
        raise HTTPException(status_code=400, detail=f"존재하지 않는 메뉴입니다: {payload.menu}")

    temp = payload.temp.upper()
    if item["temp"] == "BOTH":
        if temp not in ("ICE", "HOT"):
            raise HTTPException(status_code=400, detail="온도는 ICE 또는 HOT 이어야 합니다.")
    elif temp != item["temp"]:
        raise HTTPException(status_code=400, detail=f"{item['name']}은 {item['temp']} 전용 메뉴입니다.")

    allowed = _allowed_options(item)
    options: List[str] = []
    for opt in payload.options or []:
        if opt not in allowed:
            raise HTTPException(status_code=400, detail=f"이 메뉴에 없는 옵션입니다: {opt}")
        if opt not in options:
            options.append(opt)

    name = " ".join(payload.name.split())
    if not name:
        raise HTTPException(status_code=400, detail="주문자 이름을 입력해 주세요.")

    return {
        "name": name,
        "menu": item["name"],
        "category": item["category"],
        "temp": temp,
        "qty": int(payload.qty),
        "unit_price": price_for(item, options),
        "options": options,
        "note": " ".join((payload.note or "").split()),
    }


# ── 화면 / 메타 ───────────────────────────────────────────────

@app.get("/", include_in_schema=False)
def index():
    if not STATIC_INDEX.is_file():
        return PlainTextResponse("static/index.html not found", status_code=500)
    return FileResponse(STATIC_INDEX, media_type="text/html")


@app.get("/health")
def health():
    return {"status": "ok", "supabase_configured": store.is_configured()}


@app.get("/api/menu")
def menu_info():
    return {
        "categories": M.CATEGORIES,
        "category_icons": M.CATEGORY_ICON,
        "price_unit": M.PRICE_UNIT,
        "addon_price": M.ADDON_PRICE,
        "items": M.ITEMS,
    }


# ── 주문 API ──────────────────────────────────────────────────

@app.get("/api/state")
def state():
    try:
        orders = store.list_orders()
    except Exception as exc:  # 설정 누락 / 네트워크 / Supabase 오류
        raise _supabase_error(exc)
    return {"orders": orders, "summary_text": report.build_text(orders)}


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderIn):
    data = validate_order(payload)
    try:
        store.add_order(**data)
    except Exception as exc:
        raise _supabase_error(exc)
    return {"ok": True}


@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int):
    try:
        store.delete_order(order_id)
    except Exception as exc:
        raise _supabase_error(exc)
    return {"ok": True}


@app.delete("/api/orders")
def clear_orders():
    try:
        store.clear_orders()
    except Exception as exc:
        raise _supabase_error(exc)
    return {"ok": True}


@app.exception_handler(RuntimeError)
def runtime_error_handler(_request, exc: RuntimeError):
    return JSONResponse(status_code=503, content={"detail": str(exc)})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8501)
