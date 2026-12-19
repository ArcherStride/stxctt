# free signals: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore import pine_loop, pine_range
from pynecore.core.pine_cast import cast_int
from pynecore.core.pine_udt import udt
from pynecore.lib import (
    alertcondition, array, bar_index, barstate, bgcolor, box, close, color,
    display, fill, high, hline, input, label, line, location, low, math, na, nz, plot, plotshape,
    position, script, shape, size, string, ta, table, time, volume
)
from pynecore.types import Box, Color, Label, Line, NA, Persistent, PersistentSeries, Series, Table


@udt
class DivergencePoint:
    barIdx: int = na(int)
    price: float = na(float)
    rsiValue: float = na(float)
    isBullish: bool = na(bool)
    isHidden: bool = na(bool)
    strength: float = na(float)
    marker: Label = na(Label)
    trendLine: Line = na(Line)


@udt
class RegimeState:
    current: int = na(int)
    strength: float = na(float)
    duration: int = na(int)
    avgRSI: float = na(float)
    quantumValue: float = na(float)
    zoneBox: Box = na(Box)


@udt
class MomentumBurst:
    barIdx: int = na(int)
    strength: float = na(float)
    rsiValue: float = na(float)
    volume: float = na(float)
    burstBox: Box = na(Box)
    burstLabel: Label = na(Label)


@udt
class MomentumVortex:
    values: list[float] = na(list)
    rotation: float = na(float)
    intensity: float = na(float)
    particles: list[Label] = na(list)


@udt
class QuantumZone:
    upper: float = na(float)
    lower: float = na(float)
    strength: int = na(int)
    isActive: bool = na(bool)
    zoneBox: Box = na(Box)
    midLine: Line = na(Line)


grpRSI: str = " Configuration"
grpRegime: str = "Quantum Regime Detection"
grpDivergence: str = "Neural Divergence Detection"
grpMultiLayer: str = "Multi-Dimensional Analysis"
grpVisual: str = "Visual Effects"
grpAdvanced: str = "Advanced Settings"


@script.indicator("Quantum Momentum Analyzer [JOAT]", "QMA [JOAT]", overlay=False, max_lines_count=500, max_boxes_count=200, max_labels_count=200)
def main(
    rsiLength=input.int(14, "RSI Length", minval=2, maxval=50, group=grpRSI),
    rsiSmoothing=input.int(3, "RSI Smoothing", minval=1, maxval=10, group=grpRSI),
    obLevel=input.float(70, "Overbought Level", minval=60, maxval=90, group=grpRSI),
    osLevel=input.float(30, "Oversold Level", minval=10, maxval=40, group=grpRSI),
    useVolumeWeight=input.bool(True, "Volume-Weighted RSI", group=grpRSI),
    volWeightLength=input.int(20, "Volume Weight Length", minval=5, maxval=50, group=grpRSI),
    regimeLookback=input.int(50, "Regime Lookback", minval=20, maxval=200, group=grpRegime),
    regimeThresh=input.float(5.0, "Regime Threshold", minval=1.0, maxval=20.0, step=0.5, group=grpRegime),
    showRegimeBG=input.bool(True, "Show Regime Background", group=grpRegime),
    showQuantumZones=input.bool(True, "Show Quantum Zones", group=grpRegime),
    quantumSensitivity=input.int(3, "Quantum Sensitivity", minval=1, maxval=5, group=grpRegime),
    showDivergence=input.bool(True, "Show Divergences", group=grpDivergence),
    pivotLookback=input.int(5, "Pivot Lookback", minval=2, maxval=15, group=grpDivergence),
    maxDivBars=input.int(50, "Max Divergence Bars", minval=10, maxval=100, group=grpDivergence),
    showHiddenDiv=input.bool(True, "Show Hidden Divergences", group=grpDivergence),
    divStrengthThresh=input.float(0.5, "Divergence Strength Threshold", minval=0.1, maxval=2.0, step=0.1, group=grpDivergence),
    showMultiLayer=input.bool(True, "Show Multi-Layer RSI", group=grpMultiLayer),
    fastLength=input.int(7, "Fast RSI Length", minval=2, maxval=20, group=grpMultiLayer),
    slowLength=input.int(21, "Slow RSI Length", minval=10, maxval=50, group=grpMultiLayer),
    ultraFastLength=input.int(3, "Ultra-Fast RSI Length", minval=2, maxval=10, group=grpMultiLayer),
    showMomentumVortex=input.bool(True, "Show Momentum Vortex", group=grpMultiLayer),
    showMomentumBars=input.bool(True, "Show Momentum Histogram", group=grpVisual),
    showDashboard=input.bool(True, "Show Dashboard", group=grpVisual),
    histogramWidth=input.int(2, "Histogram Width", minval=1, maxval=5, group=grpVisual),
    showGlowEffect=input.bool(True, "Show Glow Effects", group=grpVisual),
    showPulseEffect=input.bool(True, "Show Pulse Animation", group=grpVisual),
    colorScheme=input.string("Quantum", "Color Scheme", options=("Quantum", "Neon", "Plasma", "Monochrome"), group=grpVisual),
    showMomentumBursts=input.bool(True, "Show Momentum Bursts", group=grpAdvanced),
    burstThreshold=input.float(3.0, "Burst Threshold", minval=1.0, maxval=10.0, step=0.5, group=grpAdvanced),
    showMomentumFlow=input.bool(True, "Show Momentum Flow", group=grpAdvanced),
    flowLength=input.int(10, "Flow Length", minval=5, maxval=30, group=grpAdvanced)
):
    def getSpectralColor(frequency):
        return color.from_gradient(frequency, 0, 1, color.blue, color.red)

    def getAdaptiveColor():
        trend = 1 if ta.change(close, 20) > 0 else -1
        return color.from_gradient(trend, -1, 1, color.red, color.green)

    QMA_QUANTUM_CYAN: Persistent[Color] = getSpectralColor(0.5)
    QMA_QUANTUM_PURPLE: Persistent[Color] = getSpectralColor(0.7)
    QMA_QUANTUM_GREEN: Persistent[Color] = getSpectralColor(0.4)
    QMA_QUANTUM_ORANGE: Persistent[Color] = getSpectralColor(0.6)
    QMA_QUANTUM_RED: Persistent[Color] = getSpectralColor(0.8)
    QMA_QUANTUM_PINK: Persistent[Color] = color.new('#FF1493')
    QMA_NEON_BLUE: Persistent[Color] = color.new('#1E90FF')
    QMA_DARK_MATTER: Persistent[Color] = color.new('#0A0A0F')
    QMA_NEUTRAL_GRAY: Persistent[Color] = color.new('#4A5568')
    QMA_WARNING_YELLOW: Persistent[Color] = color.new('#FFD700')

    QMA_EXTREME_BULL: Persistent[Color] = color.new('#00FFD5')
    QMA_STRONG_BULL: Persistent[Color] = color.new('#00D4A1')
    QMA_MILD_BULL: Persistent[Color] = color.new('#00B389')
    QMA_MILD_BEAR: Persistent[Color] = color.new('#E06377')
    QMA_STRONG_BEAR: Persistent[Color] = color.new('#D93D64')
    QMA_EXTREME_BEAR: Persistent[Color] = color.new('#FF2D55')

    QMA_DIVERGENCE_BULL: Persistent[Color] = color.new('#00FFEA')
    QMA_DIVERGENCE_BEAR: Persistent[Color] = color.new('#FF0080')
    QMA_HIDDEN_DIV: Persistent[Color] = color.new('#9945FF')
    QMA_MOMENTUM_BURST: Persistent[Color] = color.new('#FFFF00')

    QMA_OB_ZONE: Persistent[Color] = color.new(color.new('#FF0040'), 85)
    QMA_OS_ZONE: Persistent[Color] = color.new(color.new('#00FFCC'), 85)
    QMA_QUANTUM_ZONE: Persistent[Color] = color.new(color.new('#9945FF'), 90)
    QMA_NEUTRAL_ZONE: Persistent[Color] = color.new(color.new('#4A5568'), 90)








    rsiRaw = ta.rsi(close, rsiLength)
    rsiSmooth = ta.ema(rsiRaw, rsiSmoothing)

    volWeightedRSI = ta.sma(close * volume, volWeightLength) / ta.sma(volume, volWeightLength) if useVolumeWeight else close
    vwRsiRaw = ta.rsi(volWeightedRSI, rsiLength)
    vwRsiSmooth: Series = ta.ema(vwRsiRaw, rsiSmoothing)

    rsiFast = ta.rsi(close, fastLength)
    rsiSlow = ta.rsi(close, slowLength)
    rsiUltraFast = ta.rsi(close, ultraFastLength)
    rsiFastSmooth = ta.ema(rsiFast, rsiSmoothing)
    rsiSlowSmooth = ta.ema(rsiSlow, rsiSmoothing)
    rsiUltraSmooth = ta.ema(rsiUltraFast, rsiSmoothing)

    rsiDelta = rsiFastSmooth - rsiSlowSmooth
    rsiMomentum = ta.change(rsiSmooth, 3)
    ultraMomentum: Series = ta.change(rsiUltraSmooth, 1)

    quantumPhase = time / 100000 % (2 * math.pi)
    quantumAmplitude = math.sin(quantumPhase) * 0.5 + 0.5
    quantumRSI: Series = rsiSmooth + (vwRsiSmooth - rsiSmooth) * quantumAmplitude * quantumSensitivity / 5

    divergences: Persistent[list[DivergencePoint]] = array.new(0, NA(DivergencePoint))
    bursts: Persistent[list[MomentumBurst]] = array.new(0, NA(MomentumBurst))
    quantumZones: Persistent[list[QuantumZone]] = array.new(0, NA(QuantumZone))
    vortex: Persistent[MomentumVortex] = MomentumVortex(array.new_float(), 0, 0, array.new_label())

    regime: Persistent[RegimeState] = RegimeState(0, 0.0, 0, 50.0, 0, na)
    lastQuantumValue: Persistent[float] = na(float)
    burstCount: Persistent[int] = 0
    flowDirection: Persistent[float] = 0
    regimeSeries: PersistentSeries[int] = na(int)

    def createQuantumZone():
        if array.size(quantumZones) > 5:
            oldZone = array.shift(quantumZones)
            if not na(oldZone.zoneBox):
                box.delete(oldZone.zoneBox)
            if not na(oldZone.midLine):
                line.delete(oldZone.midLine)

        zoneStrength = math.abs(regime.current)
        zoneWidth = 20 * zoneStrength
        zoneCenter = quantumRSI

        newZone: QuantumZone = QuantumZone(zoneCenter + zoneWidth / 2, zoneCenter - zoneWidth / 2, zoneStrength, True, na, na)

        return array.push(quantumZones, newZone)

    rsiAvg = ta.sma(quantumRSI, regimeLookback)
    rsiStdDev = ta.stdev(quantumRSI, regimeLookback)
    volAvg = ta.sma(volume, regimeLookback)

    def detectQuantumRegime():
        newRegime: int = 0
        strength: float = 0.0
        qValue: float = 0.0

        deviation: float = (quantumRSI - rsiAvg) / math.max(rsiStdDev, 0.1)
        volFactor: float = volume / math.max(volAvg, 1)
        quantumFactor: float = math.sin(quantumPhase) * 0.3 + 0.7

        combinedDeviation: float = deviation * quantumFactor * (1 + (volFactor - 1) * 0.3)

        if quantumRSI > 50 + regimeThresh:
            if combinedDeviation > 1.5:
                newRegime = 3
                strength = math.min(100, combinedDeviation * 33)
                qValue = quantumAmplitude
            elif combinedDeviation > 0.5:
                newRegime = 2
                strength = math.min(100, combinedDeviation * 50)
                qValue = quantumAmplitude * 0.8
            else:
                newRegime = 1
                strength = math.min(100, combinedDeviation * 100)
                qValue = quantumAmplitude * 0.6
        elif quantumRSI < 50 - regimeThresh:
            if combinedDeviation < -1.5:
                newRegime = -3
                strength = math.min(100, math.abs(combinedDeviation) * 33)
                qValue = -quantumAmplitude
            elif combinedDeviation < -0.5:
                newRegime = -2
                strength = math.min(100, math.abs(combinedDeviation) * 50)
                qValue = -quantumAmplitude * 0.8
            else:
                newRegime = -1
                strength = math.min(100, math.abs(combinedDeviation) * 100)
                qValue = -quantumAmplitude * 0.6
        else:
            newRegime = 0
            strength = math.abs(combinedDeviation) * 20
            qValue = 0

        return (newRegime, strength, qValue)

    newRegime, regimeStrength, quantumValue = detectQuantumRegime()

    if newRegime != regime.current:
        regime.current = newRegime
        regime.duration = 0

        if showQuantumZones:
            createQuantumZone()
    else:
        regime.duration += 1

    regime.strength = regimeStrength
    regime.avgRSI = rsiAvg
    regime.quantumValue = quantumValue

    regimeSeries = regime.current

    priceHigh = ta.pivothigh(high, pivotLookback, pivotLookback)
    priceLow = ta.pivotlow(low, pivotLookback, pivotLookback)
    rsiHigh = ta.pivothigh(quantumRSI, pivotLookback, pivotLookback)
    rsiLow = ta.pivotlow(quantumRSI, pivotLookback, pivotLookback)
    vwRsiHigh = ta.pivothigh(vwRsiSmooth, pivotLookback, pivotLookback)
    vwRsiLow = ta.pivotlow(vwRsiSmooth, pivotLookback, pivotLookback)

    lastPriceHigh: Persistent[float] = na(float)
    lastPriceLow: Persistent[float] = na(float)
    lastRsiHigh: Persistent[float] = na(float)
    lastRsiLow: Persistent[float] = na(float)
    lastVwRsiHigh: Persistent[float] = na(float)
    lastVwRsiLow: Persistent[float] = na(float)
    lastPriceHighBar: Persistent[int] = na(int)
    lastPriceLowBar: Persistent[int] = na(int)

    volSma20: float = ta.sma(volume, 20)
    def calculateDivergenceStrength(priceDiff: float, rsiDiff: float, volDiff: float):
        priceStrength = math.abs(priceDiff) / close * 100
        rsiStrength = math.abs(rsiDiff)
        volStrength = volDiff / nz(volSma20, 1.0)
        return priceStrength * 0.4 + rsiStrength * 0.4 + volStrength * 0.2

    _divStrengthGlobal: float = calculateDivergenceStrength(0.0, 0.0, 0.0)

    if not na(priceHigh):
        prevPriceHigh = lastPriceHigh
        prevRsiHigh = lastRsiHigh
        prevVwRsiHigh = lastVwRsiHigh
        prevBar = lastPriceHighBar

        lastPriceHigh = priceHigh
        lastRsiHigh = quantumRSI[pivotLookback]
        lastVwRsiHigh = vwRsiSmooth[pivotLookback]
        lastPriceHighBar = bar_index - pivotLookback

        if showDivergence and (not na(prevPriceHigh)) and (not na(prevRsiHigh)):
            barDiff = bar_index - pivotLookback - prevBar
            priceDiff = priceHigh - prevPriceHigh
            rsiDiff = lastRsiHigh - prevRsiHigh
            prevBarOffset: int = math.max(0, math.min(bar_index - prevBar, 10000))
            volDiff = volume[pivotLookback] - volume[prevBarOffset]
            divStrength = calculateDivergenceStrength(priceDiff, rsiDiff, volDiff)

            if barDiff <= maxDivBars and barDiff > pivotLookback:
                if priceHigh > prevPriceHigh and lastRsiHigh < prevRsiHigh and (divStrength >= divStrengthThresh):
                    dp: DivergencePoint = DivergencePoint(bar_index - pivotLookback, priceHigh, lastRsiHigh, False, False, divStrength, na, na)
                    array.push(divergences, dp)

                if priceHigh < prevPriceHigh and lastRsiHigh > prevRsiHigh and showHiddenDiv:
                    dp: DivergencePoint = DivergencePoint(bar_index - pivotLookback, priceHigh, lastRsiHigh, False, True, divStrength, na, na)
                    array.push(divergences, dp)

    if not na(priceLow):
        prevPriceLow = lastPriceLow
        prevRsiLow = lastRsiLow
        prevVwRsiLow = lastVwRsiLow
        prevBar = lastPriceLowBar

        lastPriceLow = priceLow
        lastRsiLow = quantumRSI[pivotLookback]
        lastVwRsiLow = vwRsiSmooth[pivotLookback]
        lastPriceLowBar = bar_index - pivotLookback

        if showDivergence and (not na(prevPriceLow)) and (not na(prevRsiLow)):
            barDiff = bar_index - pivotLookback - prevBar
            priceDiff = prevPriceLow - priceLow
            rsiDiff = lastRsiLow - prevRsiLow
            prevBarOffset: int = math.max(0, math.min(bar_index - prevBar, 10000))
            volDiff = volume[pivotLookback] - volume[prevBarOffset]
            divStrength = calculateDivergenceStrength(priceDiff, rsiDiff, volDiff)

            if barDiff <= maxDivBars and barDiff > pivotLookback:
                if priceLow < prevPriceLow and lastRsiLow > prevRsiLow and (divStrength >= divStrengthThresh):
                    dp: DivergencePoint = DivergencePoint(bar_index - pivotLookback, priceLow, lastRsiLow, True, False, divStrength, na, na)
                    array.push(divergences, dp)

                if priceLow > prevPriceLow and lastRsiLow < prevRsiLow and showHiddenDiv:
                    dp: DivergencePoint = DivergencePoint(bar_index - pivotLookback, priceLow, lastRsiLow, True, True, divStrength, na, na)
                    array.push(divergences, dp)

    if array.size(divergences) > 20:
        oldDiv = array.shift(divergences)
        if not na(oldDiv.marker):
            label.delete(oldDiv.marker)
        if not na(oldDiv.trendLine):
            line.delete(oldDiv.trendLine)

    def detectMomentumBurst():
        __hist_ultraMomentum__: Series = ultraMomentum[0]
        burstStrength: float = 0.0
        isBurst: bool = False
        burstIncrement: int = 0

        momAcceleration = ultraMomentum - __hist_ultraMomentum__[1]
        volSpike = volume / nz(volSma20, 1.0)

        if math.abs(momAcceleration) > burstThreshold and volSpike > 1.5:
            burstStrength = math.abs(momAcceleration) * volSpike
            isBurst = True
            burstIncrement = 1

        return (isBurst, burstStrength, burstIncrement)

    isBurst, burstStrength, burstIncrement = detectMomentumBurst()

    if burstIncrement > 0:
        burstCount += burstIncrement

    if isBurst and showMomentumBursts:
        if array.size(bursts) > 5:
            oldBurst = array.shift(bursts)
            if not na(oldBurst.burstBox):
                box.delete(oldBurst.burstBox)
            if not na(oldBurst.burstLabel):
                label.delete(oldBurst.burstLabel)

        newBurst: MomentumBurst = MomentumBurst(bar_index, burstStrength, quantumRSI, volume, na, na)
        array.push(bursts, newBurst)

    _vortexChange: float = ta.change(quantumRSI)
    _vortexStdev: float = ta.stdev(quantumRSI, regimeLookback)
    _vortexFlowChange: float = ta.change(quantumRSI, flowLength)

    if showMomentumVortex:
        if array.size(vortex.values) >= flowLength:
            array.shift(vortex.values)
        array.push(vortex.values, quantumRSI)

        if array.size(vortex.values) > 1:
            vortex.rotation = _vortexChange
            vortex.intensity = _vortexStdev * quantumSensitivity

        flowDirection = 1 if _vortexFlowChange > 0 else -1

    def getQuantumMomentumColor(rsi: float, momentum: float, quantum: float):
        return color.from_gradient(rsi, 0, 100, getAdaptiveColor(), QMA_NEUTRAL_GRAY)

    momentumColor = getQuantumMomentumColor(quantumRSI, rsiMomentum, quantumValue)

    def getGlowColor(baseColor, intensity):
        __block_result__ = na
        if showGlowEffect:
            glowWidth = math.max(1, math.round(intensity / 20))
            glowAlpha = math.max(30, 100 - intensity)
            __block_result__ = color.new(baseColor, glowAlpha)
        else:
            __block_result__ = na
        return __block_result__

    mainPlot = plot(quantumRSI, 'Quantum RSI', color=momentumColor, linewidth=3)

    p1 = plot(rsiFastSmooth if showMultiLayer else na, 'Fast RSI', color=color.new(QMA_QUANTUM_GREEN, 60), linewidth=2)
    p2 = plot(rsiSlowSmooth if showMultiLayer else na, 'Slow RSI', color=color.new(QMA_QUANTUM_ORANGE, 60), linewidth=2)
    p3 = plot(rsiUltraSmooth if showMultiLayer else na, 'Ultra-Fast RSI', color=color.new(QMA_QUANTUM_PURPLE, 70), linewidth=1)

    fill(p1, p2, color=color.new(QMA_QUANTUM_GREEN if rsiDelta > 0 else QMA_QUANTUM_ORANGE, 85) if showMultiLayer else na)
    fill(p2, p3, color=color.new(QMA_QUANTUM_PURPLE if ultraMomentum > 0 else QMA_QUANTUM_PINK, 90) if showMultiLayer else na)

    vwPlot = plot(vwRsiSmooth if useVolumeWeight else na, 'Volume-Weighted RSI', color=color.new(QMA_WARNING_YELLOW, 50), linewidth=2, style=plot.style_line)

    quantumOb = obLevel + quantumValue * 5
    quantumOs = osLevel + quantumValue * 5

    plot(quantumOb, 'Quantum Overbought', color=color.new(QMA_QUANTUM_RED, 50), linewidth=1, style=plot.style_line)
    plot(quantumOs, 'Quantum Oversold', color=color.new(QMA_QUANTUM_CYAN, 50), linewidth=1, style=plot.style_line)
    hline(50, 'Centerline', color=color.new(color.new('#4A5568'), 0), linestyle=hline.style_solid)
    hline(60, 'Upper Mid', color=color.new(color.new('#4A5568'), 70), linestyle=hline.style_dotted)
    hline(40, 'Lower Mid', color=color.new(color.new('#4A5568'), 70), linestyle=hline.style_dotted)

    obZone = plot(quantumOb, 'OB Zone Top', color=na, display=display.none)
    obZone2 = plot(100, 'OB Zone Bottom', color=na, display=display.none)
    fill(obZone, obZone2, color=QMA_OB_ZONE)

    osZone = plot(quantumOs, 'OS Zone Top', color=na, display=display.none)
    osZone2 = plot(0, 'OS Zone Bottom', color=na, display=display.none)
    fill(osZone, osZone2, color=QMA_OS_ZONE)

    eqZone = plot(45, 'Equilibrium Top', color=na, display=display.none)
    eqZone2 = plot(55, 'Equilibrium Bottom', color=na, display=display.none)
    fill(eqZone, eqZone2, color=QMA_QUANTUM_ZONE)

    histValue = rsiDelta + quantumValue * 2 if showMomentumBars else na
    histAcceleration = ta.change(histValue, 1) if showMomentumBars else na
    histColor = color.from_gradient(histValue, -10, 10, color.from_gradient(histAcceleration, -5, 5, QMA_EXTREME_BEAR, QMA_EXTREME_BULL), color.new(QMA_NEUTRAL_GRAY, 50)) if showMomentumBars else na
    plot(histValue + 50 if showMomentumBars else na, 'Quantum Momentum', color=histColor, style=plot.style_columns, histbase=50, linewidth=histogramWidth)
    plot(ultraMomentum * 5 + 50 if showMomentumBars else na, 'Ultra Momentum', color=color.new(QMA_QUANTUM_PURPLE, 70), style=plot.style_columns, histbase=50, linewidth=1)

    __block_result_1__ = na
    __switch__ = regime.current
    if __switch__ == 3:
        __block_result_1__ = color.new(QMA_EXTREME_BULL, 92)
    elif __switch__ == 2:
        __block_result_1__ = color.new(QMA_STRONG_BULL, 94)
    elif __switch__ == 1:
        __block_result_1__ = color.new(QMA_MILD_BULL, 95)
    elif __switch__ == -1:
        __block_result_1__ = color.new(QMA_MILD_BEAR, 95)
    elif __switch__ == -2:
        __block_result_1__ = color.new(QMA_STRONG_BEAR, 94)
    elif __switch__ == -3:
        __block_result_1__ = color.new(QMA_EXTREME_BEAR, 92)
    else:
        __block_result_1__ = na
    regimeBgColor = __block_result_1__

    quantumPulseBg = color.new(QMA_NEUTRAL_GRAY if na(regimeBgColor) else regimeBgColor, 95) if showPulseEffect else na

    bgcolor(regimeBgColor if showRegimeBG else na)
    bgcolor(quantumPulseBg if showPulseEffect else na)

    bullDiv: bool = False
    bearDiv: bool = False
    hiddenBullDiv: bool = False
    hiddenBearDiv: bool = False

    if array.size(divergences) > 0:
        lastDiv: DivergencePoint = array.get(divergences, array.size(divergences) - 1)
        if lastDiv.barIdx == bar_index - pivotLookback:
            if lastDiv.isBullish and (not lastDiv.isHidden):
                bullDiv = True
            elif not lastDiv.isBullish and (not lastDiv.isHidden):
                bearDiv = True
            elif lastDiv.isBullish and lastDiv.isHidden:
                hiddenBullDiv = True
            elif not lastDiv.isBullish and lastDiv.isHidden:
                hiddenBearDiv = True

    bullDivStrong = array.get(divergences, array.size(divergences) - 1).strength > 1.0 if bullDiv and array.size(divergences) > 0 else False
    bearDivStrong = array.get(divergences, array.size(divergences) - 1).strength > 1.0 if bearDiv and array.size(divergences) > 0 else False

    plotshape(bullDiv and bullDivStrong, 'Bull Div Strong', shape.labelup, location.bottom, QMA_DIVERGENCE_BULL, text='BULL DIV', textcolor=color.white, size=size.small, offset=-pivotLookback)
    plotshape(bullDiv and (not bullDivStrong), 'Bull Div Weak', shape.triangleup, location.bottom, color.new(QMA_DIVERGENCE_BULL, 30), text='div', textcolor=color.white, size=size.tiny, offset=-pivotLookback)

    plotshape(bearDiv and bearDivStrong, 'Bear Div Strong', shape.labeldown, location.top, QMA_DIVERGENCE_BEAR, text='BEAR DIV', textcolor=color.white, size=size.small, offset=-pivotLookback)
    plotshape(bearDiv and (not bearDivStrong), 'Bear Div Weak', shape.triangledown, location.top, color.new(QMA_DIVERGENCE_BEAR, 30), text='div', textcolor=color.white, size=size.tiny, offset=-pivotLookback)

    plotshape(hiddenBullDiv, 'Hidden Bullish Div', shape.labelup, location.bottom, color.new(QMA_HIDDEN_DIV, 20), text='H-BULL', textcolor=color.white, size=size.tiny, offset=-pivotLookback)
    plotshape(hiddenBearDiv, 'Hidden Bearish Div', shape.labeldown, location.top, color.new(QMA_HIDDEN_DIV, 20), text='H-BEAR', textcolor=color.white, size=size.tiny, offset=-pivotLookback)

    if barstate.islast and showQuantumZones:
        zoneLookback: int = math.min(regime.duration, 500)
        for zone in quantumZones:
            if zone.isActive:
                zone.zoneBox = box.new(bar_index - zoneLookback, zone.lower, bar_index, zone.upper, bgcolor=color.new(QMA_QUANTUM_GREEN if zone.upper > 50 else QMA_QUANTUM_RED, 85), border_color=color.new(QMA_QUANTUM_GREEN if zone.upper > 50 else QMA_QUANTUM_RED, 30), text='')

                zone.midLine = line.new(bar_index - zoneLookback, (zone.upper + zone.lower) / 2, bar_index, (zone.upper + zone.lower) / 2, color=color.new(QMA_NEUTRAL_GRAY, 50), style=line.style_dashed)

    if showMomentumVortex and barstate.islast:
        for particle in vortex.particles:
            label.delete(particle)
        array.clear(vortex.particles)

        if vortex.intensity > 0.5:
            __loop_2__ = pine_loop(0)
            while __loop_2__.step(math.min(10, math.round(vortex.intensity * 5))):
                i = __loop_2__.value
                angle = i / 10 * 2 * math.pi + vortex.rotation
                radius = math.min(vortex.intensity * 10, 5)

                particleX: int = math.max(0, math.min(bar_index, cast_int(math.round(bar_index + math.cos(angle) * radius))))
                particleY = quantumRSI + math.sin(angle) * radius

                particle = label.new(particleX, particleY, '●', color=color.new(QMA_QUANTUM_CYAN, 70 - i * 5), size=size.tiny)
                array.push(vortex.particles, particle)

    if showDashboard:
        dashboard: Persistent[Table] = table.new(position.top_right, 3, 12, bgcolor=color.new(QMA_DARK_MATTER, 0), border_color=color.new(QMA_NEUTRAL_GRAY, 30), border_width=1, frame_color=color.new(QMA_QUANTUM_CYAN, 40), frame_width=2)

        if barstate.islast:
            __block_result_2__ = na
            __switch_2__ = regime.current
            if __switch_2__ == 3:
                __block_result_2__ = "EXTREME BULL"
            elif __switch_2__ == 2:
                __block_result_2__ = "▲ STRONG BULL"
            elif __switch_2__ == 1:
                __block_result_2__ = "△ MILD BULL"
            elif __switch_2__ == -1:
                __block_result_2__ = "▽ MILD BEAR"
            elif __switch_2__ == -2:
                __block_result_2__ = "▼ STRONG BEAR"
            elif __switch_2__ == -3:
                __block_result_2__ = "EXTREME BEAR"
            else:
                __block_result_2__ = "◆ NEUTRAL"
            regimeText = __block_result_2__

            __block_result_3__ = na
            __switch_2__ = regime.current
            if __switch_2__ == 3:
                __block_result_3__ = QMA_EXTREME_BULL
            elif __switch_2__ == 2:
                __block_result_3__ = QMA_STRONG_BULL
            elif __switch_2__ == 1:
                __block_result_3__ = QMA_MILD_BULL
            elif __switch_2__ == -1:
                __block_result_3__ = QMA_MILD_BEAR
            elif __switch_2__ == -2:
                __block_result_3__ = QMA_STRONG_BEAR
            elif __switch_2__ == -3:
                __block_result_3__ = QMA_EXTREME_BEAR
            else:
                __block_result_3__ = QMA_NEUTRAL_GRAY
            regimeCol = __block_result_3__

            momentumText = '⬆ STRONG UP' if rsiMomentum > 2 else '↑ UP' if rsiMomentum > 0 else '⬇ STRONG DOWN' if rsiMomentum < -2 else '↓ DOWN' if rsiMomentum < 0 else '— FLAT'
            momentumCol = QMA_QUANTUM_GREEN if rsiMomentum > 0 else QMA_QUANTUM_RED if rsiMomentum < 0 else QMA_NEUTRAL_GRAY

            quantumText = 'HIGH' if quantumValue > 0.3 else 'MEDIUM' if quantumValue > 0 else 'LOW' if quantumValue < -0.3 else 'NEUTRAL'
            quantumCol = QMA_QUANTUM_CYAN if quantumValue > 0 else QMA_QUANTUM_PURPLE if quantumValue < 0 else QMA_NEUTRAL_GRAY

            strengthBars: int = math.round(regime.strength / 10)
            strengthBar: str = ""
            for i in pine_range(0, 9):
                strengthBar += '█' if i < strengthBars else '░'

            rsiZone = 'OVERBOUGHT' if quantumRSI > obLevel else 'OVERSOLD' if quantumRSI < osLevel else 'BULLISH' if quantumRSI > 55 else 'BEARISH' if quantumRSI < 45 else 'NEUTRAL'
            rsiZoneCol = QMA_QUANTUM_RED if quantumRSI > obLevel else QMA_QUANTUM_CYAN if quantumRSI < osLevel else QMA_QUANTUM_GREEN if quantumRSI > 55 else QMA_QUANTUM_RED if quantumRSI < 45 else QMA_NEUTRAL_GRAY

            table.cell(dashboard, 0, 0, '  QUANTUM MOMENTUM ANALYZER  ', text_color=QMA_QUANTUM_CYAN, text_size=size.normal, bgcolor=color.new(QMA_DARK_MATTER, 0))
            table.cell(dashboard, 1, 0, '', bgcolor=color.new(QMA_DARK_MATTER, 0))
            table.cell(dashboard, 2, 0, '', bgcolor=color.new(QMA_DARK_MATTER, 0))
            table.merge_cells(dashboard, 0, 0, 2, 0)

            table.cell(dashboard, 0, 1, '  QRSI  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 1, string.tostring(quantumRSI, '#.##'), text_color=momentumColor, text_size=size.normal, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 1, rsiZone, text_color=rsiZoneCol, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

            table.cell(dashboard, 0, 2, '  Regime  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 1, 2, regimeText, text_color=regimeCol, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 2, 2, string.tostring(regime.duration) + ' bars', text_color=color.new(color.new('#808080'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))

            table.cell(dashboard, 0, 3, '  Strength  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 3, string.tostring(regime.strength, '#.#') + '%', text_color=regimeCol, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 3, strengthBar, text_color=regimeCol, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

            table.cell(dashboard, 0, 4, '  Momentum  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 1, 4, momentumText, text_color=momentumCol, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 2, 4, string.tostring(rsiMomentum, '#.##'), text_color=momentumCol, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))

            table.cell(dashboard, 0, 5, '  Quantum  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 5, quantumText, text_color=quantumCol, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 5, string.tostring(quantumValue, '#.###'), text_color=quantumCol, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

            deltaCol = QMA_QUANTUM_GREEN if rsiDelta > 0 else QMA_QUANTUM_RED
            deltaArrow = '▲ ' if rsiDelta > 0 else '▼ ' if rsiDelta < 0 else '  '
            table.cell(dashboard, 0, 6, '  Delta  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 1, 6, deltaArrow + string.tostring(rsiDelta, '#.##'), text_color=deltaCol, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 2, 6, 'EXPANDING' if rsiDelta > 1 else 'CONTRACTING' if rsiDelta < -1 else 'STABLE', text_color=deltaCol, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))

            table.cell(dashboard, 0, 7, '  Fast RSI  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 7, string.tostring(rsiFastSmooth, '#.#'), text_color=color.new(QMA_QUANTUM_GREEN, 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 7, 'ABOVE SLOW' if rsiFastSmooth > rsiSlowSmooth else 'BELOW SLOW', text_color=QMA_QUANTUM_GREEN if rsiFastSmooth > rsiSlowSmooth else QMA_QUANTUM_RED, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

            table.cell(dashboard, 0, 8, '  Slow RSI  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 1, 8, string.tostring(rsiSlowSmooth, '#.#'), text_color=color.new(QMA_QUANTUM_ORANGE, 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 2, 8, 'BULLISH BIAS' if rsiSlowSmooth > 50 else 'BEARISH BIAS', text_color=QMA_QUANTUM_GREEN if rsiSlowSmooth > 50 else QMA_QUANTUM_RED, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))

            table.cell(dashboard, 0, 9, '  VW-RSI  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 9, string.tostring(vwRsiSmooth, '#.#'), text_color=QMA_WARNING_YELLOW, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 9, 'PREMIUM' if vwRsiSmooth > quantumRSI else 'DISCOUNT', text_color=QMA_QUANTUM_GREEN if vwRsiSmooth > quantumRSI else QMA_QUANTUM_RED, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

            table.cell(dashboard, 0, 10, '  Bursts  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 1, 10, string.tostring(burstCount), text_color=QMA_MOMENTUM_BURST, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))
            table.cell(dashboard, 2, 10, 'HIGH ACTIVITY' if burstCount > 5 else 'ACTIVE' if burstCount > 0 else 'QUIET', text_color=QMA_MOMENTUM_BURST if burstCount > 5 else QMA_WARNING_YELLOW if burstCount > 0 else QMA_NEUTRAL_GRAY, text_size=size.small, bgcolor=color.new(color.new('#12121F'), 0))

            table.cell(dashboard, 0, 11, '  Vortex  ', text_color=color.new(color.new('#B0B0B0'), 0), text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 1, 11, string.tostring(vortex.intensity, '#.##'), text_color=QMA_QUANTUM_CYAN if vortex.intensity > 1 else QMA_NEUTRAL_GRAY, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))
            table.cell(dashboard, 2, 11, '↑ BULLISH FLOW' if flowDirection > 0 else '↓ BEARISH FLOW' if flowDirection < 0 else '— NEUTRAL', text_color=QMA_QUANTUM_GREEN if flowDirection > 0 else QMA_QUANTUM_RED if flowDirection < 0 else QMA_NEUTRAL_GRAY, text_size=size.small, bgcolor=color.new(color.new('#1A1A2E'), 0))

    alertcondition(ta.crossover(quantumRSI, quantumOb), 'Quantum Overbought Entry', 'Quantum RSI entered overbought zone')
    alertcondition(ta.crossunder(quantumRSI, quantumOs), 'Quantum Oversold Entry', 'Quantum RSI entered oversold zone')
    alertcondition(bullDiv, 'Bullish Divergence', 'Bullish quantum divergence detected')
    alertcondition(bearDiv, 'Bearish Divergence', 'Bearish quantum divergence detected')
    alertcondition(regimeSeries != regimeSeries[1] and regimeSeries > 0, 'Bullish Regime Change', 'Momentum shifted to bullish quantum regime')
    alertcondition(regimeSeries != regimeSeries[1] and regimeSeries < 0, 'Bearish Regime Change', 'Momentum shifted to bearish quantum regime')
    alertcondition(isBurst, 'Momentum Burst', 'Quantum momentum burst detected')
    alertcondition(vortex.intensity > 1, 'Vortex Activation', 'Momentum vortex intensity threshold reached')
    alertcondition(quantumValue > 0.5, 'Quantum High State', 'Quantum amplitude entered high state')
    alertcondition(quantumValue < -0.5, 'Quantum Low State', 'Quantum amplitude entered low state')

    if showMomentumFlow and barstate.islast:
        for i in pine_range(1, flowLength):
            if bar_index - i >= 0:
                flowAlpha = (flowLength - i) / flowLength * 100
                flowColor = color.new(QMA_QUANTUM_GREEN, 100 - flowAlpha) if flowDirection > 0 else color.new(QMA_QUANTUM_RED, 100 - flowAlpha)

                flowY = quantumRSI[i]
                line.new(bar_index - i, flowY, bar_index - i + 1, quantumRSI[i - 1], color=flowColor, width=math.max(1, flowLength - i), style=line.style_solid)

    if barstate.isconfirmed and array.size(quantumZones) > 5:
        for i in pine_range(array.size(quantumZones) - 1, 0):
            zone = array.get(quantumZones, i)
            if not na(zone.zoneBox):
                box.delete(zone.zoneBox)
            if not na(zone.midLine):
                line.delete(zone.midLine)
            array.remove(quantumZones, i)
            break

    if barstate.isconfirmed and array.size(bursts) > 5:
        for i in pine_range(array.size(bursts) - 1, 0):
            burst = array.get(bursts, i)
            if not na(burst.burstBox):
                box.delete(burst.burstBox)
            if not na(burst.burstLabel):
                label.delete(burst.burstLabel)
            array.remove(bursts, i)
            break

    if barstate.isconfirmed and array.size(vortex.particles) > 20:
        for i in pine_range(array.size(vortex.particles) - 1, 0):
            if i >= 20:
                particle = array.get(vortex.particles, i)
                label.delete(particle)
                array.remove(vortex.particles, i)


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)
