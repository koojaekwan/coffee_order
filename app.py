from __future__ import annotations

import html
import json
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

import menu as M
import report
import store

ORDERS_REFRESH = "2s"
SUMMARY_REFRESH = "8s"

st.set_page_config(
    page_title="CACHI 주문 취합",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
:root{
  --ink:#2E241C; --muted:#8A7A6A; --line:#EADFCF; --accent:#6F4E37; --soft:#F6EFE4;
}
html, body, [data-testid="stAppViewContainer"]{
  font-family:"Pretendard","Malgun Gothic","Apple SD Gothic Neo",system-ui,sans-serif;
}
.stApp{
  background:
    radial-gradient(1100px 520px at 8% -8%, #FFF9F0 0%, rgba(255,249,240,0) 60%),
    radial-gradient(900px 480px at 100% 0%, #F7EFE3 0%, rgba(247,239,227,0) 55%),
    #FBF8F3;
}
[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer{ visibility:hidden; }
.block-container{ max-width:1200px; padding-top:1.6rem; padding-bottom:4rem; }
h1,h2,h3,h4{ color:var(--ink); letter-spacing:-0.02em; }

[data-testid="stVerticalBlockBorderWrapper"]:has(.card-marker):not(:has([data-testid="stVerticalBlockBorderWrapper"] .card-marker)){
  background:rgba(255,255,255,.9);
  border:1px solid var(--line) !important;
  border-radius:18px;
  box-shadow:0 8px 24px rgba(110,86,60,.06);
}
[data-testid="stToolbar"]{ visibility:hidden; height:0; }
[data-testid="stDecoration"]{ display:none; }
[data-testid="stMetric"]{
  background:#fff; border:1px solid var(--line); border-radius:14px; padding:12px 16px;
}
[data-testid="stMetricLabel"] p{ color:var(--muted); font-size:.78rem; font-weight:700; }
[data-testid="stMetricValue"]{ color:var(--ink); font-weight:800; font-size:1.4rem; }
div[data-testid="stButton"]>button{ border-radius:12px; font-weight:700; }
button[kind="tertiary"]{ color:#B08968; padding:0 .3rem; min-height:1.8rem; }
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"]>div{ border-radius:10px; }

.hero{ padding:2px 2px 18px; }
.hero .badge{
  display:inline-block; font-size:10.5px; letter-spacing:.16em; font-weight:800;
  color:#A9845F; background:#F3E7D7; padding:5px 10px; border-radius:999px;
}
.hero h1{ font-size:2.05rem; font-weight:800; margin:10px 0 4px; }
.hero p{ color:var(--muted); margin:0; font-size:.94rem; }

.live-head{ display:flex; align-items:center; gap:8px; font-weight:800; font-size:1.05rem; color:var(--ink); margin:2px 0 12px; }
.live-dot{
  width:8px; height:8px; border-radius:50%; background:#5BA267;
  box-shadow:0 0 0 0 rgba(91,162,103,.55); animation:pulse 1.8s infinite;
}
@keyframes pulse{
  0%{ box-shadow:0 0 0 0 rgba(91,162,103,.45); }
  70%{ box-shadow:0 0 0 8px rgba(91,162,103,0); }
  100%{ box-shadow:0 0 0 0 rgba(91,162,103,0); }
}
.live-sub{ margin-left:auto; padding-right:3px; white-space:nowrap; font-size:.72rem; font-weight:600; color:#A1927F; }
.card-title{ font-size:1.12rem; font-weight:800; color:var(--ink); margin:0; }

.person-head{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:4px; }
.person-name{ font-weight:800; font-size:1rem; color:var(--ink); }
.person-meta{ font-size:.76rem; font-weight:700; color:#A1927F; }

.order-line{ font-size:.92rem; color:var(--ink); line-height:1.5; }
.chip{
  display:inline-block; font-size:.66rem; font-weight:800; letter-spacing:.04em;
  color:#6F4E37; background:#F1E5D5; border-radius:6px; padding:1px 6px; margin-left:5px;
  vertical-align:2px;
}
.qty{ font-size:.8rem; color:var(--muted); margin-left:5px; }
.opt{ font-size:.78rem; color:#9C8C7B; margin-top:-4px; }
.row-price{ text-align:right; font-weight:700; font-size:.9rem; color:var(--ink); white-space:nowrap; }

.price-box{
  display:flex; justify-content:space-between; align-items:center;
  background:var(--soft); border-radius:12px; padding:10px 14px; margin:6px 0 12px;
}
.price-box span{ font-size:.84rem; color:var(--muted); font-weight:700; }
.price-box b{ font-size:1.3rem; color:var(--accent); }

.menu-meta{ font-size:.78rem; color:#9C8C7B; margin:-6px 0 8px; }
.only-temp{
  font-size:.82rem; color:#8A6A4B; background:#F6EFE4; border-radius:10px;
  padding:7px 11px; margin:-2px 0 10px; font-weight:600;
}
.empty{
  text-align:center; color:#A1927F; font-size:.92rem; line-height:1.7;
  border:1.5px dashed var(--line); border-radius:16px; padding:34px 16px; background:rgba(255,255,255,.5);
}
.opt-title{ font-size:.8rem; font-weight:800; color:var(--muted); margin:2px 0 2px; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

COPY_HTML = """
<style>
  html, body { margin:0; padding:0; background:transparent; }
  #cachi-copy {
    width:100%; height:40px; border:none; border-radius:12px; cursor:pointer;
    background:#6F4E37; color:#FFF8EE; font-size:0.92rem; font-weight:700;
    font-family:"Pretendard","Malgun Gothic",sans-serif;
    box-shadow:0 2px 6px rgba(111,78,55,.25); transition:background .15s ease;
  }
  #cachi-copy:hover { background:#5C3F2C; }
</style>
<button id="cachi-copy">📋 취합 결과 복사</button>
<script>
const TEXT = __TEXT__;
const btn = document.getElementById('cachi-copy');
const ORIGINAL = '📋 취합 결과 복사';

function flash(message, ok) {
  btn.textContent = message;
  btn.style.background = ok ? '#5BA267' : '#B0574C';
  setTimeout(function () {
    btn.textContent = ORIGINAL;
    btn.style.background = '#6F4E37';
  }, 1800);
}

function fallbackCopy() {
  const ta = document.createElement('textarea');
  ta.value = TEXT;
  ta.style.position = 'fixed';
  ta.style.top = '-1000px';
  document.body.appendChild(ta);
  ta.focus();
  ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
  document.body.removeChild(ta);
  return ok;
}

btn.addEventListener('click', async function () {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(TEXT);
      flash('✅ 복사되었습니다!', true);
    } else if (fallbackCopy()) {
      flash('✅ 복사되었습니다!', true);
    } else {
      flash('⚠️ 복사 실패 — 아래 텍스트를 선택하세요', false);
    }
  } catch (e) {
    if (fallbackCopy()) {
      flash('✅ 복사되었습니다!', true);
    } else {
      flash('⚠️ 복사 실패 — 아래 텍스트를 선택하세요', false);
    }
  }
});
</script>
"""


def copy_button(text):
    payload = json.dumps(text).replace("<", "\\u003c")
    components.html(COPY_HTML.replace("__TEXT__", payload), height=44)


def render_form():
    if "form_nonce" not in st.session_state:
        st.session_state["form_nonce"] = 0

    if st.session_state.pop("_reset_form", False):
        st.session_state["form_nonce"] += 1

    if "menu_idx" not in st.session_state:
        st.session_state["menu_idx"] = 1

    current_idx = st.session_state["menu_idx"]
    if st.session_state.get("_prev_item") != current_idx:
        # 메뉴를 바꾸면 수량/옵션을 초기화한다 (위젯 키에 nonce 를 붙여 새 위젯으로 만든다)
        st.session_state["form_nonce"] += 1
        st.session_state["_prev_item"] = current_idx

    nonce = st.session_state["form_nonce"]

    with st.container(border=True):
        st.markdown(
            "<div class='card-marker card-title'>🛒 주문 담기</div>",
            unsafe_allow_html=True,
        )
        st.caption("이름과 메뉴를 고르고 아래 버튼을 누르면 바로 공유됩니다.")

        name = st.text_input(
            "주문자 이름", key="order_name", placeholder="예: 김철수", max_chars=20
        )

        idx = st.selectbox(
            "메뉴",
            options=list(range(len(M.ITEMS))),
            format_func=lambda i: M.label(M.ITEMS[i]),
            key="menu_idx",
        )
        item = M.ITEMS[idx]
        st.markdown(
            f"<div class='menu-meta'>{M.CATEGORY_ICON[item['category']]} {item['category']}"
            f" · 기본 {M.won(item['price'])}</div>",
            unsafe_allow_html=True,
        )

        if item["temp"] == "BOTH":
            temp = st.radio("온도", ["ICE", "HOT"], horizontal=True, key=f"opt_temp_{nonce}")
        else:
            temp = item["temp"]
            st.markdown(
                f"<div class='only-temp'>🌡️ {temp} 전용 메뉴입니다</div>",
                unsafe_allow_html=True,
            )

        qty = st.number_input("수량", min_value=1, max_value=20, value=1, step=1, key=f"qty_{nonce}")

        decaf = shot = False
        milk_choice = "우유 그대로"
        syrup_choice = "시럽 없음"

        if item["coffee"] or item["milk"] or item["syrup"]:
            st.markdown("<div class='opt-title'>옵션</div>", unsafe_allow_html=True)

        if item["coffee"]:
            c1, c2 = st.columns(2)
            decaf = c1.checkbox("디카페인 변경", key=f"opt_decaf_{nonce}", help="+500원")
            shot = c2.checkbox("샷 추가", key=f"opt_shot_{nonce}", help="+500원")

        if item["milk"]:
            milk_choice = st.selectbox(
                "우유 변경",
                ["우유 그대로", "두유로 변경 (+500원)", "오트밀크로 변경 (+500원)"],
                key=f"opt_milk_{nonce}",
            )

        if item["syrup"]:
            syrup_choice = st.selectbox(
                "시럽 추가",
                ["시럽 없음", "카라멜 시럽 (+500원)", "바닐라 시럽 (+500원)", "헤이즐넛 시럽 (+500원)"],
                key=f"opt_syrup_{nonce}",
            )

        note = st.text_input(
            "요청사항",
            key=f"opt_note_{nonce}",
            placeholder="예: 얼음 적게, 덜 달게 (선택)",
            max_chars=60,
        )

        unit_price = item["price"]
        chosen = []
        if decaf:
            unit_price += M.ADDON_PRICE
            chosen.append("디카페인")
        if shot:
            unit_price += M.ADDON_PRICE
            chosen.append("샷 추가")
        if milk_choice.startswith("두유"):
            unit_price += M.ADDON_PRICE
            chosen.append("두유")
        elif milk_choice.startswith("오트"):
            unit_price += M.ADDON_PRICE
            chosen.append("오트밀크")
        if syrup_choice.startswith("카라멜"):
            unit_price += M.ADDON_PRICE
            chosen.append("카라멜 시럽")
        elif syrup_choice.startswith("바닐라"):
            unit_price += M.ADDON_PRICE
            chosen.append("바닐라 시럽")
        elif syrup_choice.startswith("헤이즐넛"):
            unit_price += M.ADDON_PRICE
            chosen.append("헤이즐넛 시럽")

        st.markdown(
            f"<div class='price-box'><span>예상 금액 · {int(qty)}잔</span>"
            f"<b>{M.won(unit_price * int(qty))}</b></div>",
            unsafe_allow_html=True,
        )

        if st.button("주문 추가", type="primary", use_container_width=True):
            clean_name = " ".join(name.split())
            if not clean_name:
                st.warning("주문자 이름을 입력해 주세요.")
            else:
                try:
                    store.add_order(
                        name=clean_name,
                        menu=item["name"],
                        category=item["category"],
                        temp=temp,
                        qty=int(qty),
                        unit_price=unit_price,
                        options=chosen,
                        note=" ".join(note.split()),
                    )
                except Exception as exc:
                    st.error("주문 저장에 실패했습니다. Supabase 연결을 확인해 주세요.")
                    with st.expander("오류 내용"):
                        st.code(str(exc))
                else:
                    st.session_state["_reset_form"] = True
                    st.session_state["_flash"] = (
                        f"{clean_name}님의 {item['name']} {int(qty)}잔을 담았어요!"
                    )
                    st.rerun()


@st.fragment(run_every=ORDERS_REFRESH)
def live_orders():
    try:
        orders = store.list_orders()
    except Exception as exc:
        st.error("Supabase에서 주문을 불러오지 못했습니다. 연결 설정을 확인해 주세요.")
        with st.expander("오류 내용"):
            st.code(str(exc))
        return
    people = len({o["name"] for o in orders})
    cups = sum(o["qty"] for o in orders)
    amount = sum(o["qty"] * o["unit_price"] for o in orders)

    st.markdown(
        "<div class='live-head'><span class='live-dot'></span> 실시간 주문 현황"
        "<span class='live-sub'>2초 자동 갱신</span></div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("참여 인원", f"{people}명")
    c2.metric("총 잔 수", f"{cups}잔")
    c3.metric("총 금액", M.won(amount))

    st.write("")

    if not orders:
        st.markdown(
            "<div class='empty'>아직 담긴 주문이 없어요.<br>왼쪽에서 첫 주문을 담아 보세요 ☕</div>",
            unsafe_allow_html=True,
        )
        return

    groups = {}
    for order in orders:
        groups.setdefault(order["name"], []).append(order)

    for name, rows in groups.items():
        person_qty = sum(r["qty"] for r in rows)
        person_total = sum(r["qty"] * r["unit_price"] for r in rows)
        with st.container(border=True):
            st.markdown(
                f"<div class='card-marker person-head'><span class='person-name'>👤 {html.escape(name)}</span>"
                f"<span class='person-meta'>{person_qty}잔 · {M.won(person_total)}</span></div>",
                unsafe_allow_html=True,
            )
            for order in rows:
                c1, c2, c3 = st.columns([5.2, 1.5, 0.45], vertical_alignment="center")
                with c1:
                    st.markdown(
                        f"<div class='order-line'><b>{html.escape(order['menu'])}</b>"
                        f"<span class='chip'>{order['temp']}</span>"
                        f"<span class='qty'>×{order['qty']}</span></div>",
                        unsafe_allow_html=True,
                    )
                    extra = " · ".join(order["options"])
                    if order["note"]:
                        extra = (extra + " · " if extra else "") + f"📝 {order['note']}"
                    if extra:
                        st.markdown(
                            f"<div class='opt'>{html.escape(extra)}</div>",
                            unsafe_allow_html=True,
                        )
                c2.markdown(
                    f"<div class='row-price'>{M.won(order['qty'] * order['unit_price'])}</div>",
                    unsafe_allow_html=True,
                )
                if c3.button(
                    "✕",
                    key=f"del_{order['id']}",
                    help="이 주문 삭제",
                    type="tertiary",
                ):
                    try:
                        store.delete_order(order["id"])
                    except Exception as exc:
                        st.error("삭제에 실패했습니다. Supabase 연결을 확인해 주세요.")
                        with st.expander("오류 내용"):
                            st.code(str(exc))
                    else:
                        st.rerun(scope="app")


def render_summary_body():
    try:
        orders = store.list_orders()
    except Exception as exc:
        st.error("Supabase에서 주문을 불러오지 못했습니다. 연결 설정을 확인해 주세요.")
        with st.expander("오류 내용"):
            st.code(str(exc))
        return

    text = report.build_text(orders)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")

    a1, a2, a3, a4 = st.columns([1.0, 0.82, 0.82, 2.5], vertical_alignment="center")
    with a1:
        copy_button(text)
    with a2:
        st.download_button(
            "⬇️ txt 저장",
            data=text,
            file_name=f"cachi_order_{stamp}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with a3:
        if st.button("🧹 전체 비우기", key="ask_clear", use_container_width=True):
            st.session_state["confirm_clear"] = True
            st.rerun()
    with a4:
        st.caption("복사 버튼을 누르면 클립보드에 담깁니다. 아래 텍스트를 직접 선택해도 됩니다.")

    if st.session_state.get("confirm_clear"):
        st.warning("모든 주문을 삭제할까요? 되돌릴 수 없습니다.")
        cc1, cc2, _ = st.columns([0.16, 0.16, 1])
        if cc1.button("삭제", type="primary", key="do_clear"):
            try:
                store.clear_orders()
            except Exception as exc:
                st.error("전체 삭제에 실패했습니다. Supabase 연결을 확인해 주세요.")
                with st.expander("오류 내용"):
                    st.code(str(exc))
            else:
                st.session_state["confirm_clear"] = False
                st.rerun()
        if cc2.button("취소", key="cancel_clear"):
            st.session_state["confirm_clear"] = False
            st.rerun()

    st.code(text, language=None)


@st.fragment(run_every=SUMMARY_REFRESH)
def summary_live():
    render_summary_body()


# ── 화면 ────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
      <span class="badge">CACHI · ENJOY SWEET MOMENT</span>
      <h1>☕ 부서 주문 취합</h1>
      <p>메뉴를 골라 담으면 모두의 화면에 실시간으로 반영됩니다. 누구나 주문을 넣고 뺄 수 있어요.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

flash_message = st.session_state.pop("_flash", None)
if flash_message:
    st.toast(flash_message, icon="✅")

left, right = st.columns([0.92, 1.08], gap="large")
with left:
    render_form()
with right:
    live_orders()

st.write("")
head_l, head_r = st.columns([2.7, 1.3], vertical_alignment="center")
with head_l:
    st.markdown("### 📋 취합 결과")
with head_r:
    tcol, bcol = st.columns([1.45, 0.55], vertical_alignment="center")
    auto = tcol.toggle(
        "자동 갱신",
        value=True,
        key="auto_summary",
        help="켜두면 8초마다 최신 주문으로 취합 결과를 다시 만듭니다.",
    )
    if bcol.button("🔄", key="refresh_summary", help="지금 새로고침"):
        st.rerun()

if auto:
    summary_live()
else:
    render_summary_body()
