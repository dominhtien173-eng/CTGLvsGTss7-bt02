"""Các hàm xử lý dữ liệu giá đóng cửa và phân tích giao dịch (SSI Price Lab CLI)."""

from __future__ import annotations

import sys
import timeit

MIN_PRICE = 1_000
MAX_PRICE = 10_000_000


def make_prices() -> list[int]:
    """Dữ liệu mẫu 10 phiên đóng cửa của FPT (từ phiên cũ đến phiên mới)."""
    return [
        95_000,
        97_000,
        96_000,
        94_000,
        98_000,
        97_500,
        100_000,
        99_000,
        101_500,
        102_100,
    ]


def format_vnd(amount: int) -> str:
    """Định dạng số nguyên thành chuỗi tiền tệ kiểu Việt Nam, ví dụ 102800 -> '102.800đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_price(prices: list[int], raw_value: object) -> tuple[bool, str]:
    """Kiểm tra và thêm giá phiên mới vào danh sách; không gọi input() hay print()."""
    if isinstance(raw_value, bool) or not isinstance(raw_value, int):
        return False, "Giá đóng cửa phải là số nguyên trong khoảng 1.000đ đến 10.000.000đ."
    if raw_value < MIN_PRICE or raw_value > MAX_PRICE:
        return False, "Giá đóng cửa phải nằm trong khoảng từ 1.000đ đến 10.000.000đ."

    prices.append(raw_value)
    return True, f"Đã thêm phiên {len(prices)}."


def recent_prices_summary(prices: list[int], k: object) -> tuple[bool, str]:
    """Lấy tối đa k phiên gần nhất và tính giá trung bình làm tròn xuống."""
    if isinstance(k, bool) or not isinstance(k, int) or k <= 0:
        return False, "Số phiên k phải là số nguyên dương."

    if not prices:
        return True, "Chưa có dữ liệu phiên nào."

    selected = prices[-k:] if k < len(prices) else list(prices)
    avg_price = sum(selected) // len(selected)
    formatted_series = ", ".join(format_vnd(p) for p in selected)
    return (
        True,
        f"{formatted_series}\nTrung bình {len(selected)} phiên: {format_vnd(avg_price)}",
    )


def best_trade(prices: list[int]) -> str:
    """Tìm cặp (phiên mua, phiên bán) lãi lớn nhất trong một lượt duyệt, bộ nhớ phụ O(1).

    Khi có nhiều cách cùng mức lãi tối đa:
    - Ưu tiên phiên bán sớm nhất.
    - Nếu vẫn bằng nhau, ưu tiên phiên mua sớm nhất.
    """
    n = len(prices)
    if n < 2:
        return "Không có cách mua bán nào có lãi."

    min_price = prices[0]
    min_session = 1  # Chỉ số phiên 1-based

    best_profit = 0
    best_buy = 1
    best_sell = 1

    for idx in range(1, n):
        current_price = prices[idx]
        current_session = idx + 1
        profit = current_price - min_price

        # Chỉ cập nhật khi lãi thực sự lớn hơn để giữ phiên bán sớm nhất
        # và phiên mua sớm nhất tương ứng với min_session hiện tại.
        if profit > best_profit:
            best_profit = profit
            best_buy = min_session
            best_sell = current_session

        # Chỉ cập nhật giá thấp nhất khi nhỏ hơn nghiêm ngặt để giữ phiên mua sớm nhất.
        if current_price < min_price:
            min_price = current_price
            min_session = current_session

    if best_profit <= 0:
        return "Không có cách mua bán nào có lãi."

    return (
        f"Mua phiên {best_buy}, bán phiên {best_sell}: "
        f"lãi {format_vnd(best_profit)} mỗi cổ phiếu."
    )


def benchmark(sizes: tuple[int, ...] = (50_000, 100_000, 200_000), repeats: int = 20) -> list[dict[str, object]]:
    """Đo thời gian best_trade (ms) bằng timeit và sys.getsizeof của list giá."""
    results: list[dict[str, object]] = []
    prev_ms: float | None = None

    for n in sizes:
        sample_prices = [100_000 + (i % 500) - 250 for i in range(n)]
        timer = timeit.Timer(lambda data=sample_prices: best_trade(data))
        total_sec = timer.timeit(number=repeats)
        avg_ms = (total_sec / repeats) * 1000.0
        size_bytes = sys.getsizeof(sample_prices)

        ratio_str = ""
        if prev_ms is not None and prev_ms > 0:
            ratio_str = f" (x{avg_ms / prev_ms:.1f})"

        results.append(
            {
                "n": n,
                "ms": avg_ms,
                "ratio_str": ratio_str,
                "sizeof": size_bytes,
            }
        )
        prev_ms = avg_ms

    return results


def format_benchmark_table(rows: list[dict[str, object]]) -> str:
    """Định dạng bảng kết quả đo hiệu năng."""
    lines = ["n | best_trade (ms) | getsizeof list giá (byte)"]
    for row in rows:
        n_val = row["n"]
        ms_val = float(row["ms"])
        ratio_str = str(row["ratio_str"])
        size_val = row["sizeof"]
        lines.append(f"{n_val} | {ms_val:.2f}{ratio_str} | {size_val}")
    return "\n".join(lines)