# free signals: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore import pine_range
from pynecore.core.pine_cast import cast_int
from pynecore.core.pine_method import method_call
from pynecore.lib import (
    array, bar_index, barstate, box, color, format, high, hl2, input, label,
    line, low, math, script, size, string, syminfo, volume
)
from pynecore.types import Box, Color, Label, Line, Persistent

grp_main: str = "Clustering Settings"
grp_vp: str = "Volume Profile Settings"


@script.indicator("Clusters Volume Profile [LuxAlgo]", "LuxAlgo - Clusters Volume Profile", overlay=True, max_boxes_count=500, max_labels_count=500, max_lines_count=500)
def main(
    lookback=input.int(200, "Lookback Period", minval=10, group=grp_main, tooltip="Number of recent bars to cluster and analyze."),
    kInput=input.int(5, "Number of Clusters", minval=2, maxval=10, group=grp_main, tooltip="How many distinct price groups (clusters) to detect."),
    iters=input.int(50, "K-Means Iterations", minval=5, maxval=50, group=grp_main),
    rowsInput=input.int(20, "Rows per Cluster VP", minval=2, group=grp_vp, tooltip="Number of histogram bins for each individual cluster's volume profile."),
    vpWidth=input.int(40, "Max VP Width (Bars)", minval=5, group=grp_vp),
    vpOffset=input.int(10, "VP Offset", group=grp_vp),
    showDots=input.bool(True, "Highlight Price Dots", group=grp_vp, tooltip="Limited by TradingView's label counts. Volume labels take priority."),
    dotSizeInput=input.string(size.small, "Dot Size", options=(size.tiny, size.small, size.normal, size.large, size.huge), group=grp_vp)
):
    PALETTE: Persistent[list[Color]] = array.from_items(color.new('#2196F3'), color.new('#F44336'), color.new('#4CAF50'), color.new('#FF9800'), color.new('#9C27B0'), color.new('#00BCD4'), color.new('#FFEB3B'), color.new('#E91E63'), color.new('#795548'), color.new('#607D8B'))


    def f_kmeans(n: int, k: int, iterations: int):
        prices: list[float] = array.new_float(0)
        volumes: list[float] = array.new_float(0)
        minP: float = 10000000000.0
        maxP = -10000000000.0

        for i in pine_range(0, n - 1):
            p: float = hl2[i]
            v = volume[i]
            array.push(prices, p)
            array.push(volumes, v)
            minP = math.min(minP, p)
            maxP = math.max(maxP, p)

        centroids: list[float] = array.new_float(k)
        step: float = (maxP - minP) / (k + 1)
        for i in pine_range(0, k - 1):
            array.set(centroids, i, minP + (i + 1) * step)

        assignments: list[int] = array.new_int(n)
        for iter in pine_range(1, iterations):
            for i in pine_range(0, n - 1):
                p: float = array.get(prices, i)
                best_k: int = 0
                min_dist: float = 10000000000.0
                for j in pine_range(0, k - 1):
                    dist: float = math.abs(p - array.get(centroids, j))
                    if dist < min_dist:
                        min_dist = dist
                        best_k = j
                array.set(assignments, i, best_k)

            sum_pv: list[float] = array.new_float(k, 0.0)
            sum_v: list[float] = array.new_float(k, 0.0)
            for i in pine_range(0, n - 1):
                cluster: int = array.get(assignments, i)
                array.set(sum_pv, cluster, array.get(sum_pv, cluster) + array.get(prices, i) * array.get(volumes, i))
                array.set(sum_v, cluster, array.get(sum_v, cluster) + array.get(volumes, i))
            for j in pine_range(0, k - 1):
                if array.get(sum_v, j) > 0:
                    array.set(centroids, j, array.get(sum_pv, j) / array.get(sum_v, j))

        return (assignments, centroids)

    allBoxes: Persistent[list[Box]] = array.new_box()
    allLabels: Persistent[list[Label]] = array.new_label()
    allLines: Persistent[list[Line]] = array.new_line()

    if barstate.islast:
        assignments, centroids = f_kmeans(lookback, kInput, iters)

        if array.size(allBoxes) > 0:
            for b in allBoxes:
                box.delete(b)
            array.clear(allBoxes)
        if array.size(allLabels) > 0:
            for l in allLabels:
                label.delete(l)
            array.clear(allLabels)
        if array.size(allLines) > 0:
            for ln in allLines:
                line.delete(ln)
            array.clear(allLines)

        calcStart: int = bar_index - lookback + 1
        vpStartX: int = bar_index + vpOffset

        reservedForMetrics: int = kInput * 2
        labelsUsed: int = 0

        for c_id in pine_range(0, kInput - 1):
            clusterColor: Color = array.get(PALETTE, c_id % array.size(PALETTE))

            c_prices: list[float] = array.new_float(0)
            c_vols: list[float] = array.new_float(0)
            c_highs: list[float] = array.new_float(0)
            c_lows: list[float] = array.new_float(0)

            c_min: float = 10000000000.0
            c_max = -10000000000.0
            c_total_vol: float = 0.0

            for i in pine_range(0, lookback - 1):
                if method_call('get', assignments, i) == c_id:
                    p: float = hl2[i]
                    v = volume[i]
                    h = high[i]
                    l = low[i]
                    array.push(c_prices, p)
                    array.push(c_vols, v)
                    array.push(c_highs, h)
                    array.push(c_lows, l)
                    c_min = math.min(c_min, l)
                    c_max = math.max(c_max, h)
                    c_total_vol += v

                    if showDots and labelsUsed < 500 - reservedForMetrics:
                        array.push(allLabels, label.new(bar_index - i, p, '•', color=color.new('#00000000'), textcolor=clusterColor, style=label.style_label_center, size=dotSizeInput))
                        labelsUsed += 1

            if array.size(c_prices) > 0:
                binVols: list[float] = array.new_float(rowsInput, 0.0)
                binSize: float = (c_max - c_min) / rowsInput
                if binSize == 0:
                    binSize = syminfo.mintick

                for i in pine_range(0, array.size(c_prices) - 1):
                    b_h: float = array.get(c_highs, i)
                    b_l = array.get(c_lows, i)
                    b_v = array.get(c_vols, i)
                    wickRange: float = math.max(b_h - b_l, syminfo.mintick)
                    for b_idx in pine_range(0, rowsInput - 1):
                        binB: float = c_min + b_idx * binSize
                        binT: float = binB + binSize
                        intersectL: float = math.max(b_l, binB)
                        intersectH: float = math.min(b_h, binT)
                        if intersectH > intersectL:
                            array.set(binVols, b_idx, array.get(binVols, b_idx) + b_v * (intersectH - intersectL) / wickRange)

                maxBinVol: float = array.max(binVols)
                pocBinIdx: int = array.indexof(binVols, maxBinVol)

                for b_idx in pine_range(0, rowsInput - 1):
                    if array.size(allBoxes) >= 500:
                        break
                    vol: float = array.get(binVols, b_idx)
                    if vol == 0:
                        continue
                    b_bottom: float = c_min + b_idx * binSize
                    b_top: float = b_bottom + binSize
                    b_width: int = cast_int(vol / maxBinVol * vpWidth)
                    endX: int = vpStartX + b_width
                    isPoc: bool = b_idx == pocBinIdx
                    b_color: Color = clusterColor if isPoc else color.new(clusterColor, 75)

                    array.push(allBoxes, box.new(vpStartX, b_top, endX, b_bottom, bgcolor=b_color, border_color=clusterColor if isPoc else color.new('#00000000')))

                    if isPoc:
                        pocY: float = (b_top + b_bottom) / 2
                        array.push(allLines, line.new(calcStart, pocY, vpStartX, pocY, color=clusterColor, width=1, style=line.style_dashed))

                        array.push(allLabels, label.new(calcStart, pocY, string.tostring(vol, format.volume), color=color.new('#00000000'), textcolor=clusterColor, style=label.style_label_right, size=size.small))

                        array.push(allLabels, label.new(endX, pocY, 'Total: ' + string.tostring(c_total_vol, format.volume), color=color.new('#00000000'), textcolor=clusterColor, style=label.style_label_left, size=size.small))


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)