# ☕ CACHI 주문 취합

부서에서 여러 명이 **동시에** 카페 메뉴를 주문하고, 마지막에 취합 결과를 **텍스트로 복사**할 수 있는 Streamlit 앱입니다.

- 주문 추가/삭제는 누구나 가능
- 다른 사람이 넣은 주문이 2초 이내에 모든 화면에 반영
- 주문자별·메뉴별로 정리된 결과를 버튼 한 번으로 클립보드 복사
- 주문 데이터는 **Supabase(Postgres)** 에 저장 → 재배포·재시작해도 유지
- 서버 한 대에서 실행하면 부서원들은 브라우저로 접속 (Streamlit Cloud 배포도 가능)

## 빠른 실행 (로컬, conda `fast_api` 환경)

이 프로젝트는 **기존 conda 환경 `fast_api`** 를 사용합니다. 별도 `.venv` 를 만들지 않습니다.

1. `.streamlit/secrets.toml` 에 Supabase 접속 정보를 넣습니다. (아래 "설정" 참고)
2. 필요한 패키지를 `fast_api` 환경에 설치합니다.

   ```powershell
   conda activate fast_api
   pip install -r requirements.txt
   ```

3. `run.bat` 더블클릭 (conda `fast_api` 환경의 python으로 패키지 설치 후 서버 실행)
   또는 conda 환경을 활성화한 터미널에서 아래 명령을 실행합니다.
4. 브라우저에서 <http://localhost:8501> 접속

> 다른 conda 환경을 쓰려면 `run.bat` 실행 전에 `CONDA_ENV_NAME` 환경변수를 설정하세요.
> `fast_api` 환경이 없다면 `conda create -n fast_api python=3.10` 으로 먼저 만드세요.

## 설정

### 1) Supabase

1. <https://supabase.com> 에서 프로젝트를 만듭니다. (Region: `ap-northeast-2 (Seoul)` 권장)
2. **SQL Editor** 에서 [`supabase_schema.sql`](supabase_schema.sql) 내용을 실행합니다.
3. **Project Settings → API** 에서 `Project URL` 과 `publishable`(또는 `anon`) 키를 복사합니다.

### 2) 시크릿

`.streamlit/secrets.toml` 파일을 만들고 아래처럼 채웁니다.
이 파일은 `.gitignore` 에 포함되어 GitHub 에 올라가지 않습니다.

```toml
SUPABASE_URL = "https://<프로젝트-ref>.supabase.co"
SUPABASE_KEY = "<publishable 키>"
```

예시 파일은 `.streamlit/secrets.toml.example` 에 있습니다.

> **키 종류**
> - `publishable` / `anon` 키: RLS 정책 범위 안에서만 동작. 이 앱은 로그인이 없어서 `orders` 테이블에 읽기/추가/삭제를 허용해 두었습니다.
> - `secret` / `service_role` 키: RLS 를 무시하는 관리자 키. 서버에서만 쓰고 절대 Git·브라우저에 노출하지 마세요.
>
> 어느 키든 **Streamlit 서버에서만** 사용하고, 코드/README/커밋에 직접 적지 마세요.

## 부서원들과 함께 쓰기 (사내 서버)

- 앱을 켠 PC가 서버 역할을 합니다. `run.bat` 창을 닫으면 접속이 끊깁니다.
- 같은 네트워크(사내망/VPN)에서 `http://<서버 PC의 IP>:8501` 로 접속합니다.
- 서버 PC IP 확인: 명령 프롬프트에서 `ipconfig` → IPv4 주소
- 접속이 안 되면 Windows 방화벽에서 8501 포트를 허용하세요. (관리자 PowerShell)

  ```powershell
  New-NetFirewallRule -DisplayName "CACHI 주문" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow
  ```

## Streamlit Community Cloud 배포

1. GitHub 저장소에 push (`data/`, `.streamlit/secrets.toml` 제외 — `.gitignore` 처리됨)
2. <https://share.streamlit.io> → **New app** → repo / branch / `app.py` 선택
3. **Advanced settings → Python version**: `3.11` 또는 `3.12`
4. **App settings → Secrets** 에 `.streamlit/secrets.toml` 과 같은 내용을 붙여넣기

   ```toml
   SUPABASE_URL = "https://<프로젝트-ref>.supabase.co"
   SUPABASE_KEY = "<publishable 키>"
   ```

5. Deploy

배포 후 확인:

- 주문 추가 → Supabase **Table Editor → orders** 에 row 생성
- 다른 브라우저(시크릿 창)에서 동시 주문 → 2초 내 반영
- Reboot / 재배포 후에도 주문이 남아 있는지 확인

> Cloud 앱 URL 은 기본적으로 공개입니다. 링크를 아는 사람은 누구나 주문을 추가·삭제할 수 있습니다.
> 외부 노출을 막아야 하면 사내 서버 배포 또는 간단한 비밀번호 게이트를 추가하세요.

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

## 메뉴 수정

`menu.py` 의 `ITEMS` 목록을 수정하세요.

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

## 직접 실행

conda `fast_api` 환경을 활성화한 뒤 실행합니다.

```powershell
conda activate fast_api
pip install -r requirements.txt
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

`--server.address`/`--server.port` 는 로컬 LAN 접속용입니다. Cloud 에서는 플랫폼이 포트를 지정하므로
`.streamlit/config.toml` 에는 넣지 않고 실행 인자로만 전달합니다.

## 문제 해결

| 증상 | 확인 |
| --- | --- |
| `SUPABASE_URL / SUPABASE_KEY 가 설정되지 않았습니다` | `.streamlit/secrets.toml` 존재 여부, 키 이름 확인 |
| `Could not find the table 'public.orders'` | `supabase_schema.sql` 미실행 → SQL Editor 에서 실행 |
| 주문이 저장되지 않음 | Supabase 프로젝트 일시정지 여부, RLS 정책/권한 확인 |
| 다른 사람 화면에 반영이 느림 | 정상 (2초 폴링). Cloud 에서는 전송량 절약을 위해 `ORDERS_REFRESH` 를 `3s`~`5s` 로 조정 가능 |
| 접속이 안 됨 | 방화벽 8501, 서버 PC IP, 같은 네트워크 여부 확인 |

## 파일 구성

| 파일 | 역할 |
| --- | --- |
| `app.py` | 화면/UI |
| `menu.py` | 메뉴 데이터와 가격 |
| `store.py` | Supabase 저장소 |
| `report.py` | 취합 텍스트 생성 |
| `supabase_schema.sql` | 테이블·정책 생성 SQL |
| `.streamlit/config.toml` | 테마·서버 설정 |
| `.streamlit/secrets.toml` | Supabase 접속 정보 (Git 제외) |
| `run.bat` | 실행 스크립트 |
