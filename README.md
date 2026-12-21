# ☕ CACHI 주문 취합

부서에서 여러 명이 **동시에** 카페 메뉴를 주문하고, 마지막에 취합 결과를 **텍스트로 복사**할 수 있는 웹앱입니다.

- 주문 추가/삭제는 누구나 가능
- 다른 사람이 넣은 주문이 2초 이내에 모든 화면에 반영 (폴링)
- 주문자별·메뉴별로 정리된 결과를 버튼 한 번으로 클립보드 복사
- 주문 데이터는 **Supabase(Postgres)** 에 저장 → 재배포·재시작해도 유지
- 배포는 **Vercel**(Python/FastAPI) + **Supabase** 조합

```text
부서원 브라우저 (정적 HTML/JS)
   ⇅  fetch /api/...
FastAPI 앱 (app.py, Vercel Function)
   ⇅  supabase-py (PostgREST)
Supabase Postgres (public.orders)
```

> **왜 Streamlit이 아닌 FastAPI인가?**
> Vercel Python 런타임은 `app.py`의 최상위 `app` / `application` / `handler`
> 변수(ASGI·WSGI 앱)를 진입점으로 요구합니다. 기존 Streamlit 스크립트에는
> 그런 변수가 없어 `PYTHON_ENTRYPOINT_NOT_FOUND` 오류가 났고, Streamlit은
> 장시간 WebSocket 서버가 필요해 서버리스 함수에서도 동작하지 않습니다.
> 그래서 배포 진입점을 FastAPI `app.py`로 바꾸고, 기존 Streamlit 화면은
> 로컬 개발용 `streamlit_app.py`로 보존했습니다.

## Supabase 설정 (먼저 진행)

1. <https://supabase.com> 에서 프로젝트를 만듭니다. (Region: `ap-northeast-2 (Seoul)` 권장)
   - 기존 프로젝트가 일시정지/만료됐다면 대시보드에서 복원해도 됩니다.
2. **SQL Editor** 에서 [`supabase_schema.sql`](supabase_schema.sql) 내용을 실행해
   `public.orders` 테이블과 RLS 정책을 만듭니다.
3. **Project Settings → API** 에서 `Project URL` 과 `publishable`(또는 `anon`) 키를 복사합니다.

> **키 종류**
> - `publishable` / `anon` 키: RLS 정책 범위 안에서만 동작합니다. 이 앱은
>   로그인이 없어서 `orders` 테이블에 읽기/추가/삭제를 허용해 두었으므로
>   서버에서는 이 키를 쓰는 것으로 충분합니다.
> - `secret` / `service_role` 키: RLS를 무시하는 관리자 키입니다.
>   쓰게 된다면 서버(Vercel 환경변수)에만 넣고 절대 Git·브라우저에 노출하지 마세요.

## 환경변수

| 이름 | 값 | 사용처 |
| --- | --- | --- |
| `SUPABASE_URL` | `https://<프로젝트-ref>.supabase.co` | Vercel 환경변수 + 로컬 |
| `SUPABASE_KEY` | publishable 키 | Vercel 환경변수 + 로컬 |

- **Vercel**: Project → Settings → Environment Variables 에 Production(필요 시 Preview) 대상으로 등록
- **로컬**: PowerShell에서 환경변수로 주입하거나, 개발 편의상 `.streamlit/secrets.toml` 에
  같은 이름으로 넣어도 됩니다. (이 파일은 `.gitignore` 처리되어 GitHub에 올라가지 않습니다)

```toml
# .streamlit/secrets.toml (로컬 전용, 커밋 금지)
SUPABASE_URL = "https://<프로젝트-ref>.supabase.co"
SUPABASE_KEY = "<publishable 키>"
```

## 빠른 실행 (로컬, conda `fast_api` 환경)

이 프로젝트는 **기존 conda 환경 `fast_api`** 를 사용합니다. 별도 `.venv`를 만들지 않습니다.

```powershell
conda activate fast_api
pip install -r requirements.txt
# 환경변수 설정 (위 표 참고) 후:
python -m uvicorn app:app --host 0.0.0.0 --port 8501
```

또는 `run.bat` 더블클릭 (conda `fast_api` 환경 확인 → 패키지 설치 → uvicorn 실행).
브라우저에서 <http://localhost:8501> 접속.

> 다른 conda 환경을 쓰려면 `run.bat` 실행 전에 `CONDA_ENV_NAME` 환경변수를 설정하세요.
> `fast_api` 환경이 없다면 `conda create -n fast_api python=3.10` 으로 먼저 만드세요.

## Vercel 배포

1. GitHub에 push 합니다. (`.env`, `.streamlit/secrets.toml`, `.vercel/` 은 `.gitignore` 처리됨)
2. <https://vercel.com/new> → 저장소 `coffee_order` Import
   - Root Directory: 저장소 루트
   - Framework Preset: `fastapi` 가 자동 감지되어야 합니다. (`requirements.txt`에 `fastapi` 포함)
   - Python 버전: `.python-version`의 `3.12` 사용
3. **Settings → Environment Variables** 에 `SUPABASE_URL`, `SUPABASE_KEY` 등록
   - 환경변수를 배포 후에 추가/변경했다면 **Redeploy** 해야 반영됩니다.
4. Deploy (첫 배포는 production으로 올라갑니다)

배포 후 확인:

- `https://<배포 URL>/` 에서 주문 폼이 열리는지
- `https://<배포 URL>/health` → `{"status":"ok","supabase_configured":true}`
- 주문 추가 → Supabase **Table Editor → orders** 에 row 생성
- 다른 브라우저(시크릿 창)에서 동시 주문 → 2초 내 반영
- 재배포 후에도 주문이 남아 있는지 확인

> Vercel 앱 URL은 기본적으로 공개입니다. 링크를 아는 사람은 누구나 주문을
> 추가·삭제할 수 있습니다. 외부 노출을 막아야 하면 Vercel의 배포 보호
> (Deployment Protection)나 간단한 비밀번호 게이트를 추가하세요.

## 사용 방법

1. 이름을 입력하고 메뉴·온도·수량·옵션을 고릅니다.
2. `주문 추가`를 누르면 모든 접속 화면에 곧바로 반영됩니다.
3. 잘못 넣은 주문은 오른쪽 주문 카드의 `✕` 로 **누구나** 삭제할 수 있습니다.
4. 맨 아래 `📋 취합 결과 복사` 를 누르면 주문자별/메뉴별로 정리된 텍스트가 클립보드에 복사됩니다.
   - `⬇️ txt 저장` 으로 파일로 받을 수도 있습니다.
   - `🧹 전체 비우기` 는 확인 절차를 거쳐 모든 주문을 삭제합니다.
5. `자동 갱신` 토글을 끄면 취합 결과가 자동으로 바뀌지 않아 텍스트를 편하게 선택할 수 있습니다.
   다시 최신으로 만들려면 `🔄` 버튼을 누르세요.

## 가격 단위

메뉴판의 숫자를 **천원 단위**로 해석합니다. (예: 3.8 → 3,800원)
`menu.py` 상단의 `PRICE_UNIT` 값을 바꾸면 됩니다.
디카페인·샷 추가·우유 변경·시럽 추가 금액은 `ADDON_PRICE` 입니다.
주문 단가는 서버(`app.py`의 `price_for`)가 메뉴 데이터 기준으로 다시 계산합니다.

## 메뉴 수정

`menu.py` 의 `ITEMS` 목록을 수정하세요. 화면의 메뉴 목록은 `/api/menu` 로 이 데이터를 그대로 받습니다.

| 필드 | 설명 |
| --- | --- |
| `temp` | `"BOTH"` / `"HOT"` / `"ICE"` |
| `coffee` | 디카페인·샷 추가 옵션 표시 |
| `milk` | 우유 변경(두유/오트밀크) 옵션 표시 |
| `syrup` | 시럽 추가 옵션 표시 |
| `new` | `NEW` 배지 표시 |

## 데이터

- 주문은 Supabase `public.orders` 테이블에 저장됩니다.
- 초기화: 앱의 `🧹 전체 비우기`, 또는 Supabase SQL Editor 에서

  ```sql
  truncate table public.orders restart identity;
  ```

- 여러 명이 동시에 주문해도 안전하도록 Postgres 가 처리합니다. (별도 잠금 불필요)

## 레거시 Streamlit (로컬 개발용)

기존 Streamlit 화면은 `streamlit_app.py`로 남겨 두었습니다. Vercel 배포에는 쓰지 않습니다.

```powershell
conda activate fast_api
pip install -r requirements-streamlit.txt
python -m streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
```

이 경우 접속 정보는 `.streamlit/secrets.toml` 또는 환경변수에서 읽습니다.

## 문제 해결

| 증상 | 확인 |
| --- | --- |
| `PYTHON_ENTRYPOINT_NOT_FOUND` | `app.py` 최상위에 `app = FastAPI()` 가 있어야 합니다. Streamlit 스크립트를 `app.py`에 두면 재발합니다. |
| `SUPABASE_URL / SUPABASE_KEY 가 설정되지 않았습니다` | Vercel 환경변수 등록 여부 + Redeploy, 로컬은 환경변수/`.streamlit/secrets.toml` 확인 |
| `Could not find the table 'public.orders'` | `supabase_schema.sql` 미실행 → SQL Editor 에서 실행 |
| 주문이 저장되지 않음 | Supabase 프로젝트 일시정지 여부, RLS 정책/권한 확인 |
| `getaddrinfo failed` / DNS 오류 | 프로젝트 호스트가 존재하는지 확인 (삭제·만료된 프로젝트는 복원하거나 새 프로젝트 필요) |
| 다른 사람 화면에 반영이 느림 | 정상 (2초 폴링). 필요하면 `static/index.html`의 polling 간격을 조정하세요. |
| 로컬 접속이 안 됨 | 방화벽 8501, 서버 PC IP, 같은 네트워크 여부 확인 |

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `app.py` | FastAPI 앱 (Vercel 진입점, 최상위 `app` 변수) |
| `static/index.html` | 주문 폼/목록/취합 결과 화면 (vanilla JS) |
| `menu.py` | 메뉴 데이터와 가격 |
| `store.py` | Supabase 저장소 (환경변수/secrets.toml) |
| `report.py` | 취합 텍스트 생성 |
| `supabase_schema.sql` | 테이블·정책 생성 SQL |
| `requirements.txt` | 배포/로컬 FastAPI 실행 의존성 |
| `requirements-streamlit.txt` | 레거시 Streamlit 실행 의존성 |
| `.python-version` | Vercel Python 버전 (3.12) |
| `.streamlit/secrets.toml` | 로컬 Supabase 접속 정보 (Git 제외) |
| `run.bat` | conda `fast_api` 환경으로 로컬 실행 |
