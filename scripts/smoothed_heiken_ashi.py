# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore.lib import (
    alertcondition, close, color, high, input, low, math, na, open,
    plotcandle, script, ta
)
from pynecore.types import PersistentSeries, Series


@script.indicator(title="Smoothed Heiken Ashi Candles", shorttitle="Smoothed HA Candles", overlay=True)
def main(
    len=input.int(10, title="EMA Length 1"),
    len2=input.int(10, title="EMA Length 2")
):
    o = ta.ema(open, len)
    c = ta.ema(close, len)
    h = ta.ema(high, len)
    l = ta.ema(low, len)

    haclose: Series = (o + h + l + c) / 4

    haopen: PersistentSeries[float] = na(float)
    haopen = (o + c) / 2 if na(haopen[1]) else (haopen[1] + haclose[1]) / 2

    hahigh = math.max(h, math.max(haopen, haclose))
    halow = math.min(l, math.min(haopen, haclose))

    o2 = ta.ema(haopen, len2)
    c2 = ta.ema(haclose, len2)
    h2 = ta.ema(hahigh, len2)
    l2 = ta.ema(halow, len2)

    bullish: Series = c2 > o2
    bearish: Series = c2 < o2

    col = color.lime if bullish else color.red

    plotcandle(o2, h2, l2, c2, title='Smoothed Heiken Ashi', color=col)

    bullishSignal = bullish and (not bullish[1])
    bearishSignal = bearish and (not bearish[1])

    alertcondition(bullishSignal, title='Bullish Signal', message='Smoothed HA turned Bullish')
    alertcondition(bearishSignal, title='Bearish Signal', message='Smoothed HA turned Bearish')


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)
