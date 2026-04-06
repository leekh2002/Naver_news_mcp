# 11주차 실습: MCP와 PCAP 기반 서버 실습

이 프로젝트는 `11-lab-mcp-pcap.pdf` 실습 자료를 바탕으로 진행한 11주차 과제 저장소이다.  
실습의 핵심 주제는 다음 두 가지다.

- MCP(Model Context Protocol) 서버 작성 및 도구 연동
- 웹 서버 동작과 패킷 캡처 결과 확인

저장소에는 MCP 예제 서버 2개와 파일 서버 1개, 그리고 패킷 캡처 파일이 포함되어 있다.

## 실습 목표

- MCP의 기본 개념과 도구 서버 구조를 이해한다.
- Python으로 간단한 MCP 서버를 작성한다.
- Flask 기반 파일 서버를 실행하고 동작 방식을 확인한다.
- 서버 통신 결과를 `pcapng` 파일로 캡처해 네트워크 관점에서 분석한다.

## 프로젝트 구성

### `menu_mcp_server.py`

가장 단순한 형태의 MCP 서버 예제이다.

- `list_menu()` 도구 제공
- `recommend_menu(preference)` 도구 제공
- `stdio` 방식으로 실행되는 FastMCP 서버

이 파일은 MCP 서버 구조를 이해하기 위한 입문 예제로 볼 수 있다.

### `naver_news_mcp.py`

외부 웹 페이지를 조회하는 MCP 서버 예제이다.

- `requests`, `BeautifulSoup` 사용
- 네이버 뉴스 섹션별 제목 수집
- `fetch_news_all_sections(max_count)` 도구 제공

이 예제는 MCP 도구가 외부 HTTP 요청과 데이터 수집 작업을 수행할 수 있음을 보여준다.

#### 뉴스 MCP 서버 실행 결과

아래 이미지는 뉴스 MCP 서버 실행 결과 예시이다.

![뉴스 MCP 서버 실행 결과](./11주차-202102671-이규혁.png)

### `server.py`

Flask 기반 파일 서버이다.

- 업로드 폴더: `uploads/`
- 최대 업로드 크기: `100MB`
- 파일 목록 표시
- `/download/<filename>` 다운로드 제공
- 브라우저에서 확인 가능한 HTML UI 포함

실습 관점에서는 웹 서버 실행, 파일 제공, 다운로드 요청 흐름을 확인하는 용도로 적합하다.

### `test.pcapng`

실습 중 생성되거나 사용된 패킷 캡처 파일이다.  
Wireshark로 열어 서버 접속, 다운로드 요청, HTTP 통신 흐름을 분석할 수 있다.

### `11-lab-mcp-pcap.pdf`

11주차 실습 가이드 문서이다.  
MCP 개요, 도구 서버 실행, 실습 과제, 패킷 캡처 흐름을 참고해 현재 프로젝트가 구성되어 있다.

## 디렉터리 구조

```text
11주차/
├─ .venv/
├─ uploads/
│  └─ test.pcapng
├─ 11-lab-mcp-pcap.pdf
├─ 11주차-202102671-이규혁.pdf
├─ menu_mcp_server.py
├─ naver_news_mcp.py
├─ requirements.txt
├─ server.py
└─ test.pcapng
```

## 실행 환경

- Python 3.10 이상 권장
- Windows PowerShell 기준 실행

## 설치 및 설정

- Claude Desktop 설치
- Node.js 설치
- Python 3.x 및 라이브러리 설치:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install flask werkzeug
```

- MCP 서버 등록(config.json)

```JSON
{
  "mcpServers": {
    "naver-news": {
      "command": "python",
      "args": ["(본인 경로)/naver-news-mcp.py"],
      "cwd": "(본인 경로)",
      "env": {},
      "disabled": false
    }
  }
}
```

## 실행 방법

### 1. Flask 파일 서버 실행

```powershell
python server.py
```

접속 주소:

- `http://localhost:5000`
- `http://localhost:5000/download/<파일명>`

### 2. 뉴스 MCP 서버 실행

```powershell
python naver_news_mcp.py
```

## 실습에서 확인할 내용

### MCP 측면

- MCP 서버가 어떤 방식으로 tool을 등록하는지
- `FastMCP` 기반 서버가 어떻게 실행되는지
- 단순 반환형 도구와 외부 요청 기반 도구의 차이

### 서버 측면

- Flask 서버가 파일 목록을 어떻게 렌더링하는지
- 다운로드 요청이 어떤 URL로 처리되는지
- 브라우저 요청이 패킷으로 어떻게 보이는지

### 패킷 분석 측면

- `GET /` 요청 확인
- `GET /download/<filename>` 요청 확인
- HTTP 요청/응답 헤더 확인
- 로컬 서버 접속 흐름 확인

## 과제 관점 요약

이 저장소는 실습 자료의 흐름에 맞춰 다음 내용을 직접 다루도록 구성되어 있다.

- MCP 개념 이해
- 간단한 MCP 도구 서버 작성
- 외부 데이터를 가져오는 MCP 서버 작성
- 웹 서버 실행 및 파일 서비스 확인
- 서버 통신을 패킷으로 캡처하고 분석

## 주의 사항

- `server.py`에는 업로드 UI가 포함되어 있지만 실제 업로드 저장 처리 로직은 완전히 마무리되지 않았다.
- `requirements.txt`에 `flask`가 빠져 있다.
- 일부 소스 파일은 한글 인코딩이 깨져 보일 수 있다.
- `naver_news_mcp.py`의 하단 CLI 보조 코드는 바로 사용하기 전에 점검이 필요하다.

## 개선 가능 사항

- `server.py`에 실제 업로드 처리 추가
- 예외 처리 및 사용자 메시지 개선
- `requirements.txt` 정리
- UTF-8 인코딩 통일
- Wireshark 분석 결과를 문서화한 섹션 추가
