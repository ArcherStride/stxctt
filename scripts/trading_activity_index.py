"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore.lib import close, color, input, math, na, plot, script, ta, volume
from pynecore.types import Persistent

t1: str = "Formation window (bars) for averaging dollar volume before taking the log."
t2: str = "History window (bars) used to compute rolling percentiles and bands."


@script.indicator("Trading Activity Index (Zeiierman)", overlay=False, max_bars_back=2000, precision=1)
def main(
    len_form=input.int(20, minval=2, step=1, title="Formation Window (bars)", group="", inline="", tooltip=t1),
    len_hist=input.int(252, minval=50, step=5, title="History Window (bars)", group="", inline="", tooltip=t2)
):
    na_f: Persistent[float] = na(float)

    dlrVol: float = close * volume
    dlrVolAvg: float = ta.sma(dlrVol, len_form)

    vscale: float = math.log(math.max(dlrVolAvg, 1e-10))

    p20: float = ta.percentile_linear_interpolation(vscale, len_hist, 20)
    p40: float = ta.percentile_linear_interpolation(vscale, len_hist, 40)
    p60: float = ta.percentile_linear_interpolation(vscale, len_hist, 60)
    p80: float = ta.percentile_linear_interpolation(vscale, len_hist, 80)

    vMin: float = ta.lowest(vscale, len_hist)
    vMax: float = ta.highest(vscale, len_hist)
    rank01: float = 0.5 if vMax == vMin else math.max(0.0, math.min(1.0, (vscale - vMin) / (vMax - vMin)))

    def gradientColor(_val):
        r1: float = 173.0
        g1: float = 216.0
        b1: float = 230.0
        r2: float = 255.0
        g2: float = 69.0
        b2: float = 0.0
        r = r1 + (r2 - r1) * _val
        g = g1 + (g2 - g1) * _val
        b = b1 + (b2 - b1) * _val
        return color.rgb(math.round(r), math.round(g), math.round(b))

    def blueGradient(_val):
        r1: float = 173.0
        g1: float = 216.0
        b1: float = 230.0
        r2: float = 0.0
        g2: float = 0.0
        b2: float = 255.0
        r = r1 + (r2 - r1) * _val
        g = g1 + (g2 - g1) * _val
        b = b1 + (b2 - b1) * _val
        return color.rgb(math.round(r), math.round(g), math.round(b))

    plot(vscale, title='Trading Activity', color=gradientColor(rank01), linewidth=2)

    plot(p20, title='P20', style=plot.style_line, linewidth=1, color=blueGradient(0.2))
    plot(p40, title='P40', style=plot.style_line, linewidth=1, color=blueGradient(0.4))
    plot(p60, title='P60', style=plot.style_line, linewidth=1, color=blueGradient(0.6))
    plot(p80, title='P80', style=plot.style_line, linewidth=1, color=blueGradient(0.8))


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)