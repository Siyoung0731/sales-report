"""data/sales_2026.xlsx를 월별로 나눠서 data/monthly 폴더에 저장하는 프로그램이에요.

원본 파일은 읽기만 하고 절대 수정하지 않아요.
"""

from pathlib import Path

import pandas as pd

from ui import console, new_table, show_header, show_info, show_success

# 원본 파일과 결과를 저장할 폴더 위치
SOURCE_FILE = Path("data/sales_2026.xlsx")
MONTHLY_DIR = Path("data/monthly")


def load_sales():
    """원본 엑셀 파일에서 판매 데이터를 읽어 와요."""
    return pd.read_excel(SOURCE_FILE, sheet_name="판매")


def save_by_month(df):
    """'날짜' 열을 기준으로 월마다 나눠서 파일로 저장하고, 결과를 표로 보여 줘요."""
    # 폴더가 없으면 새로 만들어요.
    MONTHLY_DIR.mkdir(parents=True, exist_ok=True)

    # 저장한 파일 목록을 보여 줄 표 (모양은 ui.py에서 정해요)
    table = new_table("월별로 나눈 파일", show_footer=True)
    table.add_column("월", style="date", footer="합계")
    table.add_column("파일", style="path")
    table.add_column("행 수", justify="right", style="number", footer=f"{len(df):,}")

    # '2026-01' 같은 '연-월' 글자를 만들어요.
    months = df["날짜"].dt.strftime("%Y-%m")

    # 같은 달끼리 묶어서 하나씩 저장해요.
    for month, month_df in df.groupby(months):
        file_path = MONTHLY_DIR / f"{month}.xlsx"
        month_df.to_excel(file_path, sheet_name="판매", index=False)
        table.add_row(month, str(file_path), f"{len(month_df):,}")

    console.print(table)


def main():
    show_header("월별 파일 나누기", f"입력 파일: {SOURCE_FILE}")
    df = load_sales()
    show_info("원본 데이터", f"[number]{len(df):,}행[/]")
    console.print()
    save_by_month(df)
    console.print()
    show_success("월별 파일을 모두 저장했어요:", MONTHLY_DIR)


if __name__ == "__main__":
    main()
