"""모든 프로그램이 함께 쓰는 화면 꾸미기 모듈이에요.

rich 패키지로 색깔, 표, 상자 모양을 한 곳에서 정해 두고,
main.py, report.py, make_data.py, split_monthly.py가 모두 이 파일을 가져다 써요.
그래서 여기만 고치면 모든 프로그램의 디자인이 한꺼번에 바뀌어요.
"""

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme

# 색깔에 이름을 붙여 둔 "테마"예요.
# 코드에서는 "green" 대신 "money"처럼 뜻이 있는 이름으로 색을 써요.
THEME = Theme(
    {
        "accent": "bold cyan",  # 강조하고 싶은 글자
        "money": "green",  # 금액
        "number": "yellow",  # 수량, 건수 같은 숫자
        "date": "cyan",  # 날짜, 월
        "label": "magenta",  # 지역, 상품 같은 이름
        "ok": "bold green",  # 성공 표시
        "muted": "dim",  # 덜 중요한 설명 글자
        "path": "underline cyan",  # 파일 경로
        "highlight": "bold black on yellow",  # 눈에 띄게 칠할 줄
    }
)

# 화면에 출력할 때 쓰는 콘솔이에요. 모든 프로그램이 이 하나를 같이 써요.
console = Console(theme=THEME)


def won(amount):
    """금액에 천 단위 쉼표를 넣어 글자로 바꿔요. 예: 1234567 → '1,234,567'"""
    return f"{int(amount):,}"


def show_header(title, subtitle=""):
    """프로그램 맨 위에 보여 줄 제목 상자를 출력해요."""
    text = f"[bold]{title}[/]"
    if subtitle:
        text += f"\n[muted]{subtitle}[/]"
    console.print(Panel(text, box=box.ROUNDED, border_style="cyan", expand=False))
    console.print()


def show_info(label, value):
    """'이름: 값' 모양의 정보 한 줄을 출력해요."""
    console.print(f"  [accent]•[/] {label}: {value}")


def show_success(message, path=None):
    """작업이 잘 끝났다는 메시지를 출력해요. path를 주면 경로도 함께 보여 줘요."""
    text = f"[ok]✔[/] {message}"
    if path is not None:
        text += f" [path]{path}[/]"
    console.print(text)


def new_table(title, show_footer=False):
    """모든 프로그램에서 똑같은 모양으로 쓰는 표를 새로 만들어요."""
    return Table(
        title=f"[bold]{title}[/]",
        box=box.ROUNDED,  # 모서리가 둥근 테두리
        border_style="cyan",
        header_style="bold white on blue",  # 제목 줄: 파란 배경에 흰 글씨
        footer_style="bold",
        row_styles=["", "dim"],  # 줄마다 번갈아 흐리게 해서 읽기 쉽게 해요
        show_footer=show_footer,
        title_justify="left",
    )
