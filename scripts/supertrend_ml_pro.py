# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
@pyne edge

This code was compiled by PyneComp v6.0.79 — the Pine Script to Python compiler.
Run with open-source PyneCore: https://pynecore.org
Compile Pine Scripts online at PyneSys: https://pynesys.io
"""
from pynecore import pine_range
from pynecore.core.pine_cast import cast_float, cast_int
from pynecore.lib import (
    alert, bar_index, barmerge, barstate, bgcolor, chart, close, color,
    display, fill, format, high, hl2, hour, input, label, line, location, low, math, na, nz, plot,
    plotshape, position, request, script, shape, size, string, syminfo, ta, table, text, time,
    timeframe, volume, yloc
)
from pynecore.types import Color, Label, Line, Persistent, PersistentSeries, Series

GRP_MAIN: str = "⚙️ Main Settings"
GRP_ADAPT: str = "🧠 Adaptive Engine"
GRP_MTF: str = "📐 Multi-Timeframe"
GRP_ML: str = "🤖 ML Signal Filter"
GRP_FILTER: str = "🔍 Filters"
GRP_TIME: str = "🕐 Session Filter"
GRP_TPSL: str = "🎯 TP / SL"
GRP_VISUAL: str = "🎨 Visual Settings"
GRP_DASH: str = "📊 Dashboard"
GRP_ALERT: str = "🔔 Alerts"
GRP_COLORS: str = "🎨 Colors"
GRP_ADV: str = "🔧 Advanced"
GRP_W: str = "🤖 ML Weights (advanced)"


@script.indicator(title="StealthTrail SuperTrend ML Pro [WillyAlgoTrader]", shorttitle="StealthTrail Pro", overlay=True, max_labels_count=500, max_lines_count=500)
def main(
    autoTuneInput=input.bool(True, "Auto-Tune Parameters", group=GRP_MAIN),
    atrLengthInput=input.int(13, "ATR Length (manual)", minval=1, maxval=200, group=GRP_MAIN),
    baseMultInput=input.float(2.5, "Base Multiplier (manual)", minval=0.5, maxval=8.0, step=0.1, group=GRP_MAIN),
    profileLookback=input.int(100, "Profiling Lookback", minval=50, maxval=500, step=10, group=GRP_ADAPT),
    regimeSensitivity=input.float(1.0, "Regime Sensitivity", minval=0.5, maxval=2.0, step=0.1, group=GRP_ADAPT),
    showProfileInput=input.bool(True, "Show Instrument Profile", group=GRP_ADAPT),
    useMTF=input.bool(True, "Multi-Timeframe Confluence", group=GRP_MTF, tooltip="Check if the higher timeframe trend agrees."),
    mtfMode=input.string("Auto", "HTF Selection", options=("Auto", "Manual"), group=GRP_MTF),
    mtfManual=input.timeframe("240", "Manual HTF", group=GRP_MTF),
    mtfStrictness=input.string("Moderate", "MTF Strictness", options=("Loose", "Moderate", "Strict"), group=GRP_MTF),
    useMLFilter=input.bool(False, "Enable ML Signal Filter", group=GRP_ML),
    mlGateInput=input.float(21.0, "Confidence Gate", minval=10.0, maxval=90.0, step=5.0, group=GRP_ML),
    selfLearnInput=input.bool(True, "Self-Learning Gate", group=GRP_ML),
    evalHorizon=input.int(15, "Evaluation Horizon (bars)", minval=5, maxval=50, group=GRP_ML),
    showMLDebug=input.bool(False, "Show ML Score on Signals", group=GRP_ML),
    w1_momentum=input.float(0.15, "W1: Momentum (RSI)", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w2_volume=input.float(0.08, "W2: Volume Surge", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w3_trend=input.float(0.15, "W3: Trend (ER)", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w4_volatility=input.float(-0.08, "W4: Vol Shock", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w5_distance=input.float(0.1, "W5: Band Distance", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w6_macd=input.float(0.08, "W6: MACD", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w7_structure=input.float(0.08, "W7: Price Structure", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w8_regime=input.float(0.04, "W8: Regime", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w9_mtf=input.float(0.12, "W9: MTF Confluence", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w10_adx=input.float(0.1, "W10: ADX Strength", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w11_divergence=input.float(0.08, "W11: RSI Divergence", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w12_volprofile=input.float(0.06, "W12: Vol Profile Zone", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w13_session=input.float(0.04, "W13: Session Quality", minval=-1.0, maxval=1.0, step=0.01, group=GRP_W),
    w_bias=input.float(0.0, "Bias", minval=-50.0, maxval=50.0, step=1.0, group=GRP_W),
    cushionInput=input.float(0.15, "Flip Cushion ×ATR", minval=0.0, maxval=1.0, step=0.05, group=GRP_FILTER),
    cooldownInput=input.int(3, "Signal Cooldown", minval=0, maxval=20, group=GRP_FILTER),
    useMomentumInput=input.bool(True, "Momentum Filter (RSI)", group=GRP_FILTER),
    rsiLengthInput=input.int(13, "RSI Length", minval=2, maxval=50, group=GRP_FILTER),
    rsiThreshInput=input.float(45.0, "RSI Threshold", minval=30.0, maxval=60.0, step=1.0, group=GRP_FILTER),
    useVolumeInput=input.bool(False, "Volume Filter", group=GRP_FILTER),
    volMultInput=input.float(1.2, "Volume Multiplier", minval=0.5, maxval=3.0, step=0.1, group=GRP_FILTER),
    useSessionFilter=input.bool(False, "Enable Session Filter", group=GRP_TIME),
    sessionTimezone=input.string("UTC", "Timezone", options=("UTC", "America/New_York", "Europe/London", "Asia/Tokyo"), group=GRP_TIME),
    sessionKillStart=input.int(21, "Kill Zone Start (hour)", minval=0, maxval=23, group=GRP_TIME),
    sessionKillEnd=input.int(1, "Kill Zone End (hour)", minval=0, maxval=23, group=GRP_TIME),
    useTPSL=input.bool(True, "Enable TP/SL System", group=GRP_TPSL),
    slMode=input.string("Band", "Stop Loss Mode", options=("ATR", "Band", "Fixed %"), group=GRP_TPSL, tooltip="ATR: adaptive to volatility\nBand: SuperTrend band as stop (recommended)\nFixed %: percentage from entry"),
    slAtrMult=input.float(1.5, "SL ATR Multiplier", minval=0.5, maxval=5.0, step=0.1, group=GRP_TPSL, tooltip="Used when SL Mode = ATR"),
    slFixedPct=input.float(2.0, "SL Fixed %", minval=0.1, maxval=10.0, step=0.1, group=GRP_TPSL, tooltip="Used when SL Mode = Fixed %"),
    tpLevels=input.int(3, "Take Profit Levels", minval=1, maxval=3, group=GRP_TPSL),
    tp1Mult=input.float(2, "TP1 ATR Multiplier", minval=0.5, maxval=10.0, step=0.1, group=GRP_TPSL),
    tp2Mult=input.float(4, "TP2 ATR Multiplier", minval=1.0, maxval=15.0, step=0.1, group=GRP_TPSL),
    tp3Mult=input.float(6, "TP3 ATR Multiplier", minval=1.5, maxval=20.0, step=0.1, group=GRP_TPSL),
    useTrailing=input.bool(True, "Trailing Stop", group=GRP_TPSL, tooltip="After entry, trail the SL behind price"),
    trailMode=input.string("Band", "Trail Mode", options=("ATR", "Band", "ATR → Band"), group=GRP_TPSL, tooltip="ATR: trail at fixed ATR distance from price\nBand: use SuperTrend band as trailing stop (recommended)\nATR → Band: start with tight ATR stop, switch to band when it catches up"),
    trailAtrMult=input.float(1.2, "Trail ATR Multiplier", minval=0.3, maxval=5.0, step=0.1, group=GRP_TPSL, tooltip="Distance of trailing stop from price, in ATR.\nUsed in ATR and ATR → Band modes"),
    showTPSLLines=input.bool(True, "Show TP/SL Lines", group=GRP_TPSL),
    tpslLabelSize=input.string("Small", "TP/SL Label Size", options=("Tiny", "Small", "Normal"), group=GRP_TPSL, tooltip="Size of the TP/SL price labels and hit markers"),
    showRR=input.bool(False, "Show R:R on Entry", group=GRP_TPSL, tooltip="Display Risk:Reward ratio label at signal"),
    themeInput=input.string("Auto", "Theme", options=("Auto", "Dark", "Light"), group=GRP_VISUAL),
    showSignalsInput=input.bool(True, "Show Long/Short Signals", group=GRP_VISUAL),
    showFilteredInput=input.bool(False, "Show Filtered Flips", group=GRP_VISUAL),
    showMLRejected=input.bool(False, "Show ML-Rejected Signals", group=GRP_VISUAL),
    showBandInput=input.bool(True, "Show SuperTrend Band", group=GRP_VISUAL),
    showFillInput=input.bool(True, "Show Gradient Fill", group=GRP_VISUAL),
    showStrengthBgInput=input.bool(False, "Show Trend Background", group=GRP_VISUAL),
    showWatermarkInput=input.bool(True, "Show Watermark", group=GRP_VISUAL),
    showRegimeBadge=input.bool(False, "Show Regime Badge", group=GRP_VISUAL),
    showDivergence=input.bool(False, "Show Divergence Dots", group=GRP_VISUAL),
    showDashInput=input.bool(True, "Show Dashboard", group=GRP_DASH),
    dashPosStr=input.string("Top Right", "Dashboard Position", options=("Top Left", "Top Right", "Bottom Left", "Bottom Right"), group=GRP_DASH),
    dashFontSize=input.string("Small", "Dashboard Font Size", options=("Small", "Normal", "Large"), group=GRP_DASH),
    webhookInput=input.bool(False, "Webhook JSON Format", group=GRP_ALERT),
    bullColorInput=input.color(color.new('#00E676'), "Bull", inline="colors", group=GRP_COLORS),
    bearColorInput=input.color(color.new('#FF5252'), "Bear", inline="colors", group=GRP_COLORS),
    minMultInput=input.float(1.0, "Min Adaptive Mult", minval=0.3, maxval=5.0, step=0.1, group=GRP_ADV),
    maxMultInput=input.float(5.0, "Max Adaptive Mult", minval=2.0, maxval=10.0, step=0.5, group=GRP_ADV)
):
    INDICATOR_VERSION: str = "v5.1.0"

    __block_result__ = na
    __switch__ = themeInput
    if __switch__ == "Dark":
        __block_result__ = True
    elif __switch__ == "Light":
        __block_result__ = False
    else:
        __block_result__ = color.r(chart.bg_color) < 128
    isDark = __block_result__

    TEXT_COLOR = color.new('#E0E0E0') if isDark else color.new('#1A1A1A')
    TEXT_MUTED = color.new(color.new('#9E9E9E'), 0) if isDark else color.new(color.new('#757575'), 0)
    TABLE_BG = color.new(color.new('#131722'), 5) if isDark else color.new(color.new('#FFFFFF'), 5)
    TABLE_BORDER = color.new(color.new('#2A2E39'), 0) if isDark else color.new(color.new('#D0D0D0'), 0)
    TABLE_ROW_ALT = color.new(color.new('#1C2030'), 0) if isDark else color.new(color.new('#F0F4F8'), 0)
    HEADER_BG = color.new(color.new('#2962FF'), 0)
    HEADER_TEXT: Color = color.new('#FFFFFF')
    LABEL_TEXT: Color = color.new('#FFFFFF')
    WM_COLOR = color.new(color.new('#FFFFFF'), 80) if isDark else color.new(color.new('#000000'), 80)
    FILTERED_COLOR = color.new(color.new('#888888'), 30) if isDark else color.new(color.new('#999999'), 30)
    ML_REJECT_CLR = color.new(color.new('#FFD54F'), 50) if isDark else color.new(color.new('#F9A825'), 50)
    REGIME_TREND = color.new(color.new('#2196F3'), 0)
    REGIME_RANGE = color.new(color.new('#FF9800'), 0)
    REGIME_VOLAT = color.new(color.new('#E040FB'), 0)
    ML_HEADER_BG = color.new(color.new('#00BFA5'), 0)
    DIV_BULL_CLR = color.new(color.new('#00E676'), 30)
    DIV_BEAR_CLR = color.new(color.new('#FF5252'), 30)
    MEDIUM_COLOR = color.new('#FFEB3B') if isDark else color.new('#E67E00')
    TP_LINE_CLR = color.new(color.new('#00E676'), 30)
    SL_LINE_CLR = color.new(color.new('#FF5252'), 30)
    TP_HIT_CLR = color.new(color.new('#00E676'), 0)
    SL_HIT_CLR = color.new(color.new('#FF5252'), 0)
    TPSL_HEADER_BG = color.new(color.new('#FF6D00'), 0)
    ENTRY_LINE_CLR = color.new(color.new('#2196F3'), 30)

    __block_result_1__ = na
    __switch__ = dashFontSize
    if __switch__ == "Small":
        __block_result_1__ = size.small
    elif __switch__ == "Normal":
        __block_result_1__ = size.normal
    elif __switch__ == "Large":
        __block_result_1__ = size.large
    else:
        __block_result_1__ = size.normal
    dashSize = __block_result_1__

    __block_result_2__ = na
    __switch__ = dashFontSize
    if __switch__ == "Small":
        __block_result_2__ = size.normal
    elif __switch__ == "Normal":
        __block_result_2__ = size.large
    elif __switch__ == "Large":
        __block_result_2__ = size.huge
    else:
        __block_result_2__ = size.large
    dashHeaderSize = __block_result_2__

    __block_result_3__ = na
    __switch__ = tpslLabelSize
    if __switch__ == "Tiny":
        __block_result_3__ = size.tiny
    elif __switch__ == "Small":
        __block_result_3__ = size.small
    elif __switch__ == "Normal":
        __block_result_3__ = size.normal
    else:
        __block_result_3__ = size.small
    tpslSize = __block_result_3__

    def safeDiv(num: float, den: float, fallback: float = 0.0):
        return num / den if den != 0 and (not na(num)) and (not na(den)) else fallback

    def clamp(val: float, lo: float, hi: float):
        return math.max(lo, math.min(hi, val))

    def lerp(a: float, b: float, t: float):
        return a + (b - a) * clamp(t, 0.0, 1.0)

    def sigmoid100(x: float, center: float, k: float):
        return 100.0 / (1.0 + math.exp(-k * (x - center)))

    atr_5: float = ta.atr(5)
    atr_8: float = ta.atr(8)
    atr_10: float = ta.atr(10)
    atr_13: float = ta.atr(13)
    atr_16: float = ta.atr(16)
    atr_21: float = ta.atr(21)
    atr_30: float = ta.atr(30)
    atr_40: float = ta.atr(40)
    atr_50: float = ta.atr(50)

    def getAtr(len: int):
        __block_result_4__ = na
        if len <= 5:
            __block_result_4__ = atr_5
        elif len <= 8:
            __block_result_4__ = lerp(atr_5, atr_8, (len - 5) / 3.0)
        elif len <= 10:
            __block_result_4__ = lerp(atr_8, atr_10, (len - 8) / 2.0)
        elif len <= 13:
            __block_result_4__ = lerp(atr_10, atr_13, (len - 10) / 3.0)
        elif len <= 16:
            __block_result_4__ = lerp(atr_13, atr_16, (len - 13) / 3.0)
        elif len <= 21:
            __block_result_4__ = lerp(atr_16, atr_21, (len - 16) / 5.0)
        elif len <= 30:
            __block_result_4__ = lerp(atr_21, atr_30, (len - 21) / 9.0)
        elif len <= 40:
            __block_result_4__ = lerp(atr_30, atr_40, (len - 30) / 10.0)
        else:
            __block_result_4__ = lerp(atr_40, atr_50, (len - 40) / 10.0)
        return __block_result_4__

    rsi_5: float = ta.rsi(close, 5)
    rsi_7: float = ta.rsi(close, 7)
    rsi_9: float = ta.rsi(close, 9)
    rsi_11: float = ta.rsi(close, 11)
    rsi_13: float = ta.rsi(close, 13)
    rsi_16: float = ta.rsi(close, 16)
    rsi_20: float = ta.rsi(close, 20)
    rsi_25: float = ta.rsi(close, 25)
    rsi_30: float = ta.rsi(close, 30)

    def getRsi(len: int):
        __block_result_5__ = na
        if len <= 5:
            __block_result_5__ = rsi_5
        elif len <= 7:
            __block_result_5__ = lerp(rsi_5, rsi_7, (len - 5) / 2.0)
        elif len <= 9:
            __block_result_5__ = lerp(rsi_7, rsi_9, (len - 7) / 2.0)
        elif len <= 11:
            __block_result_5__ = lerp(rsi_9, rsi_11, (len - 9) / 2.0)
        elif len <= 13:
            __block_result_5__ = lerp(rsi_11, rsi_13, (len - 11) / 2.0)
        elif len <= 16:
            __block_result_5__ = lerp(rsi_13, rsi_16, (len - 13) / 3.0)
        elif len <= 20:
            __block_result_5__ = lerp(rsi_16, rsi_20, (len - 16) / 4.0)
        elif len <= 25:
            __block_result_5__ = lerp(rsi_20, rsi_25, (len - 20) / 5.0)
        else:
            __block_result_5__ = lerp(rsi_25, rsi_30, (len - 25) / 5.0)
        return __block_result_5__

    atrBase: float = nz(atr_13, nz(high - low, 0.001))
    smaAtr_20: float = ta.sma(atrBase, 20)
    smaAtr_35: float = ta.sma(atrBase, 35)
    smaAtr_50: float = ta.sma(atrBase, 50)
    smaAtr_70: float = ta.sma(atrBase, 70)
    smaAtr_100: float = ta.sma(atrBase, 100)
    smaAtr_150: float = ta.sma(atrBase, 150)
    smaAtr_200: float = ta.sma(atrBase, 200)

    def getSmaAtr(len: int):
        __block_result_6__ = na
        if len <= 20:
            __block_result_6__ = smaAtr_20
        elif len <= 35:
            __block_result_6__ = lerp(smaAtr_20, smaAtr_35, (len - 20) / 15.0)
        elif len <= 50:
            __block_result_6__ = lerp(smaAtr_35, smaAtr_50, (len - 35) / 15.0)
        elif len <= 70:
            __block_result_6__ = lerp(smaAtr_50, smaAtr_70, (len - 50) / 20.0)
        elif len <= 100:
            __block_result_6__ = lerp(smaAtr_70, smaAtr_100, (len - 70) / 30.0)
        elif len <= 150:
            __block_result_6__ = lerp(smaAtr_100, smaAtr_150, (len - 100) / 50.0)
        else:
            __block_result_6__ = lerp(smaAtr_150, smaAtr_200, (len - 150) / 50.0)
        return __block_result_6__

    priceChange: float = math.abs(close - close[profileLookback])
    totalPath: float = math.sum(math.abs(close - close[1]), profileLookback)
    efficiencyRatio: float = safeDiv(priceChange, totalPath, 0.5)
    atrProfile: float = ta.atr(profileLookback)
    normVol: float = safeDiv(atrProfile, close, 0.01) * 100.0
    atrShort: float = ta.atr(20)
    atrLongP: float = ta.atr(profileLookback)
    volCluster: float = safeDiv(atrShort, atrLongP, 1.0)

    acWindow: int = cast_int(clamp(cast_float(profileLookback), 50, 100))
    ret1: Series[float] = close / close[1] - 1.0
    ret2: Series[float] = nz(close[1] / close[2] - 1.0)
    corrSum: float = 0.0
    r1Sq: float = 0.0
    r2Sq: float = 0.0
    for i in pine_range(0, acWindow - 1):
        r1: float = nz(ret1[i])
        r2: float = nz(ret2[i])
        corrSum += r1 * r2
        r1Sq += r1 * r1
        r2Sq += r2 * r2
    autoCorr: float = safeDiv(corrSum, math.sqrt(r1Sq * r2Sq), 0.0)

    emaSmoothLen: int = cast_int(math.max(profileLookback / 3, 10))
    erSmooth: float = ta.ema(efficiencyRatio, emaSmoothLen)
    vcSmooth: float = ta.ema(volCluster, emaSmoothLen)

    trendScoreR: float = erSmooth * regimeSensitivity
    rangeScoreR: float = (1.0 - erSmooth) * (1.0 - math.abs(autoCorr)) * regimeSensitivity
    volatScoreR: float = clamp(vcSmooth - 1.0, 0.0, 2.0) * regimeSensitivity

    regime: str = "TRENDING"
    if trendScoreR >= rangeScoreR and trendScoreR >= volatScoreR:
        regime = "TRENDING"
    elif rangeScoreR >= trendScoreR and rangeScoreR >= volatScoreR:
        regime = "RANGING"
    else:
        regime = "VOLATILE"

    totalSR: float = trendScoreR + rangeScoreR + volatScoreR
    regimeConfidence: float = math.max(trendScoreR, math.max(rangeScoreR, volatScoreR)) / totalSR * 100 if totalSR > 0 else 33.0

    wT: float = trendScoreR / math.max(totalSR, 1e-10)
    wR: float = rangeScoreR / math.max(totalSR, 1e-10)
    wV: float = volatScoreR / math.max(totalSR, 1e-10)

    effectiveAtrLen: int = cast_int(clamp((wT * 10.0 + wR * 16.0 + wV * 21.0) * clamp(normVol / 1.5, 0.7, 1.8), 5, 50)) if autoTuneInput else atrLengthInput
    effectiveBaseMult: float = clamp((wT * 2.0 + wR * 3.2 + wV * 3.8) * clamp(normVol / 1.0, 0.8, 1.5), 1.2, 6.0) if autoTuneInput else baseMultInput
    effectiveCushion: float = clamp(wT * 0.05 + wR * 0.25 + wV * 0.15, 0.0, 0.5) if autoTuneInput else cushionInput
    effectiveCooldown: int = cast_int(clamp(wT * 2.0 + wR * 5.0 + wV * 3.0, 1, 10)) if autoTuneInput else cooldownInput
    effectiveRsiThresh: float = clamp(wT * 40.0 + wR * 52.0 + wV * 45.0, 35.0, 58.0) if autoTuneInput else rsiThreshInput
    effectiveRsiLen: int = cast_int(clamp(effectiveAtrLen * 0.9, 5, 30)) if autoTuneInput else rsiLengthInput
    adaptSmooth: int = cast_int(clamp(cast_float(effectiveAtrLen) * 4.0, 20, 200)) if autoTuneInput else 55

    WARMUP_BARS: int = math.max(profileLookback, 55)
    isWarmedUp: bool = bar_index >= WARMUP_BARS

    atrVal: float = nz(getAtr(effectiveAtrLen), nz(high - low, 0.001))
    atrSmaVal: float = nz(getSmaAtr(adaptSmooth), atrVal)
    volRatio: float = atrVal / atrSmaVal if atrSmaVal > 0 else 1.0
    adaptiveMult: float = math.max(minMultInput, math.min(maxMultInput, effectiveBaseMult * volRatio))

    upperBand: float = hl2 + adaptiveMult * atrVal
    lowerBand: float = hl2 - adaptiveMult * atrVal

    trendDir: Persistent[int] = 1
    stBand: PersistentSeries[float] = na(float)
    barsSinceFlip: Persistent[int] = 100
    barsSinceFlip += 1
    prevBand: float = nz(stBand[1], lowerBand if trendDir == 1 else upperBand)
    flipCushion: float = effectiveCushion * atrVal

    if trendDir == 1:
        stBand = math.max(lowerBand, prevBand)
        if close < stBand - flipCushion and barsSinceFlip >= effectiveCooldown:
            trendDir = -1
            stBand = upperBand
            barsSinceFlip = 0
    else:
        stBand = math.min(upperBand, prevBand)
        if close > stBand + flipCushion and barsSinceFlip >= effectiveCooldown:
            trendDir = 1
            stBand = lowerBand
            barsSinceFlip = 0

    confirmedTrendDir: PersistentSeries[int] = 1
    if barstate.isconfirmed:
        confirmedTrendDir = trendDir
    rawFlip: bool = barstate.isconfirmed and trendDir != nz(confirmedTrendDir[1], trendDir)

    def autoHTF():
        tf = timeframe.period
        __block_result_7__ = na
        if timeframe.isseconds:
            __block_result_7__ = "5"
        elif tf == '1' or tf == '2' or tf == '3':
            __block_result_7__ = "15"
        elif tf == '5':
            __block_result_7__ = "30"
        elif tf == '15':
            __block_result_7__ = "60"
        elif tf == '30':
            __block_result_7__ = "120"
        elif tf == '60' or tf == '120':
            __block_result_7__ = "240"
        elif tf == '240':
            __block_result_7__ = "D"
        elif tf == 'D':
            __block_result_7__ = "W"
        elif tf == 'W':
            __block_result_7__ = "M"
        else:
            __block_result_7__ = "D"
        return __block_result_7__

    htfTF: str = autoHTF() if mtfMode == 'Auto' else mtfManual
    htfEmaFast: float = request.security(syminfo.tickerid, htfTF, ta.ema(close, 20), lookahead=barmerge.lookahead_off)
    htfEmaSlow: float = request.security(syminfo.tickerid, htfTF, ta.ema(close, 50), lookahead=barmerge.lookahead_off)
    htfTrend: int = 1 if htfEmaFast > htfEmaSlow else -1
    mtfAligned: bool = not useMTF or trendDir == htfTrend
    mtfHardBlock: bool = useMTF and mtfStrictness == 'Strict' and (not mtfAligned)

    adxSmoothing: float = 14
    dmPlus: float = math.max(high - high[1], 0.0)
    dmMinus: float = math.max(low[1] - low, 0.0)
    trueRange: float = math.max(high - low, math.max(math.abs(high - close[1]), math.abs(low - close[1])))
    smoothTR: Series[float] = 0.0
    smoothDMp: Series[float] = 0.0
    smoothDMm: Series[float] = 0.0
    smoothTR = nz(smoothTR[1]) - nz(smoothTR[1]) / adxSmoothing + trueRange
    smoothDMp = nz(smoothDMp[1]) - nz(smoothDMp[1]) / adxSmoothing + (dmPlus if dmPlus > dmMinus and dmPlus > 0 else 0.0)
    smoothDMm = nz(smoothDMm[1]) - nz(smoothDMm[1]) / adxSmoothing + (dmMinus if dmMinus > dmPlus and dmMinus > 0 else 0.0)
    diPlus: float = smoothDMp / smoothTR * 100 if smoothTR > 0 else 0.0
    diMinus: float = smoothDMm / smoothTR * 100 if smoothTR > 0 else 0.0
    dx: float = math.abs(diPlus - diMinus) / (diPlus + diMinus) * 100 if diPlus + diMinus > 0 else 0.0
    adxVal: PersistentSeries[float] = 0.0
    adxVal = nz(adxVal[1]) + (dx - nz(adxVal[1])) / adxSmoothing

    rsiVal: Series[float] = nz(getRsi(effectiveRsiLen), 50.0)
    pivotLookback: int = 5
    priceLow1: float = ta.lowest(low, pivotLookback)
    priceLow2: float = ta.lowest(low[pivotLookback], pivotLookback)
    rsiLow1: float = ta.lowest(rsiVal, pivotLookback)
    rsiLow2: float = ta.lowest(rsiVal[pivotLookback], pivotLookback)
    priceHigh1: float = ta.highest(high, pivotLookback)
    priceHigh2: float = ta.highest(high[pivotLookback], pivotLookback)
    rsiHigh1: float = ta.highest(rsiVal, pivotLookback)
    rsiHigh2: float = ta.highest(rsiVal[pivotLookback], pivotLookback)
    bullDivergence: bool = priceLow1 < priceLow2 and rsiLow1 > rsiLow2 and (rsiVal < 40)
    bearDivergence: bool = priceHigh1 > priceHigh2 and rsiHigh1 < rsiHigh2 and (rsiVal > 60)

    hasVolume: bool = nz(volume, 0) > 0
    volSma20: float = ta.sma(volume, 20)
    volMax50: float = ta.highest(volume, 50)
    hvBarPrice: Persistent[float] = na(float)
    hvBarAge: Persistent[int] = 0
    hvBarAge += 1
    if hasVolume and volume == volMax50:
        hvBarPrice = hl2
        hvBarAge = 0
    if hvBarAge > 50:
        hvBarPrice = na
    distToHV: float = 999.0 if na(hvBarPrice) else math.abs(close - hvBarPrice) / math.max(atrVal, 1e-10)
    nearVolZone: bool = distToHV < 1.5

    currentHour: int = hour(time, sessionTimezone)
    isDailyOrAbove: bool = timeframe.isdwm
    sessionScore: float = 50.0
    if not isDailyOrAbove:
        if currentHour >= 13 and currentHour <= 17:
            sessionScore = 100.0
        elif currentHour >= 8 and currentHour <= 12:
            sessionScore = 80.0
        elif currentHour >= 18 and currentHour <= 20:
            sessionScore = 70.0
        elif currentHour >= 0 and currentHour <= 7:
            sessionScore = 30.0
        else:
            sessionScore = 40.0

    inKillZone: bool = False
    if useSessionFilter and (not isDailyOrAbove):
        if sessionKillStart <= sessionKillEnd:
            inKillZone = currentHour >= sessionKillStart and currentHour <= sessionKillEnd
        else:
            inKillZone = currentHour >= sessionKillStart or currentHour <= sessionKillEnd

    momentumOk: bool = not useMomentumInput or (rsiVal >= effectiveRsiThresh if trendDir == 1 else rsiVal <= 100.0 - effectiveRsiThresh)
    volumeOk: bool = not useVolumeInput or not hasVolume or volume > nz(volSma20, 0.0) * volMultInput
    sessionOk: bool = not useSessionFilter or not inKillZone
    classicFiltersOk: bool = momentumOk and volumeOk and sessionOk and (not mtfHardBlock)

    f1_momentum: float = clamp(((rsiVal - 50.0) * 2.0 if trendDir == 1 else (50.0 - rsiVal) * 2.0) + 50.0, 0.0, 100.0)
    f2_volume: float = clamp(safeDiv(volume, volSma20, 1.0) * 50.0, 0.0, 100.0) if hasVolume and nz(volSma20, 0.0) > 0 else 50.0
    f3_trend: float = erSmooth * 100.0
    f4_volatility: float = clamp((2.0 - volCluster) * 50.0, 0.0, 100.0)
    bandDist: float = safeDiv(close - nz(stBand, close), math.max(atrVal, 1e-10), 0.0) if trendDir == 1 else safeDiv(nz(stBand, close) - close, math.max(atrVal, 1e-10), 0.0)
    f5_distance: float = sigmoid100(bandDist, 0.5, 3.0)
    macdLine: float = ta.ema(close, 12) - ta.ema(close, 26)
    macdSignal: float = ta.ema(macdLine, 9)
    macdNorm: float = safeDiv(macdLine - macdSignal, math.max(atrVal, 1e-10), 0.0)
    f6_macd: float = sigmoid100(macdNorm if trendDir == 1 else -macdNorm, 0.0, 5.0)
    hh: float = ta.highest(high, 10)
    ll: float = ta.lowest(low, 10)
    hh_prev: float = ta.highest(high[10], 10)
    ll_prev: float = ta.lowest(low[10], 10)
    f7_structure: float = 20.0 + (30.0 if hh > hh_prev else 0.0) + (30.0 if ll > ll_prev else 0.0) if trendDir == 1 else 20.0 + (30.0 if ll < ll_prev else 0.0) + (30.0 if hh < hh_prev else 0.0)
    f8_regime: float = regimeConfidence
    f9_mtf: float = 50.0 if not useMTF else 100.0 if mtfAligned else 0.0
    f10_adx: float = clamp(adxVal * 2.5, 0.0, 100.0)
    f11_divergence: float = 50.0
    if trendDir == 1 and bullDivergence:
        f11_divergence = 100.0
    elif trendDir == -1 and bearDivergence:
        f11_divergence = 100.0
    elif trendDir == 1 and bearDivergence:
        f11_divergence = 10.0
    elif trendDir == -1 and bullDivergence:
        f11_divergence = 10.0
    f12_volprofile: float = 100.0 if nearVolZone else clamp((3.0 - distToHV) / 3.0 * 100.0, 0.0, 50.0)
    f13_session: float = 50.0 if isDailyOrAbove else sessionScore

    rawMLScore: float = w1_momentum * f1_momentum + w2_volume * f2_volume + w3_trend * f3_trend + w4_volatility * f4_volatility + w5_distance * f5_distance + w6_macd * f6_macd + w7_structure * f7_structure + w8_regime * f8_regime + w9_mtf * f9_mtf + w10_adx * f10_adx + w11_divergence * f11_divergence + w12_volprofile * f12_volprofile + w13_session * f13_session + w_bias

    weightSum: float = math.abs(w1_momentum) + math.abs(w2_volume) + math.abs(w3_trend) + math.abs(w4_volatility) + math.abs(w5_distance) + math.abs(w6_macd) + math.abs(w7_structure) + math.abs(w8_regime) + math.abs(w9_mtf) + math.abs(w10_adx) + math.abs(w11_divergence) + math.abs(w12_volprofile) + math.abs(w13_session)

    normalizedScore: float = rawMLScore / weightSum if weightSum > 0 else 50.0
    mlScore: float = sigmoid100(normalizedScore, 50.0, 0.08)

    adaptiveGate: Persistent[float] = mlGateInput
    totalSignals: Persistent[int] = 0
    winSignals: Persistent[int] = 0
    decayRate: float = 0.98

    pendPrice1: Persistent[float] = na(float)
    pendDir1: Persistent[int] = 0
    pendBar1: Persistent[int] = 0
    pendActive1: Persistent[bool] = False
    pendAtr1: Persistent[float] = na(float)
    pendPrice2: Persistent[float] = na(float)
    pendDir2: Persistent[int] = 0
    pendBar2: Persistent[int] = 0
    pendActive2: Persistent[bool] = False
    pendAtr2: Persistent[float] = na(float)
    pendPrice3: Persistent[float] = na(float)
    pendDir3: Persistent[int] = 0
    pendBar3: Persistent[int] = 0
    pendActive3: Persistent[bool] = False
    pendAtr3: Persistent[float] = na(float)
    pendPrice4: Persistent[float] = na(float)
    pendDir4: Persistent[int] = 0
    pendBar4: Persistent[int] = 0
    pendActive4: Persistent[bool] = False
    pendAtr4: Persistent[float] = na(float)
    pendPrice5: Persistent[float] = na(float)
    pendDir5: Persistent[int] = 0
    pendBar5: Persistent[int] = 0
    pendActive5: Persistent[bool] = False
    pendAtr5: Persistent[float] = na(float)

    def evalSignal(sigPrice: float, sigDir: int, sigBar: int, active: bool, sigAtr: float):
        matured: bool = active and bar_index - sigBar >= evalHorizon
        win: bool = False
        if matured:
            pm: float = close - sigPrice if sigDir == 1 else sigPrice - close
            win = pm > 0.5 * sigAtr
        return (matured, win)

    anyMatured: bool = False

    mat1, win1 = evalSignal(pendPrice1, pendDir1, pendBar1, pendActive1, pendAtr1)
    if mat1:
        pendActive1 = False
        anyMatured = True
    mat2, win2 = evalSignal(pendPrice2, pendDir2, pendBar2, pendActive2, pendAtr2)
    if mat2:
        pendActive2 = False
        anyMatured = True
    mat3, win3 = evalSignal(pendPrice3, pendDir3, pendBar3, pendActive3, pendAtr3)
    if mat3:
        pendActive3 = False
        anyMatured = True
    mat4, win4 = evalSignal(pendPrice4, pendDir4, pendBar4, pendActive4, pendAtr4)
    if mat4:
        pendActive4 = False
        anyMatured = True
    mat5, win5 = evalSignal(pendPrice5, pendDir5, pendBar5, pendActive5, pendAtr5)
    if mat5:
        pendActive5 = False
        anyMatured = True

    if anyMatured:
        totalSignals = cast_int(math.round(cast_float(totalSignals) * decayRate))
        winSignals = cast_int(math.round(cast_float(winSignals) * decayRate))
        newWins: int = (1 if mat1 and win1 else 0) + (1 if mat2 and win2 else 0) + (1 if mat3 and win3 else 0) + (1 if mat4 and win4 else 0) + (1 if mat5 and win5 else 0)
        newTotal: int = (1 if mat1 else 0) + (1 if mat2 else 0) + (1 if mat3 else 0) + (1 if mat4 else 0) + (1 if mat5 else 0)
        totalSignals += newTotal
        winSignals += newWins

    if selfLearnInput and totalSignals >= 8:
        wr: float = safeDiv(cast_float(winSignals), cast_float(totalSignals), 0.5)
        if wr > 0.7:
            adaptiveGate = math.max(20.0, adaptiveGate - 1.5)
        elif wr < 0.5:
            adaptiveGate = math.min(85.0, adaptiveGate + 1.5)

    effectiveGate: float = adaptiveGate if selfLearnInput else mlGateInput

    classicBuy: bool = rawFlip and trendDir == 1 and classicFiltersOk and isWarmedUp
    classicSell: bool = rawFlip and trendDir == -1 and classicFiltersOk and isWarmedUp
    mlPass: bool = not useMLFilter or mlScore >= effectiveGate

    confirmedBuy: bool = classicBuy and mlPass
    confirmedSell: bool = classicSell and mlPass
    mlRejectedBuy: bool = classicBuy and (not mlPass)
    mlRejectedSell: bool = classicSell and (not mlPass)
    filteredFlip: bool = rawFlip and (not classicFiltersOk) and isWarmedUp

    if confirmedBuy or confirmedSell:
        sp: float = close
        sd: int = trendDir
        sb: int = bar_index
        sa: float = atrVal
        if not pendActive1:
            pendPrice1 = sp
            pendDir1 = sd
            pendBar1 = sb
            pendAtr1 = sa
            pendActive1 = True
        elif not pendActive2:
            pendPrice2 = sp
            pendDir2 = sd
            pendBar2 = sb
            pendAtr2 = sa
            pendActive2 = True
        elif not pendActive3:
            pendPrice3 = sp
            pendDir3 = sd
            pendBar3 = sb
            pendAtr3 = sa
            pendActive3 = True
        elif not pendActive4:
            pendPrice4 = sp
            pendDir4 = sd
            pendBar4 = sb
            pendAtr4 = sa
            pendActive4 = True
        elif not pendActive5:
            pendPrice5 = sp
            pendDir5 = sd
            pendBar5 = sb
            pendAtr5 = sa
            pendActive5 = True

    lastSignal: Persistent[str] = "—"
    barsSinceSignal: Persistent[int] = 0
    barsSinceSignal += 1
    if confirmedBuy:
        lastSignal = "LONG"
        barsSinceSignal = 0
    if confirmedSell:
        lastSignal = "SHORT"
        barsSinceSignal = 0

    def calcStrength(price: float, band: float, atrV: float, rsiV: float, dir: int):
        dist: float = safeDiv(math.abs(price - band), math.max(nz(atrV, 1.0), 1e-10)) * 20.0
        distScore: float = math.min(dist, 50.0)
        rsiSafe: float = nz(rsiV, 50.0)
        momRaw: float = math.max(rsiSafe - 50.0, 0.0) if dir == 1 else math.max(50.0 - rsiSafe, 0.0)
        return math.round(math.min(distScore + math.min(momRaw, 50.0), 100.0))

    strengthVal: float = calcStrength(close, nz(stBand, close), atrVal, rsiVal, trendDir)
    strengthStr: str = 'Strong' if strengthVal >= 70 else 'Medium' if strengthVal >= 40 else 'Weak'
    strengthColor: Color = bullColorInput if strengthVal >= 70 else MEDIUM_COLOR if strengthVal >= 40 else bearColorInput

    posDir: PersistentSeries[int] = 0
    entryPrice: Persistent[float] = na(float)
    slPrice: PersistentSeries[float] = na(float)
    entrySL: Persistent[float] = na(float)
    tp1Price: Persistent[float] = na(float)
    tp2Price: Persistent[float] = na(float)
    tp3Price: Persistent[float] = na(float)
    tp1Hit: PersistentSeries[bool] = False
    tp2Hit: PersistentSeries[bool] = False
    tp3Hit: Persistent[bool] = False

    entryLine: Persistent[Line] = na(Line)
    slLine: Persistent[Line] = na(Line)
    tp1Line: Persistent[Line] = na(Line)
    tp2Line: Persistent[Line] = na(Line)
    tp3Line: Persistent[Line] = na(Line)
    tpslVertLine: Persistent[Line] = na(Line)

    entryLabel: Persistent[Label] = na(Label)
    slLabel: Persistent[Label] = na(Label)
    tp1Label: Persistent[Label] = na(Label)
    tp2Label: Persistent[Label] = na(Label)
    tp3Label: Persistent[Label] = na(Label)

    def calcSL(dir: int, entry: float, atr: float, band: float):
        __block_result_8__ = na
        if slMode == 'ATR':
            __block_result_8__ = entry - slAtrMult * atr if dir == 1 else entry + slAtrMult * atr
        elif slMode == 'Band':
            __block_result_8__ = band
        else:
            __block_result_8__ = entry * (1.0 - slFixedPct / 100.0) if dir == 1 else entry * (1.0 + slFixedPct / 100.0)
        return __block_result_8__

    def clearLines():
        line.delete(entryLine)
        line.delete(slLine)
        line.delete(tp1Line)
        line.delete(tp2Line)
        line.delete(tp3Line)
        line.delete(tpslVertLine)
        label.delete(entryLabel)
        label.delete(slLabel)
        label.delete(tp1Label)
        label.delete(tp2Label)
        return label.delete(tp3Label)

    exitReason: Persistent[str] = ""
    posJustClosed: bool = False

    if useTPSL and posDir != 0 and barstate.isconfirmed:
        slHit: bool = close <= slPrice if posDir == 1 else close >= slPrice

        if slHit:
            exitReason = "SL"
            posDir = 0
            posJustClosed = True
        else:
            if not tp1Hit and (high >= tp1Price if posDir == 1 else low <= tp1Price):
                tp1Hit = True
                label.delete(tp1Label)
            if tpLevels >= 2 and (not tp2Hit) and (high >= tp2Price if posDir == 1 else low <= tp2Price):
                tp2Hit = True
                label.delete(tp2Label)
            if tpLevels >= 3 and (not tp3Hit) and (high >= tp3Price if posDir == 1 else low <= tp3Price):
                tp3Hit = True
                exitReason = "TP3"
                posDir = 0
                posJustClosed = True

        if posDir != 0 and useTrailing:
            atrTrail: float = close - trailAtrMult * atrVal if posDir == 1 else close + trailAtrMult * atrVal
            bandTrail: float = nz(stBand, atrTrail)

            newTrail: float = atrTrail
            if trailMode == 'Band':
                newTrail = bandTrail
            elif trailMode == 'ATR → Band':
                if posDir == 1:
                    newTrail = math.max(atrTrail, bandTrail)
                else:
                    newTrail = math.min(atrTrail, bandTrail)

            if posDir == 1:
                slPrice = math.max(nz(slPrice, newTrail), newTrail)
            else:
                slPrice = math.min(nz(slPrice, newTrail), newTrail)

    if useTPSL and (confirmedBuy or confirmedSell):
        if posDir != 0:
            clearLines()
            posJustClosed = True
            exitReason = "REVERSE"

        newDir: int = 1 if confirmedBuy else -1
        newEntry: float = close
        newAtr: float = atrVal
        newSL: float = calcSL(newDir, newEntry, newAtr, stBand)

        posDir = newDir
        entryPrice = newEntry
        slPrice = newSL
        entrySL = newSL
        tp1Hit = False
        tp2Hit = False
        tp3Hit = False
        exitReason = ""

        tp1Price = newEntry + tp1Mult * newAtr if newDir == 1 else newEntry - tp1Mult * newAtr
        tp2Price = (newEntry + tp2Mult * newAtr if newDir == 1 else newEntry - tp2Mult * newAtr) if tpLevels >= 2 else na
        tp3Price = (newEntry + tp3Mult * newAtr if newDir == 1 else newEntry - tp3Mult * newAtr) if tpLevels >= 3 else na

        if showTPSLLines:
            clearLines()

            entryLine = line.new(bar_index, newEntry, bar_index + 1, newEntry, color=ENTRY_LINE_CLR, style=line.style_dotted, width=1)
            entryLabel = label.new(bar_index + 1, newEntry, 'Entry ' + string.tostring(newEntry, format.mintick), style=label.style_label_left, color=color.new(ENTRY_LINE_CLR, 60), textcolor=color.new('#000000'), size=tpslSize)

            slLine = line.new(bar_index, newSL, bar_index + 1, newSL, color=SL_LINE_CLR, style=line.style_solid, width=1)
            slLabel = label.new(bar_index + 1, newSL, 'TR SL ' + string.tostring(newSL, format.mintick), style=label.style_label_left, color=color.new(SL_LINE_CLR, 60), textcolor=color.new('#000000'), size=tpslSize)

            tp1Line = line.new(bar_index, tp1Price, bar_index + 1, tp1Price, color=TP_LINE_CLR, style=line.style_solid, width=1)
            tp1Label = label.new(bar_index + 1, tp1Price, 'TP1 ' + string.tostring(tp1Price, format.mintick), style=label.style_label_left, color=color.new(TP_LINE_CLR, 60), textcolor=color.new('#000000'), size=tpslSize)
            if tpLevels >= 2 and (not na(tp2Price)):
                tp2Line = line.new(bar_index, tp2Price, bar_index + 1, tp2Price, color=TP_LINE_CLR, style=line.style_solid, width=1)
                tp2Label = label.new(bar_index + 1, tp2Price, 'TP2 ' + string.tostring(tp2Price, format.mintick), style=label.style_label_left, color=color.new(TP_LINE_CLR, 60), textcolor=color.new('#000000'), size=tpslSize)
            if tpLevels >= 3 and (not na(tp3Price)):
                tp3Line = line.new(bar_index, tp3Price, bar_index + 1, tp3Price, color=TP_LINE_CLR, style=line.style_solid, width=1)
                tp3Label = label.new(bar_index + 1, tp3Price, 'TP3 ' + string.tostring(tp3Price, format.mintick), style=label.style_label_left, color=color.new(TP_LINE_CLR, 60), textcolor=color.new('#000000'), size=tpslSize)

            vertTop: float = tp3Price if tpLevels >= 3 and (not na(tp3Price)) else tp2Price if tpLevels >= 2 and (not na(tp2Price)) else tp1Price
            tpslVertLine = line.new(bar_index, newSL, bar_index, vertTop, color=ENTRY_LINE_CLR, style=line.style_solid, width=1)

    if useTPSL and posDir != 0 and showTPSLLines:
        labelX: int = bar_index + 3
        if not na(entryLine):
            line.set_xy2(entryLine, bar_index, entryPrice)
        if not na(entryLabel):
            label.set_xy(entryLabel, labelX, entryPrice)
        if not na(slLine):
            line.set_xy2(slLine, bar_index, slPrice)
            line.set_y1(slLine, slPrice)
        if not na(slLabel):
            label.set_xy(slLabel, labelX, slPrice)
            label.set_text(slLabel, 'TR SL ' + string.tostring(slPrice, format.mintick))
        if not na(tp1Line) and (not tp1Hit):
            line.set_xy2(tp1Line, bar_index, tp1Price)
        if not na(tp1Label) and (not tp1Hit):
            label.set_xy(tp1Label, labelX, tp1Price)
        if not na(tp2Line) and (not tp2Hit):
            line.set_xy2(tp2Line, bar_index, tp2Price)
        if not na(tp2Label) and (not tp2Hit):
            label.set_xy(tp2Label, labelX, tp2Price)
        if not na(tp3Line) and (not tp3Hit):
            line.set_xy2(tp3Line, bar_index, tp3Price)
        if not na(tp3Label) and (not tp3Hit):
            label.set_xy(tp3Label, labelX, tp3Price)

    if useTPSL and tp1Hit and (not tp1Hit[1]):
        label.new(bar_index - 1, tp1Price, 'TP1 ✓', style=label.style_label_right, color=TP_HIT_CLR, textcolor=LABEL_TEXT, size=tpslSize)
    if useTPSL and tp2Hit and (not tp2Hit[1]):
        label.new(bar_index - 1, tp2Price, 'TP2 ✓', style=label.style_label_right, color=TP_HIT_CLR, textcolor=LABEL_TEXT, size=tpslSize)
    if useTPSL and posJustClosed and (exitReason == 'TP3'):
        label.new(bar_index - 1, tp3Price, 'TP3 ✓', style=label.style_label_right, color=TP_HIT_CLR, textcolor=LABEL_TEXT, size=tpslSize)
    if useTPSL and posJustClosed and (exitReason == 'SL'):
        label.new(bar_index - 1, slPrice[1], 'SL ✗', style=label.style_label_right, color=SL_HIT_CLR, textcolor=LABEL_TEXT, size=tpslSize)

    if useTPSL and posDir == 0 and (posDir[1] != 0):
        clearLines()

    if useTPSL and showRR and (confirmedBuy or confirmedSell):
        risk: float = math.abs(entryPrice - entrySL)
        reward: float = math.abs(tp1Price - entryPrice)
        rr: float = reward / risk if risk > 0 else 0.0
        rrStr: str = 'R:R 1:' + string.tostring(rr, '#.#')
        rrClr: Color = bullColorInput if rr >= 2.0 else MEDIUM_COLOR if rr >= 1.0 else bearColorInput
        label.new(bar_index, low if confirmedBuy else high, rrStr, style=label.style_label_up if confirmedBuy else label.style_label_down, color=color.new(rrClr, 60), textcolor=LABEL_TEXT, size=size.tiny, yloc=yloc.belowbar if confirmedBuy else yloc.abovebar)

    bandColor: Color = bullColorInput if trendDir == 1 else bearColorInput

    plot(stBand if showBandInput else na, 'Band', color=bandColor, linewidth=2, style=plot.style_linebr)
    plot(stBand if confirmedBuy or confirmedSell else na, 'Switch', color=bandColor, style=plot.style_circles, linewidth=4, join=False)
    plot(stBand if showFilteredInput and filteredFlip else na, 'Filtered', color=FILTERED_COLOR, style=plot.style_circles, linewidth=3, join=False)

    closePlot = plot(close, 'Close', color=na, display=display.none)
    bandPlot = plot(stBand if showFillInput else na, 'BandFill', color=na, display=display.none)
    fill(bandPlot, closePlot, math.max(close, nz(stBand, close)), math.min(close, nz(stBand, close)), color.new(bullColorInput, 60) if trendDir == 1 else color.new(bearColorInput, 100), color.new(bullColorInput, 100) if trendDir == 1 else color.new(bearColorInput, 60), title='Fill', display=display.all if showFillInput else display.none)

    bgcolor(color.new(bandColor, 92) if showStrengthBgInput else na, title='TrendBg')

    plotshape(low if showSignalsInput and confirmedBuy else na, 'Long', style=shape.labelup, location=location.belowbar, color=bullColorInput, textcolor=LABEL_TEXT, text='Long', size=size.small)
    plotshape(high if showSignalsInput and confirmedSell else na, 'Short', style=shape.labeldown, location=location.abovebar, color=bearColorInput, textcolor=LABEL_TEXT, text='Short', size=size.small)

    if showMLDebug and confirmedBuy:
        label.new(bar_index, low, string.tostring(mlScore, '#.0'), style=label.style_label_up, color=color.new(bullColorInput, 60), textcolor=LABEL_TEXT, size=size.tiny, yloc=yloc.belowbar)
    if showMLDebug and confirmedSell:
        label.new(bar_index, high, string.tostring(mlScore, '#.0'), style=label.style_label_down, color=color.new(bearColorInput, 60), textcolor=LABEL_TEXT, size=size.tiny, yloc=yloc.abovebar)

    plotshape(low if showMLRejected and mlRejectedBuy else na, 'MLRejBuy', style=shape.triangleup, location=location.belowbar, color=ML_REJECT_CLR, size=size.tiny)
    plotshape(high if showMLRejected and mlRejectedSell else na, 'MLRejSell', style=shape.triangledown, location=location.abovebar, color=ML_REJECT_CLR, size=size.tiny)

    plotshape(low if showDivergence and bullDivergence else na, 'BullDiv', style=shape.circle, location=location.belowbar, color=DIV_BULL_CLR, size=size.tiny)
    plotshape(high if showDivergence and bearDivergence else na, 'BearDiv', style=shape.circle, location=location.abovebar, color=DIV_BEAR_CLR, size=size.tiny)

    regimeBadgeLabel: Persistent[Label] = na(Label)
    if barstate.islast and showRegimeBadge and autoTuneInput:
        regimeColor: Color = REGIME_TREND if regime == 'TRENDING' else REGIME_RANGE if regime == 'RANGING' else REGIME_VOLAT
        rEmoji: str = '📈' if regime == 'TRENDING' else '📊' if regime == 'RANGING' else '⚡'
        if na(regimeBadgeLabel):
            regimeBadgeLabel = label.new(bar_index + 3, stBand, rEmoji + ' ' + regime, style=label.style_label_left, color=color.new(regimeColor, 70), textcolor=regimeColor, size=size.small)
        else:
            label.set_xy(regimeBadgeLabel, bar_index + 3, stBand)
            label.set_text(regimeBadgeLabel, rEmoji + ' ' + regime)
            label.set_color(regimeBadgeLabel, color.new(regimeColor, 70))
            label.set_textcolor(regimeBadgeLabel, regimeColor)

    __block_result_9__ = na
    __switch__ = dashPosStr
    if __switch__ == "Top Left":
        __block_result_9__ = position.top_left
    elif __switch__ == "Top Right":
        __block_result_9__ = position.top_right
    elif __switch__ == "Bottom Left":
        __block_result_9__ = position.bottom_left
    elif __switch__ == "Bottom Right":
        __block_result_9__ = position.bottom_right
    else:
        __block_result_9__ = position.top_right
    dashPos = __block_result_9__

    if showDashInput and barstate.islast:
        dashTable: Persistent = table.new(dashPos, 2, 25, TABLE_BG, TABLE_BORDER, 1, TABLE_BORDER, 1)
        row: int = 0

        table.cell(dashTable, 0, row, 'StealthTrail ML Pro', text_color=HEADER_TEXT, bgcolor=HEADER_BG, text_size=dashHeaderSize, text_halign=text.align_center)
        table.merge_cells(dashTable, 0, row, 1, row)
        row += 1

        table.cell(dashTable, 0, row, 'Trend', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        table.cell(dashTable, 1, row, 'Bullish' if trendDir == 1 else 'Bearish', text_color=bullColorInput if trendDir == 1 else bearColorInput, text_size=dashSize, bgcolor=TABLE_BG)
        row += 1

        sigColor: Color = bullColorInput if lastSignal == 'LONG' else bearColorInput if lastSignal == 'SHORT' else TEXT_MUTED
        table.cell(dashTable, 0, row, 'Signal', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        table.cell(dashTable, 1, row, lastSignal + ' (' + string.tostring(barsSinceSignal) + ')' if lastSignal != '—' else '—', text_color=sigColor, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        row += 1

        table.cell(dashTable, 0, row, 'Strength', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        table.cell(dashTable, 1, row, string.tostring(strengthVal) + ' ' + strengthStr, text_color=strengthColor, text_size=dashSize, bgcolor=TABLE_BG)
        row += 1

        adxColor: Color = bullColorInput if adxVal >= 25 else MEDIUM_COLOR if adxVal >= 15 else TEXT_MUTED
        table.cell(dashTable, 0, row, 'ADX', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        table.cell(dashTable, 1, row, string.tostring(adxVal, '#.0') + (' Trend' if adxVal >= 25 else ' Weak' if adxVal >= 15 else ' None'), text_color=adxColor, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        row += 1

        if useMTF:
            mtfStr: str = ('▲ Bull' if htfTrend == 1 else '▼ Bear') + ' (' + htfTF + ')'
            mtfColor: Color = bullColorInput if mtfAligned else bearColorInput
            table.cell(dashTable, 0, row, 'HTF', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
            table.cell(dashTable, 1, row, mtfStr, text_color=mtfColor, text_size=dashSize, bgcolor=TABLE_BG)
            row += 1

        table.cell(dashTable, 0, row, '🤖 ML Engine', text_color=HEADER_TEXT, bgcolor=ML_HEADER_BG, text_size=dashHeaderSize, text_halign=text.align_center)
        table.merge_cells(dashTable, 0, row, 1, row)
        row += 1

        mlC: Color = bullColorInput if mlScore >= 70 else MEDIUM_COLOR if mlScore >= 50 else bearColorInput
        table.cell(dashTable, 0, row, 'ML Score', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        table.cell(dashTable, 1, row, string.tostring(mlScore, '#.0') + '/100', text_color=mlC, text_size=dashSize, bgcolor=TABLE_BG)
        row += 1

        table.cell(dashTable, 0, row, 'Gate', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        table.cell(dashTable, 1, row, string.tostring(effectiveGate, '#.0') + (' auto' if selfLearnInput else ''), text_color=TEXT_COLOR, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        row += 1

        winRate: float = cast_float(winSignals) / cast_float(totalSignals) * 100 if totalSignals > 0 else 0.0
        wrC: Color = bullColorInput if winRate >= 60 else MEDIUM_COLOR if winRate >= 45 else bearColorInput
        table.cell(dashTable, 0, row, 'Win Rate', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        table.cell(dashTable, 1, row, string.tostring(winRate, '#') + '% (' + string.tostring(totalSignals) + ')' if totalSignals >= 5 else '...', text_color=wrC if totalSignals >= 5 else TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        row += 1

        if useTPSL:
            table.cell(dashTable, 0, row, '🎯 Position', text_color=HEADER_TEXT, bgcolor=TPSL_HEADER_BG, text_size=dashHeaderSize, text_halign=text.align_center)
            table.merge_cells(dashTable, 0, row, 1, row)
            row += 1

            posStr: str = 'LONG' if posDir == 1 else 'SHORT' if posDir == -1 else 'FLAT'
            posClr: Color = bullColorInput if posDir == 1 else bearColorInput if posDir == -1 else TEXT_MUTED
            table.cell(dashTable, 0, row, 'Status', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
            table.cell(dashTable, 1, row, posStr, text_color=posClr, text_size=dashSize, bgcolor=TABLE_BG)
            row += 1

            if posDir != 0:
                table.cell(dashTable, 0, row, 'Entry', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
                table.cell(dashTable, 1, row, string.tostring(entryPrice, format.mintick), text_color=TEXT_COLOR, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
                row += 1

                trailTag: str = (' ⟲' if trailMode == 'ATR → Band' else ' ◆' if trailMode == 'Band' else ' ◄') if useTrailing else ''
                table.cell(dashTable, 0, row, 'SL', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
                table.cell(dashTable, 1, row, string.tostring(slPrice, format.mintick) + trailTag, text_color=bearColorInput, text_size=dashSize, bgcolor=TABLE_BG)
                row += 1

                tpStr: str = '✓' if tp1Hit else string.tostring(tp1Price, format.mintick)
                if tpLevels >= 2:
                    tpStr += ' | ' + ('✓' if tp2Hit else string.tostring(tp2Price, format.mintick))
                if tpLevels >= 3:
                    tpStr += ' | ' + ('✓' if tp3Hit else string.tostring(tp3Price, format.mintick))
                table.cell(dashTable, 0, row, 'TP', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
                table.cell(dashTable, 1, row, tpStr, text_color=bullColorInput, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
                row += 1

                risk: float = math.abs(entryPrice - entrySL)
                reward: float = math.abs(tp1Price - entryPrice)
                rr: float = reward / risk if risk > 0 else 0.0
                rrClr: Color = bullColorInput if rr >= 2.0 else MEDIUM_COLOR if rr >= 1.0 else bearColorInput
                table.cell(dashTable, 0, row, 'R:R', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
                table.cell(dashTable, 1, row, '1:' + string.tostring(rr, '#.#'), text_color=rrClr, text_size=dashSize, bgcolor=TABLE_BG)
                row += 1

        if showProfileInput and autoTuneInput:
            table.cell(dashTable, 0, row, '🧠 Regime', text_color=HEADER_TEXT, bgcolor=color.new(color.new('#6200EA'), 0), text_size=dashHeaderSize, text_halign=text.align_center)
            table.merge_cells(dashTable, 0, row, 1, row)
            row += 1
            regColor: Color = REGIME_TREND if regime == 'TRENDING' else REGIME_RANGE if regime == 'RANGING' else REGIME_VOLAT
            table.cell(dashTable, 0, row, 'Mode', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
            table.cell(dashTable, 1, row, regime + ' ' + string.tostring(regimeConfidence, '#') + '%', text_color=regColor, text_size=dashSize, bgcolor=TABLE_BG)
            row += 1

        table.cell(dashTable, 0, row, 'TF', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        table.cell(dashTable, 1, row, timeframe.period, text_color=TEXT_COLOR, text_size=dashSize, bgcolor=TABLE_ROW_ALT)
        row += 1

        table.cell(dashTable, 0, row, 'Ver', text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)
        table.cell(dashTable, 1, row, INDICATOR_VERSION, text_color=TEXT_MUTED, text_size=dashSize, bgcolor=TABLE_BG)

    if barstate.islast and showWatermarkInput:
        wmTable: Persistent = table.new(position=position.bottom_center, columns=1, rows=1, bgcolor=color.new(color.black, 100), border_color=color.new(color.black, 100), border_width=0, frame_color=color.new(color.black, 100), frame_width=0)
        table.cell(wmTable, 0, 0, 'WillyAlgoTrader', text_color=WM_COLOR, text_size=size.normal, text_halign=text.align_center, bgcolor=color.new(color.black, 100))

    ticker__ren__: str = syminfo.tickerid
    priceStr: str = string.tostring(close, format.mintick)
    bandStr: str = '0' if na(stBand) else string.tostring(stBand, format.mintick)
    mlStr: str = string.tostring(mlScore, '#.0')
    htfStr: str = 'bull' if htfTrend == 1 else 'bear'

    buyJ: str = '{"action":"long","ticker":"' + ticker__ren__ + '","price":' + priceStr + ',"tf":"' + timeframe.period + '","band":' + bandStr + ',"ml":' + mlStr + ',"adx":' + string.tostring(adxVal, '#.0') + ',"htf":"' + htfStr + '","sl":' + ('0' if na(slPrice) else string.tostring(slPrice, format.mintick)) + ',"tp1":' + ('0' if na(tp1Price) else string.tostring(tp1Price, format.mintick)) + ',"regime":"' + regime + '"}'
    buyT: str = '🟢 LONG | ' + ticker__ren__ + ' | ' + timeframe.period + ' | $' + priceStr + ' | ML:' + mlStr + ' | SL:' + ('—' if na(slPrice) else string.tostring(slPrice, format.mintick))

    sellJ: str = '{"action":"short","ticker":"' + ticker__ren__ + '","price":' + priceStr + ',"tf":"' + timeframe.period + '","band":' + bandStr + ',"ml":' + mlStr + ',"adx":' + string.tostring(adxVal, '#.0') + ',"htf":"' + htfStr + '","sl":' + ('0' if na(slPrice) else string.tostring(slPrice, format.mintick)) + ',"tp1":' + ('0' if na(tp1Price) else string.tostring(tp1Price, format.mintick)) + ',"regime":"' + regime + '"}'
    sellT: str = '🔴 SHORT | ' + ticker__ren__ + ' | ' + timeframe.period + ' | $' + priceStr + ' | ML:' + mlStr + ' | SL:' + ('—' if na(slPrice) else string.tostring(slPrice, format.mintick))

    if confirmedBuy:
        alert(buyJ if webhookInput else buyT, alert.freq_once_per_bar_close)
    if confirmedSell:
        alert(sellJ if webhookInput else sellT, alert.freq_once_per_bar_close)

    if useTPSL and tp1Hit and (not tp1Hit[1]):
        tp1Msg: str = '{"action":"tp1","ticker":"' + ticker__ren__ + '","price":' + priceStr + '}' if webhookInput else '🎯 TP1 HIT | ' + ticker__ren__ + ' | $' + priceStr
        alert(tp1Msg, alert.freq_once_per_bar_close)
    if useTPSL and tp2Hit and (not tp2Hit[1]):
        tp2Msg: str = '{"action":"tp2","ticker":"' + ticker__ren__ + '","price":' + priceStr + '}' if webhookInput else '🎯 TP2 HIT | ' + ticker__ren__ + ' | $' + priceStr
        alert(tp2Msg, alert.freq_once_per_bar_close)
    if useTPSL and posJustClosed and (exitReason == 'TP3'):
        tp3Msg: str = '{"action":"tp3","ticker":"' + ticker__ren__ + '","price":' + priceStr + '}' if webhookInput else '🎯 TP3 HIT | ' + ticker__ren__ + ' | $' + priceStr
        alert(tp3Msg, alert.freq_once_per_bar_close)
    if useTPSL and posJustClosed and (exitReason == 'SL'):
        slMsg: str = '{"action":"sl","ticker":"' + ticker__ren__ + '","price":' + priceStr + '}' if webhookInput else '🛑 SL HIT | ' + ticker__ren__ + ' | $' + priceStr
        alert(slMsg, alert.freq_once_per_bar_close)


if __name__ == "__main__":
    from pynecore.standalone import run
    run(__file__)
