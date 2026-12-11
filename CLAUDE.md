# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 이 폴더는 무엇인가요

`sales-report`는 판매 데이터를 읽어서 보고서를 만드는 연습 프로젝트예요. 아직 막 만든 상태라서 `main.py`에는 인사말만 출력하는 `main()` 함수만 있어요.

상위 폴더(`vibe-coding`)의 다른 연습 파일들과 달리, 이 폴더는 **uv로 관리하는 파이썬 프로젝트**예요. 패키지는 `pyproject.toml`에 적혀 있고, 정확한 버전은 `uv.lock`에 고정돼 있어요.

- 파이썬 버전: 3.13.17 (`.python-version`)
- 사용하는 패키지: `pandas`(표 데이터 다루기), `openpyxl`(엑셀 파일 읽고 쓰기)
- `data/`: 입력 데이터(판매 자료)를 넣는 폴더 (지금은 비어 있음)
- `output/`: 만든 보고서를 저장하는 폴더 (지금은 비어 있음)

아직 테스트, 린트 설정은 없어요.

## 실행 방법

```powershell
uv sync              # .venv에 패키지 설치 (처음 한 번, 또는 pyproject.toml이 바뀐 뒤)
uv run main.py       # 프로그램 실행
uv add <패키지이름>   # 새 패키지 추가 (pyproject.toml과 uv.lock이 함께 바뀜)
```

`pip install`로 직접 설치하지 말고 `uv add`를 사용해요. 그래야 `pyproject.toml`과 `uv.lock`이 맞게 유지돼요.

## 사용자에 대해

- 사용자는 코딩 초보자예요. 모든 설명은 쉬운 한국어로 해요.

## 코드 작성 규칙

- 코드에는 한국어 주석을 달아요. 주석과 docstring은 초보자도 이해할 수 있는 쉬운 한국어로 써요: 쉬운 문법, 짧은 함수, 설명하는 주석.
- `main()` 함수는 `if __name__ == "__main__":` 아래에서 실행해요.
- 파이썬 실행은 `uv run`을, 패키지 설치는 `uv add`를 사용해요.

## 데이터 파일 규칙

- 입력 파일은 `data/`에서 읽어요. **`data/` 폴더의 원본 파일은 절대 수정하지 않아요.**
- 결과는 항상 `output/` 폴더에 **새 파일**로 저장해요.

## 결과를 알려 줄 때

- 계산 결과를 알려 줄 때는 어떤 기준으로 계산했는지 함께 설명해요. (예: 어떤 열을 썼는지, 어떤 기간인지, 빠진 값은 어떻게 처리했는지)
- 금액은 천 단위 쉼표를 넣어 보여 줘요. (예: `1234567` → `1,234,567`)

## 커밋 규칙

- 커밋 메시지는 한국어로 써요.
