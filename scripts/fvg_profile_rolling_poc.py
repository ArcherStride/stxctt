# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore import pine_range
from pynecore.core.pine_cast import cast_int
from pynecore.core.series import inline_series
from pynecore.lib import (
    array, bar_index, barstate, box, chart, close, color, display, format,
    high, input, label, last_bar_index, line, low, math, na, nz, plot, script, string, ta, text,
    volume
)
from pynecore.types import Box, Persistent, Series

GRP: str = "Moving Average"


@script.indicator("Fair Value Gap Profile + Rolling POC [BigBeluga]", "FVG Profile + POC [Bigbeluga]", overlay=True, max_boxes_count=500, max_bars_back=5000, calc_bars_count=5000)
def main(
    period=input.int(500, "Lookback Period", tooltip="The number of bars back from the current price to analyze for Fair Value Gaps."),
    binSize=input.int(40, "Profile Resolution (Bins)", tooltip="The number of rows (price levels) the profile is divided into. Higher values create a more detailed but narrower profile."),
    offset=input.int(10, "Horizontal Offset", tooltip="Moves the profile further to the right of the current bar to avoid overlapping price action."),
    displayFVG=input.bool(True, "Show Fair Value Gaps", tooltip="When enabled, highlights individual FVG boxes directly on the price chart."),
    displayPer=input.bool(True, "Show Strength Percentage", tooltip="Displays the percentage of total gap activity for each price bin."),
    showPOC=input.bool(True, "Show Rolling POC Line", tooltip="Draws a line tracking the price level with the most FVG activity."),
    DisplayDelta=input.bool(True, "Show Delta Volume", tooltip="Shows the net volume difference between bullish and bearish gaps at that level."),
    Displayqty=input.bool(True, "Show Bull / Bear FVG Count", tooltip="Displays the total count of bullish (▲) and bearish (▼) gaps found in each bin."),
    heatMap=input.bool(False, "Enable Heatmap", tooltip="Overlays a color gradient on the background based on the density of gap activity.", inline="hm"),
    bullCol=input.color(color.lime, "Bullish/Bearish Color", tooltip="Color used for bullish gaps and positive volume delta.", inline="col"),
    bearCol=input.color(color.orange, "", tooltip="Color used for bearish gaps and negative volume delta.", inline="col"),
    bgColor=input.color(color.rgb(73, 73, 73, 80), "Background Colorㅤㅤ", tooltip="The background color of the profile area.", inline="col1"),
    pocCol=input.color(color.rgb(255, 102, 0), "POC Color", tooltip="The color of the Rolling Point of Control line."),
    maTypeInput=input.string("None", "Type", options=("None", "SMA", "EMA", "SMMA (RMA)", "WMA", "VWMA"), group=GRP, display=display.none),
    maLengthInput=input.int(25, "Length", group=GRP, display=display.none, inline="len"),
    autoLength=input.bool(False, "Auto", group=GRP, display=display.none, inline="len"),
    src: Series[float] = input(close, title="Source", group=GRP)
):
    topBot: list[float] = array.new_float()
    colorNA = color.new(color.black, 100)

    def get_poc():
        hi: float = ta.highest(high, period)
        lo: float = ta.lowest(low, period)
        stp: float = (hi - lo) / binSize

        counts: list[int] = array.new_int(binSize, 0)
        pocPrice: float = na(float)

        for i in pine_range(0, period - 1):
            if high[i + 2] < low[i]:
                avg = math.avg(high[i + 2], low[i])
                binIdx = math.floor((avg - lo) / stp)
                if binIdx >= 0 and binIdx < binSize:
                    array.set(counts, binIdx, array.get(counts, binIdx) + 1)

            if low[i + 2] > high[i]:
                avg = math.avg(low[i + 2], high[i])
                binIdx = math.floor((avg - lo) / stp)
                if binIdx >= 0 and binIdx < binSize:
                    array.set(counts, binIdx, array.get(counts, binIdx) + 1)

        maxAct = array.max(counts)
        if maxAct > 0:
            pocIdx = array.indexof(counts, maxAct)
            pocPrice = lo + stp * pocIdx + stp / 2
        return pocPrice

    rollingPoc = get_poc() if showPOC else na
    poc = ta.sma(rollingPoc, 10)
    plot(poc, 'Rolling POC', color=pocCol, linewidth=2, show_last=period, style=plot.style_linebr)
    if barstate.islast and showPOC:
        label.delete(inline_series(label.new(bar_index, poc, '< PoC', style=label.style_label_left, color=colorNA, textcolor=pocCol), 1))

    if barstate.islast:
        boxes: Persistent[list[Box]] = array.new_box()
        for b in boxes:
            box.delete(b)
        array.clear(boxes)

        for i in pine_range(0, period - 1):
            array.push(topBot, high[i])
            array.push(topBot, low[i])

        step = (array.max(topBot) - array.min(topBot)) / binSize
        bullGaps: list[int] = array.new_int(binSize, 0)
        bearGaps: list[int] = array.new_int(binSize, 0)
        bullVol: list[float] = array.new_float(binSize, 0.0)
        bearVol: list[float] = array.new_float(binSize, 0.0)

        for i in pine_range(0, period - 1):
            avgBull = math.avg(high[i + 2], low[i])
            avgBear = math.avg(low[i + 2], high[i])

            if high[i + 2] < low[i]:
                if displayFVG:
                    array.push(boxes, box.new(bar_index[i] - 2, high[i + 2], bar_index[i] + 1, low[i], color.new(bullCol, 10), 1, bgcolor=color.new(bullCol, 80)))

                for k in pine_range(0, binSize - 1):
                    L = array.min(topBot) + step * k + step / 2
                    if math.abs(avgBull - L) < step / 2:
                        array.set(bullGaps, k, array.get(bullGaps, k) + 1)
                        array.set(bullVol, k, array.get(bullVol, k) + volume[i + 1])

            if low[i + 2] > high[i]:
                if displayFVG:
                    array.push(boxes, box.new(bar_index[i] - 2, low[i + 2], bar_index[i] + 1, high[i], color.new(bearCol, 10), 1, bgcolor=color.new(bearCol, 80)))

                for k in pine_range(0, binSize - 1):
                    L = array.min(topBot) + step * k + step / 2
                    if math.abs(avgBear - L) < step / 2:
                        array.set(bearGaps, k, array.get(bearGaps, k) + 1)
                        array.set(bearVol, k, array.get(bearVol, k) + volume[i + 1])

        max_: float = 0.0
        for k in pine_range(0, binSize - 1):
            delta = array.get(bullVol, k) - array.get(bearVol, k)
            max_ = math.max(math.abs(delta), max_)

        for k in pine_range(0, binSize - 1):
            L = array.min(topBot) + step * k
            H = L + step
            bullFVG_w = cast_int(array.get(bullGaps, k) / math.max(1, array.max(bullGaps)) * 25)
            bearFVG_w = cast_int(array.get(bearGaps, k) / math.max(1, array.max(bearGaps)) * 25)

            max_act = array.max(bullGaps) + array.max(bearGaps)
            tot = (array.get(bullGaps, k) + array.get(bearGaps, k)) / math.max(1, max_act) * 100
            delta = array.get(bullVol, k) - array.get(bearVol, k)

            if array.get(bullGaps, k) != 0 or array.get(bearGaps, k) != 0:
                if heatMap:
                    array.push(boxes, box.new(bar_index - period, H, bar_index + 50 + offset, L, bgcolor=color.from_gradient(tot, 0, 100, colorNA, color.new(chart.fg_color, 50)), border_color=colorNA))

                array.push(boxes, box.new(bar_index + 50 + offset, H, bar_index + 50 + offset - bullFVG_w, L, bgcolor=bullCol, border_color=chart.bg_color, text='▲' + string.tostring(array.get(bullGaps, k)) if Displayqty else ''))
                array.push(boxes, box.new(bar_index + 50 + offset - bullFVG_w, H, bar_index + 50 + offset - bullFVG_w - bearFVG_w, L, bgcolor=bearCol, border_color=chart.bg_color, text='▼' + string.tostring(array.get(bearGaps, k)) if Displayqty else ''))

                if displayPer:
                    array.push(boxes, box.new(bar_index + 50 + offset, H, bar_index + 60 + offset, L, colorNA, 0, bgcolor=colorNA, text=string.tostring(tot, format.percent) + ' |', text_halign=text.align_left, text_color=bullCol if delta > 0 else bearCol))

                if DisplayDelta:
                    array.push(boxes, box.new(bar_index + (60 if displayPer else 50) + offset, H, bar_index + (75 if displayPer else 60) + offset, L, colorNA, 0, bgcolor=colorNA, text='Δ ' + string.tostring(delta, format.volume), text_halign=text.align_left, text_color=bullCol if delta > 0 else bearCol))

        array.push(boxes, box.new(bar_index - period, array.max(topBot), bar_index + 50 + offset, array.min(topBot), colorNA, 0, bgcolor=bgColor))

        line.delete(inline_series(line.new(bar_index + 50 + offset, array.max(topBot), bar_index + 50 + offset, array.min(topBot), color=chart.fg_color), 1))

    length: Persistent[int] = 2

    if bar_index == last_bar_index - period:
        length = 2

    length += 1

    def pine_ema(src, length):
        alpha = 2 / (length + 1)
        sum: Series[float] = 0.0
        sum = src if na(sum[1]) else alpha * src + (1 - alpha) * nz(sum[1])
        return sum

    def pine_rma(src, length):
        alpha = 1 / length
        sum: Series[float] = 0.0
        sum = ta.sma(src, length) if na(sum[1]) else alpha * src + (1 - alpha) * nz(sum[1])
        return sum

    def ma(source, length, MAtype):
        __block_result__ = na
        __switch__ = MAtype
        if __switch__ == "SMA":
            __block_result__ = ta.sma(source, length)
        elif __switch__ == "EMA":
            __block_result__ = pine_ema(source, length)
        elif __switch__ == "SMMA (RMA)":
            __block_result__ = pine_rma(source, length)
        elif __switch__ == "WMA":
            __block_result__ = ta.wma(source, length)
        elif __switch__ == "VWMA":
            __block_result__ = ta.vwma(source, length)
        return __block_result__

    ma__global__ = ma(src, length if autoLength else maLengthInput, maTypeInput)
    plot(ma__global__, color=color.yellow, title='MA', show_last=period, style=plot.style_linebr)

    if barstate.islast and maTypeInput != 'None':
        label.delete(inline_series(label.new(bar_index, ma__global__, maTypeInput + ': ' + string.tostring(length if autoLength else maLengthInput), style=label.style_label_left, color=colorNA, textcolor=color.yellow), 1))


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)