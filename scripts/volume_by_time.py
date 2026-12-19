# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore.core.pine_cast import cast_float
from pynecore.core.pine_method import method_call
from pynecore.core.pine_udt import udt
from pynecore.lib import (
    array, chart, close, color, display, format, hour, input, map, minute,
    na, open, plot, plotcandle, script, second, volume
)
from pynecore.types import Persistent


@udt
class vols:
    ary: list[float] = na(list)


@script.indicator("Volume by Time [LuxAlgo]", "LuxAlgo - Volume by Time", format=format.volume)
def main(
    avgType=input.string("Average", title="Analysis Type", options=("Average", "Median")),
    sz=input.int(0, title="Length (Days)", tooltip="Averaging Length\nSet Value to 0 for Max Analysis Length"),
    bidi=input.bool(False, title="Bi-Directional", tooltip="Enable Bi-Directional Display\nBearish Volume will be negative, Bullish Volume will be positive."),
    upCol=input.color(color.new('#089981'), title="Bullish Color", group="Style"),
    downCol=input.color(color.new('#F23645'), title="Bearish Color", group="Style"),
    upVolCol=input.color(color.new(color.gray, 60), title="Up Volume Color", group="Style"),
    downVolCol=input.color(color.new(color.black, 60), title="Down Volume Color", group="Style")
):
    invis = color.rgb(0, 0, 0, 100)

    data: Persistent[dict[int, vols]] = map.new()

    vol = volume
    v = vol if close > open else -vol

    hms = hour * 10000 + minute * 100 + second

    if na(map.get(data, hms)):
        map.put(data, hms, vols(array.from_items(cast_float(vol))))
    else:
        if sz != 0 and method_call('size', map.get(data, hms).ary) == sz:
            method_call('shift', map.get(data, hms).ary)
        method_call('push', map.get(data, hms).ary, v)

    raw_avg = method_call('avg', map.get(data, hms).ary) if avgType == 'Average' else method_call('median', map.get(data, hms).ary)
    avg = method_call('avg', method_call('abs', map.get(data, hms).ary)) if avgType == 'Average' else method_call('median', method_call('abs', map.get(data, hms).ary))

    avg_col = upCol if raw_avg > 0 else downCol
    vol_col = upVolCol if close > open else downVolCol
    dir_avg = avg if raw_avg > 0 else -avg

    plotcandle(0, dir_avg if bidi else avg, 0, dir_avg if bidi else avg, bordercolor=avg_col, color=invis, wickcolor=invis, title='Average Volume', display=display.pane, editable=False)
    plotcandle(0, v if bidi else vol, 0, v if bidi else vol, bordercolor=vol_col, color=vol_col, wickcolor=invis, title='Volume', display=display.pane, editable=False)

    plot(vol, style=plot.style_columns, color=vol_col, title='Volume', display=display.status_line, editable=False)
    plot(avg, style=plot.style_columns, color=avg_col, title='Average Volume', display=display.status_line, editable=False)

    plot(method_call('size', map.get(data, hms).ary), display=display.status_line, color=chart.fg_color, format=format.volume, title='Avg Length Readout')


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)