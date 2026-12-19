# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore import pine_range
from pynecore.core.pine_cast import cast_int
from pynecore.core.pine_method import method_call
from pynecore.core.pine_udt import udt
from pynecore.core.series import inline_series
from pynecore.lib import (
    array, bar_index, barstate, box, chart, close, color, display, format,
    high, input, label, line, low, math, na, open, plot, polyline, script, size, string, ta, text,
    volume
)
from pynecore.types import (
    Box, Color, Label, Line, NA, Persistent, PersistentSeries, Polyline,
    Series
)
from pynecore.types.chart import ChartPoint


@udt
class SwingData:
    price: float = na(float)
    index: int = na(int)


GRP: str = "Moving Average"


@script.indicator("Swing Profile [BigBeluga]", overlay=True, max_labels_count=500, max_boxes_count=500, calc_bars_count=2000, max_bars_back=5000)
def main(
    swingLen=input.int(50, "Swing Length", minval=10),
    swingColorUp=input.color(color.lime, "▲", inline="colors"),
    swingColorDown=input.color(color.orange, "▼", inline="colors"),
    showProfile=input.bool(True, "Profile", group="Swing Volume Profile"),
    showHeatMap=input.bool(False, "HeatMap", group="Swing Volume Profile"),
    showZigZag=input.bool(True, "ZigZag", inline="Zz"),
    zigZagStyleInput=input.string("Dotted", "", options=("Dotted", "Dashed", "Solid"), inline="Zz"),
    showPOC=input.bool(True, "PoC", tooltip="", inline="Poc", group="Point of Control"),
    pocWidthInput=input.int(2, "", inline="Poc", group="Point of Control"),
    pocColor=input.color(color.red, "", inline="Poc", group="Point of Control"),
    dataSizeInput=input.string("Small", title="Data Size", options=("Tiny", "Small", "Normal", "Large", "Huge")),
    maTypeInput=input.string("None", "Type", options=("None", "SMA", "EMA", "SMMA (RMA)", "WMA", "VWMA"), group=GRP, display=display.none),
    maLengthInput=input.int(25, "Length", group=GRP, display=display.none),
    src: Series[float] = input(close, title="Source", group=GRP)
):
    transparentNA = color.new(color.black, 100)

    def getLabelSize():
        __block_result__ = na
        __switch__ = dataSizeInput
        if __switch__ == "Small":
            __block_result__ = size.small
        elif __switch__ == "Normal":
            __block_result__ = size.normal
        elif __switch__ == "Large":
            __block_result__ = size.large
        elif __switch__ == "Huge":
            __block_result__ = size.huge
        else:
            __block_result__ = size.tiny
        return __block_result__

    def getZigZagLineStyle():
        __block_result_1__ = na
        __switch__ = zigZagStyleInput
        if __switch__ == "Dotted":
            __block_result_1__ = line.style_dotted
        elif __switch__ == "Dashed":
            __block_result_1__ = line.style_dashed
        elif __switch__ == "Solid":
            __block_result_1__ = line.style_solid
        return __block_result_1__

    profilePoly: PersistentSeries[Polyline] = na(Polyline)
    dataLabel: PersistentSeries = NA(Label)
    pocLineHandle: PersistentSeries = NA(Line)
    profileBoxes: Persistent[list[Box]] = array.new_box()

    highSwing: Persistent[SwingData] = SwingData(na, na)
    lowSwing: Persistent[SwingData] = SwingData(na, na)

    isDownMove: PersistentSeries[bool] = False

    highestSwingHigh: Series = ta.highest(swingLen)
    lowestSwingLow: Series = ta.lowest(swingLen)

    if high == highestSwingHigh:
        isDownMove = True
    if low == lowestSwingLow:
        isDownMove = False

    if high[1] == highestSwingHigh[1] and high < highestSwingHigh:
        highSwing.index = bar_index[1]
        highSwing.price = high[1]

    if low[1] == lowestSwingLow[1] and low > lowestSwingLow:
        lowSwing.index = bar_index[1]
        lowSwing.price = low[1]

    priceBinSize = ta.atr(200) * 0.5

    if isDownMove != isDownMove[1]:
        polyline.delete(profilePoly)
        method_call('delete', dataLabel)
        for b in profileBoxes:
            box.delete(b)
        array.clear(profileBoxes)

        swingMainColor = swingColorDown if isDownMove else swingColorUp

        if showZigZag:
            line.new(highSwing.index, highSwing.price, lowSwing.index, lowSwing.price, color=swingMainColor, style=getZigZagLineStyle())

        swingBottom = math.min(highSwing.price, lowSwing.price)
        swingTop = math.max(highSwing.price, lowSwing.price)

        binCount = cast_int(math.abs(highSwing.price - lowSwing.price) / priceBinSize)
        binStep = math.abs(highSwing.price - lowSwing.price) / binCount

        lastSwingIndex = math.max(highSwing.index, lowSwing.index)
        prevSwingIndex = math.min(highSwing.index, lowSwing.index)

        volumeBins: list[float] = array.new_float(binCount, 0.0)
        profilePoints: list[ChartPoint] = array.new(0, NA(ChartPoint))
        buyVolumeBins: list[float] = array.new_float(binCount, 0.0)
        sellVolumeBins: list[float] = array.new_float(binCount, 0.0)

        barOffset = bar_index - lastSwingIndex

        for i in pine_range(barOffset, lastSwingIndex - prevSwingIndex + barOffset):
            candleClose = close[i]
            candleOpen = open[i]
            candleVol = volume[i]

            for k in pine_range(0, binCount - 1):
                binMidPrice = swingBottom + k * binStep + binStep / 2

                if math.abs(binMidPrice - candleClose) < binStep:
                    array.set(volumeBins, k, array.get(volumeBins, k) + candleVol)

                    if candleClose > candleOpen:
                        array.set(buyVolumeBins, k, array.get(buyVolumeBins, k) + candleVol)
                    else:
                        array.set(sellVolumeBins, k, array.get(sellVolumeBins, k) + candleVol)

        for k in pine_range(0, binCount - 1):
            binLow = swingBottom + k * binStep
            binHigh = binLow + binStep

            volumeRatio = array.get(volumeBins, k) / array.max(volumeBins)
            profileWidth = cast_int(volumeRatio * ((lastSwingIndex - prevSwingIndex) / 2))

            if volumeRatio == 1 and showPOC:
                line.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, math.avg(binLow, binHigh), lastSwingIndex, math.avg(binLow, binHigh), color=pocColor, width=pocWidthInput)

            box.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, binHigh, lastSwingIndex if showHeatMap else prevSwingIndex, binLow, transparentNA, 0, bgcolor=color.from_gradient(volumeRatio, 0, 1, color.new(swingMainColor, 90), color.new(pocColor if volumeRatio == 1 and showPOC else swingMainColor, 50)) if showProfile or showHeatMap else transparentNA, text='' if showHeatMap else string.tostring(array.max(volumeBins), format.volume) if volumeRatio == 1 else '')

            if k == 0:
                array.push(profilePoints, chart.point.from_index(prevSwingIndex, binLow))
            array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binLow))
            array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binHigh))
            if k == binCount - 1:
                array.push(profilePoints, chart.point.from_index(prevSwingIndex, binHigh))

        if showProfile:
            polyline.new(profilePoints, False, True, line_color=color.new(swingMainColor, 50) if showHeatMap else swingMainColor)

        swingArrowText = '▼' if isDownMove else '▲'

        swingTooltip = 'Total Volume: ' + string.tostring(array.sum(volumeBins), format.volume) + '\nBuy Volume: ' + string.tostring(array.sum(buyVolumeBins), format.volume) + '\nSell Volume: ' + string.tostring(array.sum(sellVolumeBins), format.volume) + '\nDelta Volume: ' + string.tostring((array.sum(buyVolumeBins) - array.sum(sellVolumeBins)) / array.sum(volumeBins) * 100, format.percent)

        label.new(prevSwingIndex, swingTop if isDownMove else swingBottom, swingArrowText, style=label.style_label_down if isDownMove else label.style_label_up, color=transparentNA, textcolor=swingMainColor, size=getLabelSize(), tooltip=swingTooltip)

    if not isDownMove:
        for b in profileBoxes:
            box.delete(b)
        array.clear(profileBoxes)

        if barstate.islast:
            swingMainColor: Color = chart.fg_color

            line.delete(inline_series(line.new(highSwing.index, highSwing.price, lowSwing.index, lowSwing.price, color=swingMainColor, style=line.style_dashed), 1))

            swingBottom = math.min(highSwing.price, lowSwing.price)
            swingTop = math.max(highSwing.price, lowSwing.price)

            binCount = cast_int(math.abs(highSwing.price - lowSwing.price) / priceBinSize)
            binStep = math.abs(highSwing.price - lowSwing.price) / binCount

            lastSwingIndex = math.max(highSwing.index, lowSwing.index)
            prevSwingIndex = math.min(highSwing.index, lowSwing.index)

            volumeBins: list[float] = array.new_float(binCount, 0.0)
            profilePoints: list[ChartPoint] = array.new(0, NA(ChartPoint))
            buyVolumeBins: list[float] = array.new_float(binCount, 0.0)
            sellVolumeBins: list[float] = array.new_float(binCount, 0.0)

            barOffset = bar_index - lastSwingIndex

            for i in pine_range(barOffset, lastSwingIndex - prevSwingIndex + barOffset):
                candleClose = close[i]
                candleOpen = open[i]
                candleVol = volume[i]

                for k in pine_range(0, binCount - 1):
                    binMidPrice = swingBottom + k * binStep + binStep / 2

                    if math.abs(binMidPrice - candleClose) < binStep:
                        array.set(volumeBins, k, array.get(volumeBins, k) + candleVol)
                        if candleClose > candleOpen:
                            array.set(buyVolumeBins, k, array.get(buyVolumeBins, k) + candleVol)
                        else:
                            array.set(sellVolumeBins, k, array.get(sellVolumeBins, k) + candleVol)

            for k in pine_range(0, binCount - 1):
                binLow = swingBottom + k * binStep
                binHigh = binLow + binStep

                volumeRatio = array.get(volumeBins, k) / array.max(volumeBins)
                profileWidth = cast_int(volumeRatio * ((lastSwingIndex - prevSwingIndex) / 2))

                if volumeRatio == 1 and showPOC:
                    pocLineHandle = line.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, math.avg(binLow, binHigh), lastSwingIndex, math.avg(binLow, binHigh), color=pocColor, width=pocWidthInput)
                    line.delete(pocLineHandle[1])

                array.push(profileBoxes, box.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, binHigh, lastSwingIndex if showHeatMap else prevSwingIndex, binLow, transparentNA, 0, bgcolor=color.from_gradient(volumeRatio, 0, 1, color.new(swingMainColor, 90), color.new(pocColor if volumeRatio == 1 and showPOC else swingMainColor, 50)) if showProfile or showHeatMap else transparentNA, text='' if showHeatMap else string.tostring(array.max(volumeBins), format.volume) if volumeRatio == 1 else ''))

                if k == 0:
                    array.push(profilePoints, chart.point.from_index(prevSwingIndex, binLow))
                array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binLow))
                array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binHigh))
                if k == binCount - 1:
                    array.push(profilePoints, chart.point.from_index(prevSwingIndex, binHigh))

            if showProfile:
                polyline.delete(profilePoly[1])
                profilePoly = polyline.new(profilePoints, False, True, line_color=color.new(swingMainColor, 50) if showHeatMap else swingMainColor)

            swingTooltip: str = "T - Total Volume\nB - Buy Volume\nS - Sell Volume\nD - Delta Volume"

            swingDataText = 'T: ' + string.tostring(array.sum(volumeBins), format.volume) + '\nB: ' + string.tostring(array.sum(buyVolumeBins), format.volume) + '\nS: ' + string.tostring(array.sum(sellVolumeBins), format.volume) + '\nD: ' + string.tostring((array.sum(buyVolumeBins) - array.sum(sellVolumeBins)) / array.sum(volumeBins) * 100, format.percent)

            dataLabel = label.new(prevSwingIndex, swingTop if not isDownMove else swingBottom, swingDataText, style=label.style_label_down if not isDownMove else label.style_label_up, color=transparentNA, textcolor=swingMainColor, size=getLabelSize(), tooltip=swingTooltip, textalign=text.align_left)

            label.delete(dataLabel[1])
    else:
        for b in profileBoxes:
            box.delete(b)
        array.clear(profileBoxes)

        if barstate.islast:
            swingMainColor: Color = chart.fg_color

            line.delete(inline_series(line.new(highSwing.index, highSwing.price, lowSwing.index, lowSwing.price, color=swingMainColor, style=line.style_dashed), 1))

            swingBottom = math.min(highSwing.price, lowSwing.price)
            swingTop = math.max(highSwing.price, lowSwing.price)

            binCount = cast_int(math.abs(highSwing.price - lowSwing.price) / priceBinSize)
            binStep = math.abs(highSwing.price - lowSwing.price) / binCount

            lastSwingIndex = math.max(highSwing.index, lowSwing.index)
            prevSwingIndex = math.min(highSwing.index, lowSwing.index)

            volumeBins: list[float] = array.new_float(binCount, 0.0)
            profilePoints: list[ChartPoint] = array.new(0, NA(ChartPoint))
            buyVolumeBins: list[float] = array.new_float(binCount, 0.0)
            sellVolumeBins: list[float] = array.new_float(binCount, 0.0)

            barOffset = bar_index - lastSwingIndex

            for i in pine_range(barOffset, lastSwingIndex - prevSwingIndex + barOffset):
                candleClose = close[i]
                candleOpen = open[i]
                candleVol = volume[i]

                for k in pine_range(0, binCount - 1):
                    binMidPrice = swingBottom + k * binStep + binStep / 2

                    if math.abs(binMidPrice - candleClose) < binStep:
                        array.set(volumeBins, k, array.get(volumeBins, k) + candleVol)
                        if candleClose > candleOpen:
                            array.set(buyVolumeBins, k, array.get(buyVolumeBins, k) + candleVol)
                        else:
                            array.set(sellVolumeBins, k, array.get(sellVolumeBins, k) + candleVol)

            for k in pine_range(0, binCount - 1):
                binLow = swingBottom + k * binStep
                binHigh = binLow + binStep

                volumeRatio = array.get(volumeBins, k) / array.max(volumeBins)
                profileWidth = cast_int(volumeRatio * ((lastSwingIndex - prevSwingIndex) / 2))

                if volumeRatio == 1 and showPOC:
                    pocLineHandle = line.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, math.avg(binLow, binHigh), lastSwingIndex, math.avg(binLow, binHigh), color=pocColor, width=pocWidthInput)
                    line.delete(pocLineHandle[1])

                array.push(profileBoxes, box.new(prevSwingIndex + profileWidth if showProfile else prevSwingIndex, binHigh, lastSwingIndex if showHeatMap else prevSwingIndex, binLow, transparentNA, 0, bgcolor=color.from_gradient(volumeRatio, 0, 1, color.new(swingMainColor, 90), color.new(pocColor if volumeRatio == 1 and showPOC else swingMainColor, 50)) if showProfile or showHeatMap else transparentNA, text='' if showHeatMap else string.tostring(array.max(volumeBins), format.volume) if volumeRatio == 1 else ''))

                if k == 0:
                    array.push(profilePoints, chart.point.from_index(prevSwingIndex, binLow))
                array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binLow))
                array.push(profilePoints, chart.point.from_index(prevSwingIndex + profileWidth, binHigh))
                if k == binCount - 1:
                    array.push(profilePoints, chart.point.from_index(prevSwingIndex, binHigh))

            if showProfile:
                polyline.delete(profilePoly[1])
                profilePoly = polyline.new(profilePoints, False, True, line_color=color.new(swingMainColor, 50) if showHeatMap else swingMainColor)

            swingTooltip: str = "T - Total Volume\nB - Buy Volume\nS - Sell Volume\nD - Delta Volume"

            swingDataText = 'T: ' + string.tostring(array.sum(volumeBins), format.volume) + '\nB: ' + string.tostring(array.sum(buyVolumeBins), format.volume) + '\nS: ' + string.tostring(array.sum(sellVolumeBins), format.volume) + '\nD: ' + string.tostring((array.sum(buyVolumeBins) - array.sum(sellVolumeBins)) / array.sum(volumeBins) * 100, format.percent)

            dataLabel = label.new(prevSwingIndex, swingTop if not isDownMove else swingBottom, swingDataText, style=label.style_label_down if not isDownMove else label.style_label_up, color=transparentNA, textcolor=swingMainColor, size=getLabelSize(), tooltip=swingTooltip, textalign=text.align_left)

            label.delete(dataLabel[1])

    def ma(source, length, MAtype):
        __block_result_2__ = na
        __switch__ = MAtype
        if __switch__ == "SMA":
            __block_result_2__ = ta.sma(source, length)
        elif __switch__ == "EMA":
            __block_result_2__ = ta.ema(source, length)
        elif __switch__ == "SMMA (RMA)":
            __block_result_2__ = ta.rma(source, length)
        elif __switch__ == "WMA":
            __block_result_2__ = ta.wma(source, length)
        elif __switch__ == "VWMA":
            __block_result_2__ = ta.vwma(source, length)
        return __block_result_2__

    plot(ma(src, maLengthInput, maTypeInput), color=color.yellow, title='MA')


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)