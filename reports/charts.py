"""
Генерация графиков через matplotlib.
"""
import io
import logging
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # без GUI
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

logger = logging.getLogger(__name__)

COLORS = [
    "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7",
    "#DDA0DD", "#98D8C8", "#F7DC6F", "#BB8FCE", "#85C1E9",
    "#F0B27A", "#82E0AA", "#F1948A", "#7FB3D3", "#A9DFBF",
]


def _base_style():
    plt.rcParams.update({
        "figure.facecolor": "#1E1E2E",
        "axes.facecolor": "#1E1E2E",
        "axes.edgecolor": "#444",
        "axes.labelcolor": "#CDD6F4",
        "xtick.color": "#CDD6F4",
        "ytick.color": "#CDD6F4",
        "text.color": "#CDD6F4",
        "grid.color": "#333",
        "grid.linestyle": "--",
        "grid.alpha": 0.5,
    })


def pie_chart_by_category(records: list[dict], tx_type: str = "Расход") -> io.BytesIO:
    """Круговая диаграмма расходов/доходов по категориям."""
    _base_style()
    totals: dict[str, float] = defaultdict(float)

    for r in records:
        if r.get("Тип") == tx_type:
            try:
                totals[r["Категория"]] += abs(float(r.get("Сумма", 0)))
            except (ValueError, TypeError):
                pass

    if not totals:
        return None

    labels = list(totals.keys())
    values = list(totals.values())
    colors = COLORS[: len(labels)]

    fig, ax = plt.subplots(figsize=(8, 6))
    wedges, texts, autotexts = ax.pie(
        values,
        labels=None,
        autopct="%1.1f%%",
        colors=colors,
        startangle=140,
        pctdistance=0.8,
        wedgeprops={"edgecolor": "#1E1E2E", "linewidth": 2},
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_color("white")

    ax.legend(
        wedges,
        [f"{l} ({v:,.0f} ₽)" for l, v in zip(labels, values)],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=2,
        fontsize=9,
        framealpha=0.1,
    )
    ax.set_title(f"{tx_type}ы по категориям", fontsize=14, pad=20)
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    buf.seek(0)
    plt.close()
    return buf


def bar_chart_by_day(records: list[dict], tx_type: str = "Расход") -> io.BytesIO:
    """Столбчатый график по дням."""
    _base_style()
    from datetime import datetime

    daily: dict[str, float] = defaultdict(float)

    for r in records:
        if r.get("Тип") == tx_type:
            try:
                date_str = r["Дата"][:10]  # DD.MM.YYYY
                daily[date_str] += abs(float(r.get("Сумма", 0)))
            except (ValueError, TypeError, KeyError):
                pass

    if not daily:
        return None

    # Сортируем по дате
    sorted_days = sorted(daily.items(), key=lambda x: datetime.strptime(x[0], "%d.%m.%Y"))
    dates = [d[0] for d in sorted_days]
    amounts = [d[1] for d in sorted_days]

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(dates, amounts, color="#4ECDC4", edgecolor="#1E1E2E", linewidth=0.8)

    # Значения над столбцами
    for bar, val in zip(bars, amounts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(amounts) * 0.01,
            f"{val:,.0f}",
            ha="center", va="bottom", fontsize=8, color="#CDD6F4",
        )

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f} ₽"))
    ax.set_title(f"{tx_type}ы по дням", fontsize=14, pad=15)
    ax.set_xlabel("Дата")
    ax.set_ylabel("Сумма, ₽")
    plt.xticks(rotation=30, ha="right", fontsize=8)
    ax.grid(axis="y")
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    buf.seek(0)
    plt.close()
    return buf
