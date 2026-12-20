"""Local contracts for the RR65 variant. These checks cannot compile Pine."""

import re
from pathlib import Path

TV = Path(__file__).resolve().parents[1] / "scripts" / "tradingview"
BASE = (TV / "patrick_vp_jst_reverse_cost10_scanner.pine").read_text(encoding="utf-8")
RR65 = (TV / "patrick_k10_rr65_research.pine").read_text(encoding="utf-8")


def section(source: str, start: str, end: str) -> str:
    begin = source.index(start)
    return source[begin : source.index(end, begin)].strip()


def test_research_indicator_keeps_original_scan_universe_and_sweeps():
    assert RR65.startswith('//@version=6\nindicator("Patrick K10 RR65 Research"')
    assert "実運用未採用" in RR65
    assert not re.search(r"\b(?:strategy|alertcondition|alert)\s*\(", RR65)
    assert RR65.count("input.symbol(") == 9
    for start, end in [
        ("string symbol1 =", "int tableTextSize"),
        ("bool showSweeps", "type H4Bar"),
        ("f_jstDay(int", "method enterPosition("),
        ("method selectAtOpen(", "method process("),
        ("f_symbolTerms() =>", "f_scan() =>"),
    ]:
        assert section(RR65, start, end) == section(BASE, start, end)


def test_only_the_final_gate_changes_in_the_m1_process():
    assert "const float MAX_TARGET_STOP_RATIO = 0.65\n" in RR65
    assert RR65.count("MAX_TARGET_STOP_RATIO") == 2
    assert RR65.count("e.enterPosition(") == 1
    process = section(RR65, "method process(", "f_symbolTerms() =>")
    reject = (
        "                    else if math.abs(e.pendingStop - actual) / "
        "math.abs(actual - e.pendingS.target) > MAX_TARGET_STOP_RATIO\n"
        "                        e.recordScan(SCAN_RR_LARGE, 0, na, na, na)\n"
    )
    assert (
        reject
        + "                    else\n                        e.enterPosition(t, actual)"
        in process
    )
    assert process.replace(reject, "") == section(
        BASE, "method process(", "f_symbolTerms() =>"
    )
    assert 'SCAN_RR_LARGE => fillLabel + " 見送り・利確幅が損切り幅の65%超"' in RR65


def test_preserve_levels_and_remember_only_filled_orders():
    enter = section(RR65, "method enterPosition(", "method selectAtOpen(")
    for assignment in (
        "e.entry := quote",
        "e.stop := s.target",
        "e.target := e.pendingStop",
    ):
        assert assignment in enter
    for field, value in [
        ("Time", "t"),
        ("Side", "e.side"),
        ("Entry", "e.entry"),
        ("TP", "e.target"),
        ("SL", "e.stop"),
    ]:
        assert RR65.count(f"e.lastFill{field} :=") == 1
        assert f"e.lastFill{field} := {value}\n" in enter
    assert RR65.count("s.used := true") == 1
    assert enter.index("s.used := true") < enter.index("e.lastFillTime := t")


def test_chart_has_its_own_deeper_history_on_the_chart_provider():
    scan = section(RR65, "f_scan() =>", "type PastEntry")
    assert "e.process(time[1], open[1], high[1], low[1], close[1], volume[1]," in scan
    assert RR65.count("lookahead=barmerge.lookahead_off") == 2
    assert "string chartTicker = ticker.standard(syminfo.tickerid)" in RR65
    assert "int chartHistory = input.int(100000," in RR65
    assert "calc_bars_count=chartHistory" in RR65
    assert "calc_bars_count=M1_HISTORY" in RR65
    assert RR65.index('request.security(chartTicker, "1", f_chartScan()') < RR65.index(
        "if showScanner"
    )
    loop = section(
        RR65, "for [index, scanSymbol]", "if barstate.islast and showScanner"
    )
    reuse, separate = loop.split("        else\n")
    assert "ticker.standard(scanSymbol) == chartTicker" in reuse
    assert (
        "chartDay, chartMinute, chartState, chartSide, chartEntry, chartTP, chartSL"
        in reuse
    )
    assert 'request.security(scanSymbol, "1", f_watchScan()' in separate
    assert "f_drawTrade(" not in loop
    for name, end, size in [
        ("f_scan() =>", "type PastEntry", 15),
        ("f_chartScan() =>", "f_watchScan() =>", 11),
        ("f_watchScan() =>", "f_price(float", 9),
    ]:
        returned = section(RR65, name, end).splitlines()[-1].strip()
        assert len(returned[1:-1].split(", ")) == size


def test_history_collects_only_fills_in_m1_before_sampling():
    chart = section(RR65, "f_chartScan() =>", "f_watchScan() =>")
    assert "var array<PastEntry> history" in chart
    assert "not na(fillTime) and fillTime == lastMinute" in chart
    assert "array.last(history).filledAt < fillTime" in chart
    assert "array.size(history) >= keepTradeHistory" in chart
    assert chart.index("array.shift(history)") < chart.index("array.push(history,")
    assert "PastEntry.new(fillTime, fillSide, fillEntry, fillTP, fillSL)" in chart
    assert "barstate.islast ? history : na" in chart
    assert "label.new" not in chart
    assert "line.new" not in chart


def test_history_draws_the_entry_candle_and_keeps_price_labels():
    draw = section(RR65, "f_drawTrade(int", "f_row(table")
    for price in ("entry", "tp", "sl"):
        assert f"f_price({price}, tick)" in draw
    assert "array.shift(tradeDrawings)" in draw
    assert draw.count("line.new(") == draw.count("line.delete(") == 3
    assert draw.count("label.new(") == draw.count("label.delete(") == 4
    assert draw.count("xloc=xloc.bar_time") == 7
    assert 'label.new(filledAt, entry, buy ? "▲ BUY" : "▼ SELL"' in draw
    assert "buy ? yloc.belowbar : yloc.abovebar" in draw
    assert "keepTradeHistory = input.int(20," in RR65
    assert "maxval=40" in RR65
    assert "max_labels_count=200" in RR65
    assert 3 * (120 + 40) <= 500 and 4 * 40 <= 200


def test_last_bar_lists_newest_first_including_off_chart_history():
    panel = section(RR65, "var int chartStart", "const int FOOTER_ROW")
    assert "table.new(position.bottom_left" in panel
    assert "historyRows + 3, border_width=0" in panel
    assert (
        'table.cell(historyPanel, 0, historyRows + 2, " ", text_size=32, bgcolor=na)'
        in panel
    )
    assert 'str.format_time(past.filledAt, "yyyy/MM/dd HH:mm"' in RR65
    assert "if barstate.islast and showTradeHistory" in panel
    assert "past.filledAt >= chartStart" in panel
    assert "past.filledAt > lastDrawnFill" in panel
    assert "lastDrawnFill := past.filledAt" in panel
    assert "array.get(chartFills, count - 1 - offset)" in panel
    assert "math.min(count, historyRows)" in panel
    assert "判定に必要な履歴が不足" in panel and "該当なし" in panel
    assert "チャートの読込範囲外" in RR65
    assert 'array.from("日時 JST", "方向", "Entry", "TP", "SL")' in panel
