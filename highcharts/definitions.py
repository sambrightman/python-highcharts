# -*- coding: utf-8 -*-
"""The options and series types of Highcharts 13 that this package supports.

They are added to the lists in the classes of Highchart, Highstock and Highmap, where an
existing entry keeps its class. To support something new, add its name here. The names and
kinds of values follow the TypeScript definitions in the npm package.
"""
import re

from past.builtins import basestring

# What each kind of value accepts. "color", "style", "function", "marker" and "labels"
# are converted by a class, see allowed() below.
PLAIN = {
    'flag': [bool],
    'number': [int, float],
    'text': [basestring],
    'list': [list],
    'group': [dict],
}

# The kind of value of each option of a series
SERIES_OPTION_KINDS = {
    'color':
        'borderColor color edgeColor fallingTrendColor fillColor greaterBarColor '
        'legendSymbolColor lineColor linkColor lowColor lowerBarColor medianColor '
        'negativeColor negativeFillColor nullColor risingTrendColor stemColor upColor '
        'upLineColor whiskerColor',
    'flag':
        'affectsMapView allAreas allowDrillToNode allowOverlapX allowPointSelect '
        'allowTraversingTree alternateStartingDirection centerInCategory centeredLinks '
        'clip colorByPoint compareStart compareToMain connectEnds connectNulls crisp '
        'cumulative cumulativeStart displayNegative draggable enableMouseTracking '
        'equalNodes fillSpace getExtremesFromAll gradientForSides grouping growTowards '
        'ignoreHiddenPoint inactiveOtherPoints includeInDataExport interactByLeaf '
        'levelIsConstant nullInteraction relativeXValue reversed rounded selected '
        'showCheckbox showInLegend showInNavigator sizeByAbsoluteValue '
        'skipKeyboardNavigation smoothColoring softThreshold stickyTracking trackByArea '
        'traverseToLeaf useHTML useOhlcData useSimulation visible wrap zoomEnabled',
    'flag group':
        'animation interpolation shadow',
    'flag text':
        'step',
    'flag number text':
        'colorAxis',
    'function':
        'pointDescriptionFormatter',
    'group':
        'accessibility aroonDown bottomLine breadcrumbs changeTrendLine chikouLine cluster '
        'collapseButton connectors custom dataGrouping dataMapping dataSorting dial '
        'dragDrop events jitter kijunLine label lastPrice lastVisiblePrice levelSize link '
        'linkLineWidth macdLine markerEnd minusDILine navigatorOptions onPoint params '
        'parentNode partialFill pivot plusDILine point provider rotation senkouSpan '
        'senkouSpanA senkouSpanB signalLine smoothedLine sonification states targetOptions '
        'tenkanLine tooltip topLine traverseUpButton volumeDivision zoneLines',
    'labels':
        'dataLabels',
    'list':
        'center colors keys levels nodes paths zones',
    'list group':
        'dataTable',
    'marker':
        'lowMarker marker markerUp',
    'number':
        'animationLimit binWidth boostThreshold borderWidth brighten colorIndex colsize '
        'compareBase connectorWidth contourInterval contourOffset cropThreshold '
        'curveFactor depth edgeWidth endAngle fillOpacity gapSize groupPadding '
        'groupZPadding hangingIndent index intervals itemPadding legendIndex lineWidth '
        'linkOpacity linkWeight maxFontSize maxPointWidth maxWidth medianWidth minFontSize '
        'minLinkWidth minNodeLength minPointLength minWidth nodePadding opacity overshoot '
        'pointInterval pointPadding pointRange pointWidth pointsInInterval reversalAmount '
        'rows rowsize slicedOffset sortIndex stackDistance startAngle stemWidth thickness '
        'threshold turboThreshold vectorLength weight whiskerWidth xOffset y yOffset '
        'zIndex zMax zMin zThreshold',
    'number group':
        'linkRadius',
    'number text':
        'baseSeries binsNumber boxSize height innerSize maxPointSize maxSize minPointSize '
        'minSize name neckHeight neckWidth nodeDistance nodeWidth pointPlacement '
        'pointStart size stack whiskerLength width xAxis yAxis',
    'number text group':
        'borderRadius',
    'style':
        'style',
    'text':
        'boostBlending borderDashStyle boxDashStyle className colorKey compare '
        'connectorColor cursor dashStyle description downColor findNearestPointBy gapUnit '
        'hangingIndentTranslation hangingSide id innerRadius layout '
        'layoutStartingDirection legendSymbol linecap linkColorMode linkedTo '
        'medianDashStyle nodeAlignment nodeSizeBy offset onKey onSeries placementStrategy '
        'pointDescriptionFormat pointIntervalUnit pointValKey radius rootId rotationOrigin '
        'shape sizeBy spiral stacking stemDashStyle textAlign tileShape title '
        'whiskerDashStyle zoneAxis',
    'text group':
        'layoutAlgorithm',
    'text list':
        'joinBy',
}

# Options of all series types
COMMON_OPTIONS = (
    'accessibility allowPointSelect animation className clip color colorIndex colorKey '
    'cursor custom dataLabels dataMapping dataTable description enableMouseTracking events '
    'id inactiveOtherPoints includeInDataExport index keys label legendIndex legendSymbol '
    'linkedTo name nullInteraction onPoint opacity point pointDescriptionFormat '
    'pointDescriptionFormatter relativeXValue selected showCheckbox showInLegend '
    'skipKeyboardNavigation sonification stack states stickyTracking tooltip '
    'turboThreshold visible xAxis yAxis zIndex zoomEnabled')

# For each series type: the products that have it, the scripts that it needs, another
# type that has some of its options, and the rest of its options.
SERIES_TYPES = {
    'abands': (
        'Highstock', ['/indicators/indicators.js', '/indicators/acceleration-bands.js'],
        'aroonoscillator',
        'bottomLine fillColor topLine'),
    'ad': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/accumulation-distribution.js'],
        'cmf',
        'animationLimit'),
    'ao': (
        'Highstock', ['/indicators/indicators.js', '/indicators/ao.js'],
        'ad',
        'greaterBarColor groupPadding lowerBarColor pointPadding'),
    'apo': (
        'Highstock', ['/indicators/indicators.js', '/indicators/apo.js'],
        'ad',
        ''),
    'arcdiagram': (
        'Highcharts', ['/modules/sankey.js', '/modules/arc-diagram.js'],
        None,
        'borderColor borderRadius borderWidth centeredLinks colorByPoint colors dashStyle '
        'equalNodes levels linkColorMode linkOpacity linkRadius linkWeight marker '
        'minLinkWidth nodeDistance nodeWidth nodes offset reversed'),
    'area': (
        'Highcharts Highstock', [],
        'areaspline',
        'boostBlending boostThreshold depth step'),
    'arearange': (
        'Highcharts Highstock', [],
        'areasplinerange',
        'boostBlending boostThreshold step'),
    'areaspline': (
        'Highcharts Highstock', [],
        None,
        'animationLimit colorAxis compare compareBase compareStart connectEnds '
        'connectNulls crisp cropThreshold cumulative cumulativeStart dashStyle '
        'dataGrouping dataSorting dragDrop fillColor fillOpacity findNearestPointBy '
        'gapSize gapUnit getExtremesFromAll lastPrice lastVisiblePrice legendSymbolColor '
        'lineColor lineWidth linecap marker navigatorOptions negativeColor '
        'negativeFillColor pointInterval pointIntervalUnit pointPlacement pointRange '
        'pointStart shadow showInNavigator softThreshold stacking threshold trackByArea '
        'zoneAxis zones'),
    'areasplinerange': (
        'Highcharts Highstock', [],
        None,
        'animationLimit colorAxis compare compareBase compareStart connectEnds '
        'connectNulls crisp cropThreshold cumulative cumulativeStart dashStyle '
        'dataGrouping dataSorting dragDrop fillColor fillOpacity findNearestPointBy '
        'gapSize gapUnit getExtremesFromAll lastPrice lastVisiblePrice legendSymbolColor '
        'lineColor lineWidth linecap lowMarker marker navigatorOptions negativeColor '
        'negativeFillColor pointInterval pointIntervalUnit pointPlacement pointRange '
        'pointStart shadow showInNavigator softThreshold threshold trackByArea zoneAxis '
        'zones'),
    'aroon': (
        'Highstock', ['/indicators/indicators.js', '/indicators/aroon.js'],
        'aroonoscillator',
        'aroonDown'),
    'aroonoscillator': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/aroon.js',
            '/indicators/aroon-oscillator.js'],
        None,
        'animationLimit boostBlending boostThreshold compareStart compareToMain '
        'connectNulls crisp cropThreshold cumulative cumulativeStart dashStyle '
        'dataGrouping dataSorting findNearestPointBy gapSize gapUnit getExtremesFromAll '
        'lastPrice lastVisiblePrice legendSymbolColor lineWidth linecap marker '
        'negativeColor params shadow softThreshold step threshold zoneAxis zones'),
    'atr': (
        'Highstock', ['/indicators/indicators.js', '/indicators/atr.js'],
        'ad',
        ''),
    'bar': (
        'Highcharts', [],
        'cylinder',
        'boostBlending boostThreshold colorAxis dragDrop'),
    'bb': (
        'Highstock', ['/indicators/indicators.js', '/indicators/bollinger-bands.js'],
        'abands',
        'compare compareBase'),
    'bellcurve': (
        'Highcharts', ['/modules/histogram-bellcurve.js'],
        None,
        'animationLimit baseSeries colorAxis connectEnds crisp cropThreshold dashStyle '
        'dataSorting fillColor fillOpacity findNearestPointBy gapSize gapUnit '
        'getExtremesFromAll intervals legendSymbolColor lineColor lineWidth linecap marker '
        'negativeColor negativeFillColor pointPlacement pointStart pointsInInterval shadow '
        'softThreshold threshold trackByArea zoneAxis zones'),
    'boxplot': (
        'Highcharts', [],
        'errorbar',
        'borderRadius'),
    'bubble': (
        'Highcharts Highstock', [],
        None,
        'animationLimit boostBlending boostThreshold colorAxis colorByPoint compare '
        'compareBase compareStart connectEnds connectNulls crisp cumulative '
        'cumulativeStart dashStyle dataGrouping dataSorting displayNegative dragDrop '
        'findNearestPointBy gapSize gapUnit getExtremesFromAll jitter lastPrice '
        'lastVisiblePrice lineWidth linecap marker maxSize minSize navigatorOptions '
        'negativeColor pointInterval pointIntervalUnit pointRange pointStart '
        'showInNavigator sizeBy sizeByAbsoluteValue softThreshold stacking step threshold '
        'zMax zMin zThreshold zoneAxis zones'),
    'bullet': (
        'Highcharts', ['/modules/bullet.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorByPoint '
        'colors crisp cropThreshold dashStyle depth dragDrop edgeColor edgeWidth '
        'findNearestPointBy getExtremesFromAll groupPadding groupZPadding grouping '
        'legendSymbolColor maxPointWidth minPointLength negativeColor pointInterval '
        'pointIntervalUnit pointPadding pointPlacement pointRange pointStart pointWidth '
        'shadow softThreshold stacking targetOptions threshold zoneAxis zones'),
    'candlestick': (
        'Highstock', [],
        'ohlc',
        'lineColor threshold upLineColor'),
    'cci': (
        'Highstock', ['/indicators/indicators.js', '/indicators/cci.js'],
        'ad',
        ''),
    'chaikin': (
        'Highstock', ['/indicators/indicators.js', '/indicators/chaikin.js'],
        'ad',
        ''),
    'cmf': (
        'Highstock', ['/indicators/indicators.js', '/indicators/cmf.js'],
        None,
        'boostBlending boostThreshold compare compareBase compareStart compareToMain '
        'connectNulls crisp cropThreshold cumulative cumulativeStart dashStyle '
        'dataGrouping dataSorting findNearestPointBy gapSize gapUnit getExtremesFromAll '
        'lastPrice lastVisiblePrice legendSymbolColor lineWidth linecap marker '
        'negativeColor params shadow softThreshold step threshold zoneAxis zones'),
    'cmo': (
        'Highstock', ['/indicators/indicators.js', '/indicators/cmo.js'],
        'ad',
        ''),
    'column': (
        'Highcharts Highstock', [],
        'columnrange',
        'negativeColor softThreshold stacking threshold'),
    'columnpyramid': (
        'Highcharts Highstock', [],
        None,
        'animationLimit borderColor borderWidth centerInCategory colorAxis colorByPoint '
        'colors compare compareBase compareStart cropThreshold cumulative cumulativeStart '
        'dashStyle dataGrouping dataSorting dragDrop findNearestPointBy getExtremesFromAll '
        'groupPadding grouping lastPrice lastVisiblePrice legendSymbolColor maxPointWidth '
        'minPointLength navigatorOptions pointInterval pointIntervalUnit pointPadding '
        'pointPlacement pointRange pointStart pointWidth shadow showInNavigator stacking'),
    'columnrange': (
        'Highcharts Highstock', [],
        None,
        'animationLimit boostBlending boostThreshold borderColor borderRadius borderWidth '
        'centerInCategory colorAxis colorByPoint colors compare compareBase compareStart '
        'crisp cropThreshold cumulative cumulativeStart dashStyle dataGrouping dataSorting '
        'depth dragDrop edgeColor edgeWidth findNearestPointBy getExtremesFromAll '
        'groupPadding groupZPadding grouping lastPrice lastVisiblePrice legendSymbolColor '
        'maxPointWidth minPointLength navigatorOptions pointInterval pointIntervalUnit '
        'pointPadding pointPlacement pointRange pointStart pointWidth shadow '
        'showInNavigator zoneAxis zones'),
    'contour': (
        'Highcharts Highmaps', ['/modules/contour.js'],
        None,
        'boostBlending boostThreshold borderColor borderWidth colorAxis contourInterval '
        'contourOffset crisp dataSorting findNearestPointBy gapSize gapUnit joinBy '
        'lineColor lineWidth marker negativeColor smoothColoring zoneAxis zones'),
    'cylinder': (
        'Highcharts', ['/highcharts-3d.js', '/modules/cylinder.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorByPoint '
        'colors crisp cropThreshold dashStyle dataSorting depth edgeColor edgeWidth '
        'findNearestPointBy getExtremesFromAll groupPadding groupZPadding grouping '
        'legendSymbolColor maxPointWidth minPointLength negativeColor pointInterval '
        'pointIntervalUnit pointPadding pointPlacement pointRange pointStart pointWidth '
        'shadow softThreshold stacking threshold zoneAxis zones'),
    'dema': (
        'Highstock', ['/indicators/indicators.js', '/indicators/dema.js'],
        'aroonoscillator',
        ''),
    'dependencywheel': (
        'Highcharts', ['/modules/sankey.js', '/modules/dependency-wheel.js'],
        None,
        'borderColor borderRadius borderWidth center centerInCategory colorByPoint colors '
        'curveFactor dashStyle getExtremesFromAll levels linkColorMode linkOpacity '
        'minLinkWidth nodePadding nodeWidth nodes size startAngle'),
    'disparityindex': (
        'Highstock', ['/indicators/indicators.js', '/indicators/disparity-index.js'],
        'ad',
        ''),
    'dmi': (
        'Highstock', ['/indicators/indicators.js', '/indicators/dmi.js'],
        'ad',
        'minusDILine plusDILine'),
    'dpo': (
        'Highstock', ['/indicators/indicators.js', '/indicators/dpo.js'],
        'aroonoscillator',
        ''),
    'dumbbell': (
        'Highcharts Highstock', ['/modules/dumbbell.js'],
        None,
        'animationLimit boostBlending colorAxis compare compareBase compareStart '
        'connectEnds connectNulls connectorColor connectorWidth crisp cropThreshold '
        'cumulative cumulativeStart dashStyle dataGrouping dataSorting dragDrop fillColor '
        'findNearestPointBy gapSize gapUnit getExtremesFromAll groupPadding lastPrice '
        'lastVisiblePrice lineColor linecap lowColor lowMarker marker navigatorOptions '
        'negativeColor negativeFillColor pointInterval pointIntervalUnit pointPadding '
        'pointPlacement pointRange pointStart shadow showInNavigator softThreshold step '
        'threshold zoneAxis zones'),
    'ema': (
        'Highstock', ['/indicators/indicators.js'],
        'ad',
        ''),
    'errorbar': (
        'Highcharts', [],
        None,
        'animationLimit boxDashStyle centerInCategory colorAxis colorByPoint colors crisp '
        'cropThreshold dashStyle dataSorting depth dragDrop edgeColor edgeWidth fillColor '
        'findNearestPointBy getExtremesFromAll groupPadding grouping legendSymbolColor '
        'lineWidth maxPointWidth medianColor medianDashStyle medianWidth minPointLength '
        'negativeColor pointInterval pointIntervalUnit pointPadding pointPlacement '
        'pointRange pointStart pointWidth shadow softThreshold stacking stemColor '
        'stemDashStyle stemWidth threshold whiskerColor whiskerDashStyle whiskerLength '
        'whiskerWidth zoneAxis zones'),
    'flags': (
        'Highcharts Highstock', [],
        None,
        'allowOverlapX animationLimit boostBlending boostThreshold borderRadius '
        'centerInCategory colorAxis colors compare compareBase compareStart crisp '
        'cumulative cumulativeStart dashStyle dataSorting dragDrop fillColor '
        'findNearestPointBy getExtremesFromAll groupPadding grouping height lastPrice '
        'lastVisiblePrice legendSymbolColor lineColor lineWidth maxPointWidth '
        'minPointLength navigatorOptions negativeColor onKey onSeries pointInterval '
        'pointIntervalUnit pointPlacement pointRange pointStart shadow shape '
        'showInNavigator softThreshold stackDistance stacking style textAlign title '
        'useHTML width y zoneAxis zones'),
    'flowmap': (
        'Highmaps', ['/modules/flowmap.js'],
        None,
        'animationLimit colorAxis colorByPoint colors curveFactor fillColor fillOpacity '
        'findNearestPointBy growTowards lineWidth linecap markerEnd maxWidth minWidth nullColor weight '
        'width'),
    'funnel': (
        'Highcharts', ['/modules/funnel.js'],
        None,
        'borderColor borderRadius borderWidth center colorAxis colors crisp depth endAngle '
        'fillColor gapSize gapUnit height ignoreHiddenPoint legendSymbolColor linecap '
        'minSize neckHeight neckWidth reversed shadow slicedOffset startAngle thickness '
        'width'),
    'funnel3d': (
        'Highcharts', ['/highcharts-3d.js', '/modules/cylinder.js', '/modules/funnel3d.js'],
        'funnel',
        'gradientForSides'),
    'gauge': (
        'Highcharts', [],
        None,
        'crisp dial gapSize gapUnit legendSymbolColor lineWidth linecap overshoot pivot '
        'pointInterval pointIntervalUnit pointStart threshold wrap'),
    'geoheatmap': (
        'Highmaps', ['/modules/geoheatmap.js'],
        None,
        'affectsMapView animationLimit borderColor borderWidth colorAxis colorByPoint '
        'colors colsize dashStyle interpolation linecap nullColor rowsize shadow'),
    'heatmap': (
        'Highcharts Highmaps', [],
        None,
        'boostBlending boostThreshold borderColor borderRadius borderWidth colorAxis '
        'colsize crisp dataSorting gapSize gapUnit interpolation joinBy marker '
        'negativeColor nullColor pointPadding rowsize zoneAxis zones'),
    'heikinashi': (
        'Highstock', ['/modules/heikinashi.js'],
        'candlestick',
        ''),
    'histogram': (
        'Highcharts', ['/modules/histogram-bellcurve.js'],
        None,
        'animationLimit baseSeries binWidth binsNumber borderColor borderRadius '
        'borderWidth centerInCategory colorAxis colorByPoint colors crisp cropThreshold '
        'dashStyle dataSorting depth edgeColor edgeWidth findNearestPointBy '
        'getExtremesFromAll groupPadding groupZPadding grouping legendSymbolColor '
        'maxPointWidth minPointLength negativeColor pointPadding pointPlacement pointRange '
        'pointStart pointWidth shadow softThreshold threshold zoneAxis zones'),
    'hlc': (
        'Highstock', [],
        None,
        'animationLimit boostBlending boostThreshold centerInCategory colorAxis '
        'colorByPoint colors compare compareBase compareStart cropThreshold cumulative '
        'cumulativeStart dashStyle dataGrouping dataSorting dragDrop findNearestPointBy '
        'getExtremesFromAll groupPadding grouping lastPrice lastVisiblePrice '
        'legendSymbolColor lineWidth maxPointWidth minPointLength navigatorOptions '
        'negativeColor pointInterval pointIntervalUnit pointPadding pointPlacement '
        'pointRange pointStart pointValKey pointWidth shadow showInNavigator softThreshold '
        'useOhlcData '
        'zoneAxis zones'),
    'hollowcandlestick': (
        'Highstock', ['/modules/hollowcandlestick.js'],
        'candlestick',
        ''),
    'ikh': (
        'Highstock', ['/indicators/indicators.js', '/indicators/ichimoku-kinko-hyo.js'],
        'aroonoscillator',
        'chikouLine kijunLine senkouSpan senkouSpanA senkouSpanB tenkanLine'),
    'item': (
        'Highcharts', ['/modules/item-series.js'],
        None,
        'borderRadius center colorAxis colors crisp endAngle fillColor gapSize gapUnit '
        'ignoreHiddenPoint innerSize itemPadding layout legendSymbolColor marker minSize '
        'rows size startAngle thickness'),
    'keltnerchannels': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/atr.js',
            '/indicators/keltner-channels.js'],
        'abands',
        ''),
    'klinger': (
        'Highstock', ['/indicators/indicators.js', '/indicators/klinger.js'],
        'ad',
        'signalLine'),
    'line': (
        'Highcharts Highstock', [],
        'spline',
        'boostBlending boostThreshold step'),
    'linearregression': (
        'Highstock', ['/indicators/indicators.js', '/indicators/regressions.js'],
        'ad',
        ''),
    'linearregressionangle': (
        'Highstock', ['/indicators/indicators.js', '/indicators/regressions.js'],
        'ad',
        ''),
    'linearregressionintercept': (
        'Highstock', ['/indicators/indicators.js', '/indicators/regressions.js'],
        'ad',
        ''),
    'linearregressionslope': (
        'Highstock', ['/indicators/indicators.js', '/indicators/regressions.js'],
        'ad',
        ''),
    'lollipop': (
        'Highcharts Highstock', ['/modules/dumbbell.js', '/modules/lollipop.js'],
        None,
        'animationLimit boostBlending colorAxis compare compareBase compareStart '
        'connectEnds connectNulls connectorColor connectorWidth crisp cropThreshold '
        'cumulative cumulativeStart dashStyle dataGrouping dataSorting dragDrop '
        'findNearestPointBy gapSize gapUnit getExtremesFromAll groupPadding grouping '
        'lastPrice lastVisiblePrice lineColor linecap lowMarker marker navigatorOptions '
        'negativeColor negativeFillColor pointInterval pointIntervalUnit pointPadding '
        'pointPlacement pointRange pointStart shadow showInNavigator softThreshold step '
        'threshold zoneAxis zones'),
    'macd': (
        'Highstock', ['/indicators/indicators.js', '/indicators/macd.js'],
        'klinger',
        'groupPadding macdLine minPointLength pointPadding'),
    'map': (
        'Highmaps', [],
        None,
        'affectsMapView allAreas animationLimit borderColor borderWidth colorAxis '
        'colorByPoint colors dashStyle findNearestPointBy joinBy linecap negativeColor '
        'nullColor shadow'),
    'mapbubble': (
        'Highmaps', [],
        None,
        'animationLimit boostBlending boostThreshold borderColor borderWidth colorAxis '
        'colorByPoint dashStyle displayNegative dragDrop findNearestPointBy joinBy '
        'lineColor lineWidth linecap marker maxSize minSize sizeBy'),
    'mapline': (
        'Highmaps', [],
        'map',
        'fillColor lineWidth'),
    'mappoint': (
        'Highmaps', [],
        None,
        'animationLimit boostBlending boostThreshold cluster colorAxis dashStyle dragDrop '
        'findNearestPointBy joinBy lineWidth linecap marker negativeColor'),
    'mfi': (
        'Highstock', ['/indicators/indicators.js', '/indicators/mfi.js'],
        'ad',
        ''),
    'momentum': (
        'Highstock', ['/indicators/indicators.js', '/indicators/momentum.js'],
        'ad',
        ''),
    'natr': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/atr.js',
            '/indicators/natr.js'],
        'ad',
        ''),
    'networkgraph': (
        'Highcharts', ['/modules/networkgraph.js'],
        None,
        'crisp dashStyle draggable findNearestPointBy gapSize gapUnit layoutAlgorithm '
        'legendSymbolColor lineWidth link marker nodes shadow zones'),
    'obv': (
        'Highstock', ['/indicators/indicators.js', '/indicators/obv.js'],
        'ad',
        ''),
    'ohlc': (
        'Highstock', [],
        'hlc',
        'upColor'),
    'organization': (
        'Highcharts', ['/modules/sankey.js', '/modules/organization.js'],
        None,
        'borderColor borderRadius borderWidth centerInCategory colorByPoint colors '
        'dashStyle getExtremesFromAll hangingIndent hangingIndentTranslation hangingSide '
        'levels link linkColor linkColorMode linkLineWidth linkOpacity linkRadius '
        'minLinkWidth minNodeLength nodeAlignment nodeDistance nodePadding nodeWidth nodes'),
    'packedbubble': (
        'Highcharts', [],
        None,
        'animationLimit colorAxis colorByPoint crisp dashStyle displayNegative draggable '
        'findNearestPointBy gapSize gapUnit getExtremesFromAll layoutAlgorithm lineWidth '
        'linecap marker maxSize minSize negativeColor parentNode pointInterval '
        'pointIntervalUnit pointStart sizeBy softThreshold stacking threshold '
        'useSimulation zMax zMin zThreshold zoneAxis zones'),
    'pareto': (
        'Highcharts', ['/modules/pareto.js'],
        None,
        'animationLimit baseSeries connectEnds connectNulls cropThreshold dashStyle '
        'dataSorting getExtremesFromAll legendSymbolColor lineWidth linecap marker'),
    'pc': (
        'Highstock', ['/indicators/indicators.js', '/indicators/price-channel.js'],
        'abands',
        ''),
    'pictorial': (
        'Highcharts', ['/modules/pictorial.js'],
        None,
        'animationLimit boostBlending boostThreshold borderColor borderWidth colorByPoint '
        'colors cropThreshold depth dragDrop edgeColor edgeWidth findNearestPointBy '
        'getExtremesFromAll groupPadding groupZPadding grouping legendSymbolColor '
        'maxPointWidth minPointLength negativeColor paths pointInterval pointIntervalUnit '
        'pointPadding pointPlacement pointRange pointStart pointWidth softThreshold '
        'stacking threshold zoneAxis zones'),
    'pie': (
        'Highcharts Highmaps', [],
        None,
        'borderColor borderRadius borderWidth center colorAxis colorByPoint colors crisp depth '
        'endAngle fillColor gapSize gapUnit ignoreHiddenPoint innerSize joinBy legendSymbolColor '
        'linecap minSize shadow size slicedOffset startAngle thickness'),
    'pivotpoints': (
        'Highstock', ['/indicators/indicators.js', '/indicators/pivot-points.js'],
        'ad',
        ''),
    'pointandfigure': (
        'Highstock', ['/modules/pointandfigure.js'],
        None,
        'animationLimit boxSize colorAxis connectNulls crisp dashStyle dataGrouping '
        'dataSorting findNearestPointBy gapSize gapUnit getExtremesFromAll groupPadding '
        'jitter lastPrice lastVisiblePrice lineWidth linecap marker markerUp '
        'navigatorOptions negativeColor pointInterval pointIntervalUnit pointPadding '
        'pointRange pointStart reversalAmount showInNavigator softThreshold stacking step '
        'threshold zoneAxis zones'),
    'polygon': (
        'Highcharts Highstock', [],
        None,
        'animationLimit colorAxis compare compareBase compareStart connectEnds '
        'connectNulls crisp cumulative cumulativeStart dashStyle dataGrouping dataSorting '
        'dragDrop fillOpacity findNearestPointBy gapSize gapUnit getExtremesFromAll '
        'lastPrice lastVisiblePrice lineWidth linecap marker navigatorOptions '
        'negativeColor pointInterval pointIntervalUnit pointRange pointStart '
        'showInNavigator stacking step trackByArea zoneAxis zones'),
    'ppo': (
        'Highstock', ['/indicators/indicators.js', '/indicators/ppo.js'],
        'ad',
        ''),
    'priceenvelopes': (
        'Highstock', ['/indicators/indicators.js', '/indicators/price-envelopes.js'],
        'bb',
        ''),
    'psar': (
        'Highstock', ['/indicators/indicators.js', '/indicators/psar.js'],
        'ad',
        ''),
    'pyramid': (
        'Highcharts', ['/modules/funnel.js'],
        'funnel',
        ''),
    'pyramid3d': (
        'Highcharts', [
            '/highcharts-3d.js',
            '/modules/cylinder.js',
            '/modules/funnel3d.js',
            '/modules/pyramid3d.js'],
        'funnel3d',
        ''),
    'renko': (
        'Highstock', ['/modules/renko.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth boxSize colorAxis colors '
        'crisp cropThreshold downColor fillColor findNearestPointBy groupPadding grouping '
        'lastPrice lastVisiblePrice legendSymbolColor lineWidth maxPointWidth '
        'minPointLength navigatorOptions negativeColor pointInterval pointIntervalUnit '
        'pointPadding shadow showInNavigator softThreshold zoneAxis zones'),
    'roc': (
        'Highstock', ['/indicators/indicators.js', '/indicators/roc.js'],
        'ad',
        ''),
    'rsi': (
        'Highstock', ['/indicators/indicators.js', '/indicators/rsi.js'],
        'ad',
        ''),
    'sankey': (
        'Highcharts', ['/modules/sankey.js'],
        None,
        'borderColor borderRadius borderWidth centerInCategory colorByPoint colors '
        'curveFactor dashStyle getExtremesFromAll levels linkColorMode linkOpacity '
        'minLinkWidth nodeAlignment nodeDistance nodePadding nodeWidth nodes'),
    'scatter': (
        'Highcharts Highstock', [],
        None,
        'animationLimit boostBlending boostThreshold cluster colorAxis colorByPoint '
        'colors compare compareBase compareStart connectEnds connectNulls crisp '
        'cumulative cumulativeStart dashStyle dataGrouping dataSorting dragDrop findNearestPointBy '
        'gapSize gapUnit getExtremesFromAll jitter lastPrice lastVisiblePrice lineWidth '
        'linecap marker navigatorOptions negativeColor pointInterval pointIntervalUnit '
        'pointRange pointStart showInNavigator softThreshold stacking step threshold '
        'zoneAxis zones'),
    'scatter3d': (
        'Highcharts', ['/highcharts-3d.js'],
        'scatter',
        ''),
    'slowstochastic': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/stochastic.js',
            '/indicators/slow-stochastic.js'],
        'ad',
        'smoothedLine'),
    'sma': (
        'Highstock', ['/indicators/indicators.js'],
        'ad',
        ''),
    'solidgauge': (
        'Highcharts', ['/modules/solid-gauge.js'],
        None,
        'borderRadius colorByPoint crisp gapSize gapUnit innerRadius legendSymbolColor '
        'lineWidth linecap overshoot pointInterval pointIntervalUnit pointStart radius '
        'rounded threshold'),
    'spline': (
        'Highcharts Highstock', [],
        None,
        'animationLimit colorAxis compare compareBase compareStart connectEnds '
        'connectNulls crisp cropThreshold cumulative cumulativeStart dashStyle '
        'dataGrouping dataSorting dragDrop findNearestPointBy gapSize gapUnit '
        'getExtremesFromAll lastPrice lastVisiblePrice legendSymbolColor lineWidth linecap '
        'marker navigatorOptions negativeColor pointInterval pointIntervalUnit '
        'pointPlacement pointRange pointStart shadow showInNavigator softThreshold '
        'stacking threshold useOhlcData zoneAxis zones'),
    'stochastic': (
        'Highstock', ['/indicators/indicators.js', '/indicators/stochastic.js'],
        'slowstochastic',
        ''),
    'streamgraph': (
        'Highcharts Highstock', ['/modules/streamgraph.js'],
        'areaspline',
        ''),
    'sunburst': (
        'Highcharts', ['/modules/sunburst.js'],
        None,
        'allowDrillToNode allowTraversingTree borderColor borderRadius borderWidth '
        'breadcrumbs center colorByPoint colors crisp fillColor legendSymbolColor '
        'levelIsConstant levelSize levels rootId shadow size slicedOffset startAngle '
        'thickness traverseUpButton'),
    'supertrend': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/atr.js',
            '/indicators/supertrend.js'],
        None,
        'animationLimit boostBlending boostThreshold changeTrendLine compare compareBase '
        'compareStart compareToMain connectNulls crisp cumulative cumulativeStart '
        'dashStyle dataGrouping dataSorting fallingTrendColor findNearestPointBy gapSize '
        'gapUnit getExtremesFromAll lastPrice lastVisiblePrice legendSymbolColor lineWidth '
        'linecap marker params risingTrendColor shadow softThreshold step zoneAxis zones'),
    'tema': (
        'Highstock', ['/indicators/indicators.js', '/indicators/tema.js'],
        'aroonoscillator',
        ''),
    'tiledwebmap': (
        'Highmaps', ['/modules/tiledwebmap.js'],
        None,
        'linecap provider'),
    'tilemap': (
        'Highcharts Highmaps', ['/modules/tilemap.js'],
        None,
        'borderColor borderRadius borderWidth colorAxis colorByPoint colors colsize crisp '
        'gapSize gapUnit interpolation marker negativeColor nullColor pointPadding rowsize tileShape '
        'zoneAxis zones'),
    'timeline': (
        'Highcharts Highstock', ['/modules/timeline.js'],
        None,
        'colorAxis colorByPoint crisp dragDrop gapSize gapUnit ignoreHiddenPoint '
        'legendSymbolColor lineWidth linecap marker pointInterval pointIntervalUnit '
        'pointStart shadow'),
    'treegraph': (
        'Highcharts', ['/modules/treemap.js', '/modules/treegraph.js'],
        None,
        'allowDrillToNode animationLimit boostBlending boostThreshold borderColor '
        'borderRadius borderWidth collapseButton colorByPoint colors crisp cropThreshold fillSpace '
        'findNearestPointBy getExtremesFromAll groupPadding levels link marker '
        'nodeDistance nodeSizeBy nodeWidth pointInterval pointIntervalUnit pointStart '
        'reversed softThreshold stacking step traverseToLeaf traverseUpButton'),
    'treemap': (
        'Highcharts', ['/modules/treemap.js'],
        None,
        'allowDrillToNode allowTraversingTree alternateStartingDirection animationLimit '
        'boostBlending boostThreshold borderColor borderRadius borderWidth breadcrumbs '
        'cluster colorAxis colorByPoint colors crisp cropThreshold dashStyle '
        'findNearestPointBy gapSize gapUnit getExtremesFromAll groupPadding '
        'ignoreHiddenPoint interactByLeaf layoutAlgorithm layoutStartingDirection '
        'levelIsConstant levels lineWidth linecap negativeColor nodeSizeBy pointInterval '
        'pointIntervalUnit pointStart softThreshold sortIndex stacking step threshold '
        'traverseToLeaf traverseUpButton zoneAxis zones'),
    'trendline': (
        'Highstock', ['/indicators/indicators.js', '/indicators/trendline.js'],
        'ad',
        ''),
    'trix': (
        'Highstock', [
            '/indicators/indicators.js',
            '/indicators/tema.js',
            '/indicators/trix.js'],
        'aroonoscillator',
        ''),
    'variablepie': (
        'Highcharts Highmaps', ['/modules/variable-pie.js'],
        None,
        'borderColor borderRadius borderWidth center colorAxis colors crisp depth endAngle '
        'fillColor gapSize gapUnit ignoreHiddenPoint innerSize legendSymbolColor linecap '
        'maxPointSize minPointSize minSize shadow size sizeBy slicedOffset startAngle '
        'thickness zMax zMin'),
    'variwide': (
        'Highcharts', ['/modules/variwide.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorAxis '
        'colorByPoint colors cropThreshold dashStyle dataSorting dragDrop '
        'findNearestPointBy getExtremesFromAll groupPadding grouping legendSymbolColor '
        'maxPointWidth minPointLength negativeColor pointInterval pointIntervalUnit '
        'pointPadding pointPlacement pointRange pointStart pointWidth shadow softThreshold '
        'stacking threshold zoneAxis zones'),
    'vbp': (
        'Highstock', ['/indicators/indicators.js', '/indicators/volume-by-price.js'],
        'ad',
        'pointPadding volumeDivision zoneLines'),
    'vector': (
        'Highcharts Highstock', ['/modules/vector.js'],
        None,
        'animationLimit cluster colorAxis compare compareBase compareStart crisp '
        'cumulative cumulativeStart dataSorting findNearestPointBy getExtremesFromAll '
        'lastPrice lastVisiblePrice lineWidth marker navigatorOptions negativeColor '
        'pointInterval pointIntervalUnit pointRange pointStart rotationOrigin '
        'showInNavigator softThreshold threshold vectorLength zoneAxis zones'),
    'venn': (
        'Highcharts', ['/modules/venn.js'],
        None,
        'animationLimit borderDashStyle brighten cluster colorAxis colorByPoint colors '
        'crisp dashStyle gapSize gapUnit step'),
    'vwap': (
        'Highstock', ['/indicators/indicators.js', '/indicators/vwap.js'],
        'ad',
        ''),
    'waterfall': (
        'Highcharts', [],
        'cylinder',
        'colorAxis dragDrop lineColor lineWidth upColor'),
    'williamsr': (
        'Highstock', ['/indicators/indicators.js', '/indicators/williams-r.js'],
        'ad',
        ''),
    'windbarb': (
        'Highcharts Highstock', ['/modules/datagrouping.js', '/modules/windbarb.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorAxis '
        'colorByPoint colors compare compareBase compareStart crisp cumulative '
        'cumulativeStart dataGrouping dataSorting depth edgeColor edgeWidth '
        'findNearestPointBy getExtremesFromAll groupPadding groupZPadding grouping '
        'lastPrice lastVisiblePrice legendSymbolColor lineWidth maxPointWidth '
        'minPointLength navigatorOptions negativeColor onSeries pointInterval '
        'pointIntervalUnit pointPadding pointPlacement pointRange pointStart pointWidth '
        'showInNavigator softThreshold threshold vectorLength xOffset yOffset zoneAxis '
        'zones'),
    'wma': (
        'Highstock', ['/indicators/indicators.js', '/indicators/wma.js'],
        'ad',
        ''),
    'wordcloud': (
        'Highcharts', [],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorByPoint '
        'colors dashStyle edgeWidth legendSymbolColor maxFontSize minFontSize '
        'placementStrategy rotation spiral style'),
    'xrange': (
        'Highcharts Highstock', ['/modules/xrange.js'],
        None,
        'animationLimit borderColor borderRadius borderWidth centerInCategory colorAxis '
        'colorByPoint colors compare compareBase compareStart connectors cumulative '
        'cumulativeStart dashStyle dataGrouping dragDrop groupPadding groupZPadding '
        'grouping lastPrice lastVisiblePrice legendSymbolColor maxPointWidth '
        'minPointLength navigatorOptions partialFill pointPadding pointRange pointWidth '
        'shadow showInNavigator zoneAxis zones'),
    'zigzag': (
        'Highstock', ['/indicators/indicators.js', '/indicators/zigzag.js'],
        'ad',
        ''),
}

# These are part of highstock.js, so other charts need a script for them
STOCK_TYPES = ['flags']

# Highcharts calculates the data of these from another series
CALCULATED_TYPES = ['bellcurve', 'histogram', 'pareto'] + [
    name for name, series_type in SERIES_TYPES.items()
    if '/indicators/indicators.js' in series_type[1]]

# Options of the classes in common.py and options.py, by the kind of value
CLASS_OPTIONS = {
    'Background': {
        'color':
            'backgroundColor borderColor',
        'number':
            'borderWidth',
        'number text':
            'borderRadius innerRadius outerRadius',
        'text':
            'className shape',
    },
    'BoostOptions': {
        'flag':
            'allowForce enabled useGPUTranslations usePreallocated',
        'group':
            'debug',
        'number':
            'chunkSize pixelRatio seriesThreshold',
    },
    'Breaks': {
        'number':
            'breakSize repeat',
        'number text':
            'from to',
    },
    'Button': {
        'number':
            'height padding width x',
        'style':
            'style',
        'text':
            'align alignTo theme verticalAlign',
    },
    'Buttons': {
        'flag':
            'preserveDataGrouping',
        'group':
            'dataGrouping events',
        'number':
            'count offsetMax offsetMin',
        'text':
            'text title type',
    },
    'ChartOptions': {
        'color':
            'backgroundColor borderColor plotBackgroundColor plotBorderColor '
            'selectionMarkerFill',
        'flag':
            'alignThresholds alignTicks allowMutatingData displayErrors ignoreHiddenSeries '
            'inverted parallelCoordinates polar reflow showAxes skipClone '
            'styledMode zoomBySingleTouch',
        'flag group':
            'plotShadow seriesGroupShadow shadow',
        'flag number text list group':
            'mapTransforms',
        'flag text':
            'animation',
        'function':
            'numberFormatter proj4',
        'group':
            'events options3d panning resetZoomButton scrollablePlotArea zooming',
        'list':
            'spacing',
        'list group':
            'parallelAxes',
        'number':
            'axisLayoutRuns borderRadius borderWidth colorCount marginBottom marginLeft '
            'marginRight marginTop plotBorderRadius plotBorderWidth spacingBottom '
            'spacingLeft spacingRight spacingTop',
        'number list':
            'margin',
        'number text':
            'height width',
        'style':
            'style',
        'text':
            'className panKey pinchType plotBackgroundImage renderTo type zoomKey zoomType',
        'text list':
            'map',
    },
    'ColorAxisOptions': {
        'color':
            'gridLineColor lineColor maxColor minColor minorGridLineColor minorTickColor '
            'tickColor',
        'flag':
            'allowDecimals endOnTick minorTicks ordinal reversed showFirstLabel '
            'showInLegend showLastLabel startOnTick visible',
        'function':
            'tickPositioner',
        'group':
            'accessibility events labels title',
        'list':
            'dataClasses stops tickPositions',
        'marker':
            'marker',
        'number':
            'ceiling floor gridLineWidth gridZIndex margin max maxPadding maxRange min '
            'minPadding minorGridLineWidth minorTickLength minorTickWidth '
            'minorTicksPerMajor range softMax softMin staticScale tickAmount tickInterval '
            'tickLength tickPixelInterval tickWidth zIndex',
        'number text':
            'height minorTickInterval overscroll width',
        'text':
            'className dataClassColor gridLineDashStyle gridLineInterpolation id layout '
            'minorGridLineDashStyle minorTickPosition tickPosition tickmarkPlacement type',
    },
    'ContextButton': {
        'color':
            'symbolFill symbolStroke',
        'flag':
            'enabled useHTML',
        'group':
            'theme',
        'number':
            'buttonSpacing height symbolSize symbolStrokeWidth symbolX symbolY width y',
        'text':
            'align text verticalAlign',
    },
    'CreditsOptions': {
        'flag':
            'enabled useHTML',
        'group':
            'events position',
        'style':
            'style',
        'text':
            'href mapText mapTextFull text',
    },
    'DataClasses': {
        'color':
            'color',
        'number':
            'from to',
        'text':
            'name',
    },
    'DataGrouping': {
        'flag':
            'enabled forced groupAll smoothed',
        'group':
            'dateTimeLabelFormats',
        'list':
            'units',
        'number':
            'groupPixelWidth',
        'text':
            'approximation',
        'text group':
            'anchor firstAnchor lastAnchor',
    },
    'DrillUpButton': {
        'group':
            'position theme',
        'text':
            'relativeTo',
    },
    'DrilldownOptions': {
        'flag':
            'allowPointDrilldown mapZooming',
        'flag group':
            'animation',
        'group':
            'breadcrumbs drillUpButton',
        'list':
            'series',
        'style':
            'activeAxisLabelStyle activeDataLabelStyle',
    },
    'Events': {
        'function':
            'addSeries afterAnimate afterBreaks afterDrillUp afterDrilldown afterPrint afterSetExtremes beforePrint '
            'checkboxClick click closePopup deselectButton drag dragStart drilldown '
            'drillup drillupall drop exportData fullscreenClose fullscreenOpen hide '
            'itemClick legendItemClick load mouseOut mouseOver mousemove mouseout '
            'mouseover pan pointBreak pointInBreak redraw remove render select '
            'selectButton selection setExtremes setRootNode show showPopup unselect update',
    },
    'ExportingOptions': {
        'flag':
            'allowHTML allowTableSorting applyStyleSheets enabled fallbackToExportServer '
            'local showExportInProgress showTable useMultiLevelHeaders useRowspanHeaders',
        'flag text':
            'tableCaption',
        'function':
            'error',
        'group':
            'accessibility buttons chartOptions csv fetchOptions menuItemDefinitions '
            'pdfFont url',
        'number':
            'printMaxWidth scale sourceHeight sourceWidth width',
        'text':
            'filename formAttributes libURL type',
    },
    'Handles': {
        'color':
            'backgroundColor borderColor',
        'flag':
            'enabled',
        'list':
            'symbols',
        'number':
            'borderRadius height lineWidth width',
    },
    'Hover': {
        'color':
            'borderColor color fillColor lineColor',
        'flag':
            'enabled',
        'flag group':
            'shadow',
        'flag text group':
            'animation',
        'group':
            'halo',
        'marker':
            'marker',
        'number':
            'borderWidth brightness connectorWidthPlus height heightPlus lineWidth '
            'lineWidthPlus linkOpacity opacity radius radiusPlus width widthPlus',
        'text':
            'dashStyle',
    },
    'Labels': {
        'color':
            'backgroundColor borderColor color connectorColor',
        'flag':
            'allowOverlap alternate crop defer enabled headers inside reserveSpace skew3d '
            'softConnector useHTML',
        'flag group':
            'shadow',
        'flag text':
            'nullFormat overflow',
        'flag text group':
            'animation',
        'function':
            'formatter nodeFormatter nullFormatter',
        'group':
            'filter linkFormatter linkTextPath parentNodeFormatter parentNodeTextPath '
            'symbol textPath',
        'list':
            'autoRotation levels',
        'number':
            'autoRotationLimit borderRadius borderWidth connectorPadding connectorWidth '
            'indentation labelrank maxStaggerLines staggerLines step width x xHigh xLow y '
            'yHigh yLow zIndex',
        'number list':
            'padding',
        'number text':
            'distance rotation',
        'style':
            'style',
        'text':
            'align alignTo alignToKey className connectorShape crookDistance format '
            'linkFormat nodeFormat parentNodeFormat pointFormat position position3d '
            'rotationMode shape verticalAlign',
    },
    'LangOptions': {
        'group':
            'accessibility drillUpText exportData navigation rangeSelector stockTools',
        'list':
            'months numericSymbols shortMonths shortWeekdays weekdays',
        'number':
            'numericSymbolMagnitude',
        'text':
            'chartTitle contextButtonTitle decimalPoint downloadCSV downloadJPEG '
            'downloadMIDI downloadPDF downloadPNG downloadSVG downloadXLS exitFullscreen '
            'exportInProgress hideData invalidDate loading mainBreadcrumb noData '
            'pieSliceName playAsSound printChart rangeSelectorFrom rangeSelectorTo '
            'rangeSelectorZoom resetZoom resetZoomTitle seriesName thousandsSep viewData '
            'viewFullscreen weekFrom yAxisTitle zoomIn zoomOut',
        'text list':
            'locale',
    },
    'LegendOptions': {
        'color':
            'backgroundColor borderColor',
        'flag':
            'alignColumns enabled floating reversed rtl squareSymbol useHTML',
        'flag group':
            'shadow',
        'function':
            'labelFormatter',
        'group':
            'accessibility bubbleLegend events navigation title',
        'number':
            'borderRadius borderWidth itemDistance itemMarginBottom itemMarginTop '
            'itemWidth lineHeight margin maxHeight padding symbolHeight symbolPadding '
            'symbolRadius symbolWidth valueDecimals x y',
        'number text':
            'maxWidth width',
        'style':
            'itemCheckboxStyle itemHiddenStyle itemHoverStyle itemStyle style',
        'text':
            'align className labelFormat layout valueSuffix verticalAlign',
    },
    'Levels': {
        'color':
            'borderColor color',
        'flag':
            'colorByPoint levelIsConstant',
        'group':
            'colorVariation',
        'labels':
            'dataLabels',
        'number':
            'borderWidth groupPadding level',
        'number text group':
            'borderRadius',
        'text':
            'borderDashStyle layoutAlgorithm layoutStartingDirection',
    },
    'LoadingOptions': {
        'number':
            'hideDuration showDuration',
        'style':
            'labelStyle style',
    },
    'MapNavigationOptions': {
        'flag':
            'enableButtons enableDoubleClickZoom enableDoubleClickZoomTo '
            'enableMouseWheelZoom enableTouchZoom enabled',
        'group':
            'buttonOptions buttons',
        'number':
            'mouseWheelSensitivity',
    },
    'Marker': {
        'color':
            'color fillColor lineColor',
        'flag':
            'enabled',
        'flag text':
            'animation',
        'group':
            'states',
        'number':
            'enabledThreshold fillOpacity lineWidth radius',
        'number text':
            'height width',
        'text':
            'symbol',
    },
    'NavigationOptions': {
        'group':
            'annotationsOptions bindings breadcrumbs buttonOptions events',
        'style':
            'menuItemHoverStyle menuItemStyle menuStyle',
        'text':
            'bindingsClassName iconsURL',
    },
    'NavigatorOptions': {
        'color':
            'maskFill outlineColor',
        'flag':
            'adaptToUpdatedData enabled maskInside opposite stickToMax',
        'group':
            'accessibility handles',
        'list group':
            'xAxis yAxis',
        'number':
            'height margin outlineWidth',
        'number text':
            'baseSeries',
        'text list group':
            'series',
    },
    'Options3d': {
        'flag':
            'enabled fitToPlot',
        'group':
            'frame',
        'number':
            'alpha beta depth viewDistance',
        'text':
            'axisLabelPosition',
    },
    'PaneOptions': {
        'list':
            'center',
        'list group':
            'background',
        'number':
            'endAngle startAngle thickness',
        'number list':
            'margin',
        'number text':
            'borderRadius innerSize size',
    },
    'PlotBands': {
        'color':
            'borderColor color',
        'flag':
            'acrossPanes',
        'group':
            'events label',
        'number':
            'borderWidth zIndex',
        'number text':
            'from innerRadius outerRadius thickness to',
        'number text group':
            'borderRadius',
        'text':
            'className id',
    },
    'PlotLines': {
        'color':
            'color',
        'flag':
            'acrossPanes',
        'group':
            'events label labels',
        'number':
            'width zIndex',
        'number text':
            'value',
        'text':
            'className dashStyle id',
    },
    'RangeSelectorOptions': {
        'color':
            'inputBoxBorderColor',
        'flag':
            'allButtonsEnabled enabled floating inputEnabled',
        'function':
            'inputDateParser',
        'group':
            'buttonPosition inputPosition',
        'list':
            'buttons',
        'number':
            'buttonSpacing height inputBoxHeight inputBoxWidth inputSpacing selected x y',
        'style':
            'inputStyle labelStyle',
        'text':
            'buttonTheme dropdown inputDateFormat inputEditDateFormat verticalAlign',
    },
    'ResetZoomButton': {
        'group':
            'position',
        'text':
            'relativeTo',
        'text group':
            'theme',
    },
    'ScrollbarOptions': {
        'color':
            'barBackgroundColor barBorderColor buttonArrowColor buttonBackgroundColor '
            'buttonBorderColor rifleColor trackBackgroundColor trackBorderColor',
        'flag':
            'buttonsEnabled enabled liveRedraw showFull',
        'number':
            'barBorderRadius barBorderWidth buttonBorderRadius buttonBorderWidth height '
            'margin minWidth trackBorderRadius trackBorderWidth zIndex',
    },
    'Select': {
        'color':
            'borderColor color fillColor lineColor',
        'flag':
            'enabled',
        'flag text group':
            'animation',
        'group':
            'halo',
        'marker':
            'marker',
        'number':
            'borderWidth height heightPlus lineWidth lineWidthPlus radius radiusPlus width '
            'widthPlus',
        'text':
            'dashStyle',
    },
    'States': {
        'group':
            'hover inactive normal select',
    },
    'SubtitleOptions': {
        'flag':
            'floating useHTML',
        'number':
            'x y',
        'style':
            'style',
        'text':
            'align className text verticalAlign',
    },
    'Title': {
        'flag':
            'enabled floating reserveSpace skew3d useHTML',
        'number':
            'margin minScale rotation x y',
        'number text':
            'offset',
        'style':
            'style',
        'text':
            'align className position3d text textAlign verticalAlign',
    },
    'TitleOptions': {
        'flag':
            'floating useHTML',
        'number':
            'margin minScale x y',
        'style':
            'style',
        'text':
            'align className text verticalAlign',
    },
    'Tooltip': {
        'flag':
            'followPointer followTouchMove',
        'function':
            'nodeFormatter nullFormatter pointFormatter',
        'group':
            'dateTimeLabelFormats header position',
        'number':
            'changeDecimals distance showDelay valueDecimals',
        'style':
            'style',
        'text':
            'clusterFormat footerFormat format headerFormat linkFormat nodeFormat '
            'nullFormat pointFormat valuePrefix valueSuffix',
        'text group':
            'xDateFormat',
    },
    'TooltipOptions': {
        'color':
            'backgroundColor borderColor',
        'flag':
            'enabled fixed followPointer followTouchMove outside shared split '
            'stickOnContact useHTML',
        'flag group':
            'shadow',
        'flag number text list group':
            'crosshairs',
        'flag text group':
            'animation',
        'function':
            'formatter nodeFormatter nullFormatter pointFormatter positioner',
        'group':
            'dateTimeLabelFormats header position',
        'number':
            'borderRadius borderWidth changeDecimals distance hideDelay padding showDelay '
            'snap valueDecimals',
        'style':
            'style',
        'text':
            'className clusterFormat footerFormat format headerFormat headerShape '
            'linkFormat nodeFormat nullFormat pointFormat shape valuePrefix valueSuffix',
        'text group':
            'xDateFormat',
    },
    'xAxisOptions': {
        'color':
            'alternateGridColor gridLineColor lineColor minorGridLineColor minorTickColor '
            'tickColor',
        'flag':
            'alignTicks allowDecimals endOnTick minorTicks opposite ordinal panningEnabled '
            'reversed reversedStacks showEmpty showFirstLabel showLastLabel startOnTick '
            'uniqueNames visible zoomEnabled',
        'flag group':
            'crosshair currentDateIndicator',
        'function':
            'tickPositioner',
        'group':
            'accessibility dateTimeLabelFormats events grid labels scrollbar title',
        'list':
            'breaks categories plotBands plotLines tickPositions units',
        'number':
            'angle ceiling crossing floor gridLineWidth gridZIndex lineWidth margin '
            'maxPadding maxRange maxZoom minPadding minRange minTickInterval '
            'minorGridLineWidth minorTickLength minorTickWidth minorTicksPerMajor pane '
            'range startOfWeek staticScale tickAmount tickInterval tickLength '
            'tickPixelInterval tickWidth zIndex',
        'number text':
            'height left linkedTo minorTickInterval offset overscroll top width',
        'text':
            'className gridLineDashStyle gridLineInterpolation id minorGridLineDashStyle '
            'minorTickPosition tickPosition tickmarkPlacement type',
    },
    'yAxisOptions': {
        'color':
            'alternateGridColor borderColor color gridLineColor lineColor maxColor '
            'minColor minorGridLineColor minorTickColor tickColor',
        'flag':
            'alignTicks allowDecimals enabled endOnTick minorTicks opposite panningEnabled '
            'reversed reversedStacks showEmpty showFirstLabel showLastLabel startOnTick '
            'uniqueNames visible zoomEnabled',
        'flag group':
            'crosshair',
        'function':
            'tickPositioner',
        'group':
            'accessibility dateTimeLabelFormats events grid labels resize scrollbar '
            'stackLabels stackShadow title',
        'list':
            'breaks categories plotBands plotLines stops tickPositions units',
        'number':
            'angle borderWidth ceiling crossing floor gridLineWidth gridZIndex lineWidth '
            'margin maxPadding maxRange maxZoom minPadding minRange minTickInterval '
            'minorGridLineWidth minorTickLength minorTickWidth minorTicksPerMajor pane '
            'range startOfWeek staticScale tickAmount tickInterval tickLength '
            'tickPixelInterval tickWidth zIndex',
        'number text':
            'height left linkedTo maxLength minLength minorTickInterval offset top width',
        'text':
            'className gridLineDashStyle gridLineInterpolation id minorGridLineDashStyle '
            'minorTickPosition tickPosition tickmarkPlacement tooltipValueFormat type',
    },
    'zAxisOptions': {
        'color':
            'alternateGridColor gridLineColor minorGridLineColor minorTickColor tickColor',
        'flag':
            'alignTicks allowDecimals endOnTick minorTicks opposite panningEnabled '
            'reversed reversedStacks showFirstLabel showLastLabel startOnTick uniqueNames '
            'visible zoomEnabled',
        'function':
            'tickPositioner',
        'group':
            'accessibility dateTimeLabelFormats events labels title',
        'list':
            'categories plotBands plotLines tickPositions units',
        'number':
            'angle ceiling crossing floor gridLineWidth gridZIndex margin maxPadding '
            'maxZoom minPadding minRange minTickInterval minorGridLineWidth '
            'minorTickLength minorTickWidth minorTicksPerMajor pane startOfWeek '
            'staticScale tickAmount tickInterval tickLength tickPixelInterval tickWidth '
            'zIndex',
        'number text':
            'linkedTo minorTickInterval offset',
        'text':
            'className gridLineDashStyle gridLineInterpolation id minorGridLineDashStyle '
            'minorTickPosition tickPosition tickmarkPlacement type',
    },
}


def allowed(kind, old, classes):
    """Return the entry of an option in a list of allowed options.

    old is its existing entry, and classes has the classes that convert values."""
    special = {
        'color': ('ColorObject', basestring, dict),
        'function': ('JSfunction', basestring),
        'labels': ('Labels', dict),
        'marker': ('Marker', dict),
        'style': ('CSSObject', dict),
    }.get(kind)
    if old is NotImplemented:
        old = None
    if isinstance(old, tuple):
        return old
    old = old if isinstance(old, list) else [old] if old else []
    if special:
        if all(item in (basestring, dict, classes.get('JSfunction')) for item in old):
            return (classes[special[0]],) + special[1:]
        return old
    new = [item for name in kind.split() for item in PLAIN[name]]
    return old + [item for item in new if item not in old]


def extend_classes(namespace):
    """Add the options in CLASS_OPTIONS to the classes of the module with this namespace."""
    for class_name, kinds in CLASS_OPTIONS.items():
        cls = namespace.get(class_name)
        if cls and cls.__module__ == namespace['__name__']:
            for kind, names in kinds.items():
                for name in names.split():
                    cls.ALLOWED_OPTIONS[name] = allowed(
                        kind, cls.ALLOWED_OPTIONS.get(name), namespace)


def series_options(series_type):
    """Return the names of the options of a type, without those of all types."""
    names = []
    while series_type:
        parent, more = SERIES_TYPES[series_type][2:]
        names += more.split()
        series_type = parent
    return names


def extend_series(product, table, classes):
    """Add this product's series types, and the options of those that it already has."""
    kinds = {name: kind for kind, names in SERIES_OPTION_KINDS.items()
             for name in names.split()}

    def add(options, names):
        for name in names:
            options[name] = allowed(kinds[name], options.get(name), classes)

    add(table['common'], COMMON_OPTIONS.split())
    for name, (products, scripts, parent, more) in SERIES_TYPES.items():
        if name in table or product in products.split():
            options = table.setdefault(name, {})
            names = series_options(name)
            add(options, names)
            # Options for all series can be for any type
            add(table['series'], names)


# The scripts that options need, by the end of the option's path. "*" is any series type.
OPTION_SCRIPTS = [
    (r'chart\.parallelCoordinates', '/modules/parallel-coordinates.js'),
    (r'chart\.events\.drill(down|up|upall)', '/modules/drilldown.js'),
    (r'series\.data\.drilldown', '/modules/drilldown.js'),
    (r'yAxis\.resize', '/modules/drag-panes.js'),
    (r'*\.cluster', '/modules/marker-clusters.js'),
    (r'*\.dataSorting', '/modules/data-sorting.js'),
    (r'*\.label', '/modules/series-label.js'),
    (r'*\.last(Visible)?Price', '/modules/price-indicator.js'),
    (r'\w+\.pattern(Index)?', '/modules/pattern-fill.js'),
]
OPTION_SCRIPTS = [
    (re.compile(r'(^|\.)%s$' % path.replace('*', r'(series|plotOptions\.\w+)')), script)
    for path, script in OPTION_SCRIPTS]


# Series types that need a script of their own to zoom
NOT_CARTESIAN = [
    'arcdiagram', 'dependencywheel', 'funnel', 'item', 'networkgraph', 'organization',
    'packedbubble', 'pie', 'pyramid', 'sankey', 'sunburst', 'treegraph', 'variablepie', 'venn',
    'wordcloud',
]


def used_paths(value, path='', found=None):
    """Return the paths of the options that are set and not turned off, without indexes."""
    found = set() if found is None else found
    if hasattr(value, '__jsonable__'):
        value = value.__jsonable__()
    if isinstance(value, dict):
        for key, item in value.items():
            if hasattr(item, '__jsonable__'):
                item = item.__jsonable__()
            if item is None or item is False or (
                    isinstance(item, dict) and item.get('enabled') is False):
                continue
            name = '%s.%s' % (path, key) if path else str(key)
            found.add(name)
            used_paths(item, name, found)
    elif isinstance(value, (list, tuple)):
        for item in value:
            if not isinstance(item, (int, float)):
                used_paths(item, path, found)
    return found


def add_option_scripts(chart):
    """Load the scripts that the chart's options need."""
    options = dict(chart.options, series=chart.data_temp)
    paths = used_paths(options)
    for pattern, script in OPTION_SCRIPTS:
        if any(pattern.search(path) for path in paths):
            chart.add_JSsource(chart.cdn_url + script)
    if 'chart.zooming.type' in paths and any(
            chart.base_type(series.__jsonable__().get('type')) in NOT_CARTESIAN
            for series in chart.data_temp):
        chart.add_JSsource(chart.cdn_url + '/modules/non-cartesian-zoom.js')
    # Highstock and Highmaps include this one
    if 'chart.zooming.mouseWheel' in paths and chart.cdn_url + '/highcharts.js' in chart.JSsource:
        chart.add_JSsource(chart.cdn_url + '/modules/mouse-wheel-zoom.js')


def add_series_scripts(chart, series_type):
    """Load the scripts that a series type needs."""
    if series_type in STOCK_TYPES and chart.cdn_url + '/highstock.js' not in chart.JSsource:
        chart.add_JSsource(chart.cdn_url + '/modules/stock.js')
    if series_type in SERIES_TYPES:
        chart.add_JSsource([chart.cdn_url + script for script in SERIES_TYPES[series_type][1]])
