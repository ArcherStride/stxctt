# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore.lib import (
    bar_index, barcolor, barstate, chart, close, color, display, extend,
    fill, high, input, line, location, low, na, open, plot, plotshape, position, script, shape,
    size, string, ta, table, text, volume, xloc
)
from pynecore.types import Color, Persistent, Series, Table


@script.indicator("DeltaPulse Wave [ChartPrime]", "DeltaPulse Osc [ChartPrime]", overlay=False, precision=2)
def main(
    waveLen=input.int(20, "Wave Lookback", minval=5, tooltip="Period for calculating the relative delta strength."),
    smoothLen=input.int(5, "Smoothing", minval=1, tooltip="Smoothing period for the final wave."),
    obThreshold=input.float(25.0, "Upper Threshold (OB)", minval=1.0, group="Levels"),
    osThreshold=input.float(-25.0, "Lower Threshold (OS)", maxval=-1.0, group="Levels"),
    minGap=input.int(5, "Min Divergence Gap", minval=2, group="Analysis", tooltip="Minimum number of bars required between two peaks or troughs to confirm a divergence."),
    showLines=input.bool(True, "Show Divergence Lines", group="Analysis"),
    bullColor=input.color(color.new('#00FFBB'), "Aggressive Buying", group="Style"),
    bearColor=input.color(color.new('#FF0055'), "Aggressive Selling", group="Style"),
    neutColor=input.color(color.new('#6B7B8F'), "Neutral Line", group="Style"),
    showDash=input.bool(True, "Show Dashboard", group="Dashboard"),
    dashPos=input.string("Top Right", "Position", options=("Top Right", "Bottom Right", "Top Left", "Bottom Left"), group="Dashboard"),
    dashSize=input.string("Small", "Size", options=("Tiny", "Small", "Normal", "Large"), group="Dashboard")
):
    buyVol: float = volume if close > open else 0.0
    sellVol: float = volume if close < open else 0.0
    smoothedBuy: float = ta.ema(buyVol, waveLen)
    smoothedSell: float = ta.ema(sellVol, waveLen)
    smoothedTot: float = ta.ema(volume if volume > 0 else 1, waveLen)

    rdsRaw: float = (smoothedBuy - smoothedSell) / (smoothedTot if smoothedTot > 0 else 1) * 100
    deltaWave: Series[float] = ta.ema(rdsRaw, smoothLen)

    isWaveHigh: bool = deltaWave < deltaWave[1] and deltaWave[1] > deltaWave[2] and (deltaWave[1] > obThreshold * 0.2)
    isWaveLow: bool = deltaWave > deltaWave[1] and deltaWave[1] < deltaWave[2] and (deltaWave[1] < osThreshold * 0.2)

    lastPH: Persistent[float] = 0.0
    lastPH_Idx: Persistent[int] = 0
    lastWH: Persistent[float] = 0.0
    lastWH_Idx: Persistent[int] = 0

    lastPL: Persistent[float] = 0.0
    lastPL_Idx: Persistent[int] = 0
    lastWL: Persistent[float] = 0.0
    lastWL_Idx: Persistent[int] = 0

    bearDiv: bool = False
    bullDiv: bool = False

    if isWaveHigh:
        if high[1] > lastPH and deltaWave[1] < lastWH and (bar_index[1] - lastPH_Idx >= minGap):
            bearDiv = True
            if showLines:
                line.new(lastPH_Idx, lastPH, bar_index[1], high[1], xloc.bar_index, extend.none, bearColor, line.style_solid, 2, force_overlay=True)
                line.new(lastWH_Idx, lastWH, bar_index[1], deltaWave[1], xloc.bar_index, extend.none, bearColor, line.style_solid, 2)

        lastPH = high[1]
        lastPH_Idx = bar_index[1]
        lastWH = deltaWave[1]
        lastWH_Idx = bar_index[1]

    if isWaveLow:
        if low[1] < lastPL and deltaWave[1] > lastWL and (bar_index[1] - lastPL_Idx >= minGap):
            bullDiv = True
            if showLines:
                line.new(lastPL_Idx, lastPL, bar_index[1], low[1], xloc.bar_index, extend.none, bullColor, line.style_solid, 2, force_overlay=True)
                line.new(lastWL_Idx, lastWL, bar_index[1], deltaWave[1], xloc.bar_index, extend.none, bullColor, line.style_solid, 2)

        lastPL = low[1]
        lastPL_Idx = bar_index[1]
        lastWL = deltaWave[1]
        lastWL_Idx = bar_index[1]

    plot(0, 'Baseline', color=color.new(neutColor, 50), style=plot.style_linebr)
    plot(obThreshold, 'OB Level', color=color.new(neutColor, 80), style=plot.style_linebr)
    plot(osThreshold, 'OS Level', color=color.new(neutColor, 80), style=plot.style_linebr)

    waveColor = bullColor if deltaWave > 0 else bearColor
    wavePlot = plot(deltaWave, 'DeltaPulse Wave', color=waveColor, linewidth=2)

    fill(wavePlot, plot(0, display=display.none, editable=False), top_value=deltaWave if deltaWave > 0 else 0, bottom_value=deltaWave if deltaWave < 0 else 0, top_color=color.new(bullColor, 40) if deltaWave > 0 else color.new(bullColor, 100), bottom_color=color.new(bearColor, 40) if deltaWave < 0 else color.new(bearColor, 100))

    plotshape(bullDiv, 'Bull Div Circle', shape.circle, location.bottom, bullColor, size=size.tiny, offset=-1)
    plotshape(bearDiv, 'Bear Div Circle', shape.circle, location.top, bearColor, size=size.tiny, offset=-1)

    plotshape(bullDiv, 'Bullish Divergence', shape.triangleup, location.belowbar, bullColor, text='Bull', textcolor=bullColor, force_overlay=True, offset=-1)
    plotshape(bearDiv, 'Bearish Divergence', shape.triangledown, location.abovebar, bearColor, text='Bear', textcolor=bearColor, force_overlay=True, offset=-1)

    barcolor(waveColor)

    dashTable: Persistent[Table] = na(Table)

    lastDivType: Persistent[str] = "None"
    lastDivCol: Persistent[Color] = chart.fg_color
    if bullDiv:
        lastDivType = "Bullish"
        lastDivCol = bullColor
    if bearDiv:
        lastDivType = "Bearish"
        lastDivCol = bearColor
    if showDash and barstate.islast:
        __block_result__ = na
        __switch_1__ = dashPos
        if __switch_1__ == "Top Right":
            __block_result__ = position.top_right
        elif __switch_1__ == "Bottom Right":
            __block_result__ = position.bottom_right
        elif __switch_1__ == "Top Left":
            __block_result__ = position.top_left
        elif __switch_1__ == "Bottom Left":
            __block_result__ = position.bottom_left
        else:
            __block_result__ = position.top_right
        pos: str = __block_result__

        __block_result_1__ = na
        __switch_1__ = dashSize
        if __switch_1__ == "Tiny":
            __block_result_1__ = size.tiny
        elif __switch_1__ == "Small":
            __block_result_1__ = size.small
        elif __switch_1__ == "Normal":
            __block_result_1__ = size.normal
        elif __switch_1__ == "Large":
            __block_result_1__ = size.large
        else:
            __block_result_1__ = size.small
        tSize: str = __block_result_1__

        dashTable = table.new(pos, 2, 4, color.new(chart.bg_color, 10), chart.fg_color, 1, chart.fg_color, 1)

        table.cell(dashTable, 0, 0, 'DeltaPulse', text_color=chart.fg_color, text_size=tSize, bgcolor=color.new(neutColor, 80))
        table.cell(dashTable, 1, 0, 'Value', text_color=chart.fg_color, text_size=tSize, bgcolor=color.new(neutColor, 80))

        table.cell(dashTable, 0, 1, 'Wave', text_color=chart.fg_color, text_halign=text.align_left, text_size=tSize)
        table.cell(dashTable, 1, 1, string.format('{0,number,#.##}', deltaWave), text_color=waveColor, text_size=tSize)

        table.cell(dashTable, 0, 2, 'Trend', text_color=chart.fg_color, text_halign=text.align_left, text_size=tSize)
        table.cell(dashTable, 1, 2, 'Bullish' if deltaWave > 0 else 'Bearish', text_color=waveColor, text_size=tSize)

        table.cell(dashTable, 0, 3, 'Last Div', text_color=chart.fg_color, text_halign=text.align_left, text_size=tSize)
        table.cell(dashTable, 1, 3, lastDivType, text_color=lastDivCol, text_size=tSize)


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)
