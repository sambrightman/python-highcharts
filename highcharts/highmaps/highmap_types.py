# -*- coding: UTF-8 -*-
from past.builtins import basestring
import json, datetime
from ..definitions import extend_series
from ..passthrough import plain, warn, warn_unknown
from .common import Formatter, Events, Position, ContextButton, Options3d, ResetZoomButton, DrillUpButton, Labels, \
    Marker, Point, States, Tooltip, Title, JSfunction, RawJavaScriptText, MapObject, ColorObject, CSSObject, SVGObject, \
    CommonObject, ArrayObject

PLOT_OPTION_ALLOWED_ARGS = {
  "common": {
    "animation": bool,
    "color": (ColorObject, basestring, dict),
    "cursor": basestring,
    "dataLabels": (Labels, dict),
    "enableMouseTracking": bool,
    "events": (Events, dict),
    "id": basestring,
    "index": [float, int],
    "marker": (Marker, dict),
    "name": [basestring, int, float],
    "point": (Point, dict),
    "selected": bool,
    "showCheckbox": bool,
    "showInLegend": bool,
    "states": (States, dict),
    "stickyTracking": bool,
    "tooltip": (Tooltip, dict),
    "visible": bool,
    "xAxis": [int, basestring],
    "yAxis": [int, basestring],
    "zIndex": int,
    },
  "heatmap": {
    "allowPointSelect": bool,
    "boostBlending": basestring,
    "boostThreshold": int,
    "borderColor": (ColorObject, basestring, dict),
    "borderWidth": [int, float, basestring],
    "colsize": int,
    "legendIndex": [int, float],
    "rowsize": int,
    "mapData": (MapObject, list, dict, basestring),
    "negativeColor": (ColorObject, basestring, dict),
    "nullColor": (ColorObject, basestring, dict),
    "shadow": [bool, dict], #shadow object
  },
  "series": {
    "allowPointSelect": bool,
    "boostBlending": basestring,
    "boostThreshold": int,
    "borderColor": (ColorObject, basestring, dict),
    "borderWidth": [int, float, basestring],
    "connectEnds": bool,
    "connectNulls": bool,
    "cropThreshold": int,
    "dashStyle": basestring,
    "lineWidth": int,
    "marker": (Marker, dict),
    "negativeColor": (ColorObject, basestring, dict),
    "nullColor": (ColorObject, basestring, dict),
    "pointInterval": int,
    "pointPlacement": [basestring, int, float],
    "pointStart": [int,basestring,datetime.datetime],
    "shadow": [bool, dict],
    "stacking": basestring,
    "turboThreshold": int,
  },
  "map": {
    "allAreas": bool,
    "allowPointSelect": bool,
    "boostBlending": basestring,
    "boostThreshold": int,
    "borderColor": (ColorObject, basestring, dict),
    "borderWidth": [int, float, basestring],
    "dashStyle": basestring,
    "joinBy": [basestring, list],
    "legendIndex": [int, float],
    "mapData": (MapObject, list, dict, basestring),
    "negativeColor": (ColorObject, basestring, dict),
    "nullColor": (ColorObject, basestring, dict),
    "shadow": [bool, dict],
  },
  "mapbubble": {
    "allAreas": bool,
    "allowPointSelect": bool,
    "boostBlending": basestring,
    "boostThreshold": int,
    "borderColor": (ColorObject, basestring, dict),
    "borderWidth": [int, float, basestring],
    "displayNegative": bool,
    "joinBy": [basestring, list],
    "legendIndex": [int, float],
    "mapData": (MapObject, list, dict, basestring),
    "maxSize": [basestring, int],
    "minSize": [basestring, int],
    "shadow": [bool, dict],
    "sizeBy": basestring,
    "zMax": int,
    "zMin": int,
    "zThreshold": [int, float],
  },
  "mapline": {
    "allAreas": bool,
    "allowPointSelect": bool,
    "boostBlending": basestring,
    "boostThreshold": int,
    "dashStyle": basestring,
    "fillColor": (ColorObject, basestring, dict),
    "joinBy": [basestring, list],
    "legendIndex": [int, float],
    "lineWidth": [int, float],
    "mapData": (MapObject, list, dict, basestring),
    "maxSize": [basestring, int],
    "minSize": [basestring, int],
    "negativeColor": (ColorObject, basestring, dict),
    "shadow": [bool, dict],
    "sizeBy": basestring,
    "zMax": int,
    "zMin": int,
    "zThreshold": [int, float],
  },
  "mappoint": {
    "boostBlending": basestring,
    "boostThreshold": int,
    "legendIndex": [int, float],
    "mapData": (MapObject, list, dict, basestring),
    "negativeColor": (ColorObject, basestring, dict),
  },
}

DATA_SERIES_ALLOWED_OPTIONS = {
    "color": (ColorObject, basestring, dict),
    "dataLabels": (Labels, dict),
    "dataParser": NotImplemented,
    "dataURL": NotImplemented,
    "drilldown": basestring,
    "events": (Events, dict),
    "high": [int, float],
    "id": basestring,
    "index": int,
    "legendIndex": int,
    "lat": [float, int],
    "lon": [float, int],
    "labelrank": [int, float],
    "middleX": [int, float],
    "middleY": [int, float],
    "name": [basestring, int, float],
    "path": basestring,
    "value": [int, float, list],
    "x": [int, float],
    "y": [int, float],
    "z": [float, int],
    "xAxis": int,
    "yAxis": int,
}

DEFAULT_OPTIONS = {

}

class OptionTypeError(Exception):

    def __init__(self, *args):
        self.args = args


class SeriesOptions(object):
    """Class for plotOptions"""

    # Everything in __dict__ is written to the page, so keep this out of it
    __slots__ = ('suppress_errors', '__dict__', '__weakref__')

    def __init__(self, series_type="map", suppress_errors=False, **kwargs):
        self.load_defaults(series_type)
        self.suppress_errors = suppress_errors
        self.process_kwargs(kwargs, series_type=series_type)

    @staticmethod
    def __validate_options__(k, v, ov):
        if isinstance(ov,list):
            return isinstance(v, tuple(ov))
        else:
          if ov == NotImplemented: raise OptionTypeError("Option Type Currently Not Supported: %s" % (k,))
          if isinstance(v,ov): return True
          else: return False

    def __options__(self):
        return self.__dict__

    def __jsonable__(self):
        return self.__dict__

    def __display_options__(self):
        print(json.dumps(self.__options__(),indent=4,sort_keys=True))

    def update(self,series_type, **kwargs):
        allowed_args = PLOT_OPTION_ALLOWED_ARGS[series_type]
        allowed_args.update(PLOT_OPTION_ALLOWED_ARGS["common"])

        for k, v in kwargs.items():
            if k in allowed_args:
                if v is None:
                    self.__dict__[k] = None
                elif k == "dataLabels" and isinstance(v, list):
                    self.__dict__[k] = [Labels(**label) for label in v]
                elif SeriesOptions.__validate_options__(k,v,allowed_args[k]):
                    if isinstance(allowed_args[k], tuple) and isinstance(allowed_args[k][0](), CommonObject):
                        # re-construct input dict with existing options in objects
                        if self.__getattr__(k):
                            if isinstance(v, dict):
                                self.__options__()[k].update(v)
                            else:
                                self.__options__()[k].__options__().update(v)
                        else:
                            self.__options__().update({k:allowed_args[k][0](**v)})

                    elif isinstance(allowed_args[k], tuple) and isinstance(allowed_args[k][0](), ArrayObject):
                        # update array
                        for item in [v] if isinstance(v, dict) else v:
                            if self.__getattr__(k):
                                self.__dict__[k].update(item)
                            else:
                                self.__dict__[k] = allowed_args[k][0](**item)

                    elif isinstance(allowed_args[k], tuple) and \
                        (isinstance(allowed_args[k][0](), CSSObject) or isinstance(allowed_args[k][0](), SVGObject)):
                        if self.__getattr__(k):
                            for key, value in v.items():
                                self.__dict__[k].__options__().update({key:value})
                        else:
                            self.__dict__.update({k:allowed_args[k][0](**v)})

                        v = self.__dict__[k].__options__()
                        # upating object
                        if isinstance(v, dict):
                            self.__dict__.update({k:allowed_args[k][0](**v)})
                        else:
                            self.__dict__.update({k:allowed_args[k][0](v)})

                    elif isinstance(allowed_args[k], tuple) and (isinstance(allowed_args[k][0](), JSfunction) or \
                        isinstance(allowed_args[k][0](), Formatter) or isinstance(allowed_args[k][0](), ColorObject)):
                        if isinstance(v, dict):
                            self.__dict__.update({k:allowed_args[k][0](**v)})
                        else:
                            self.__dict__.update({k:allowed_args[k][0](v)})
                    else:
                        self.__dict__.update({k:plain(v, RawJavaScriptText)})
                elif not self.suppress_errors:
                    warn('Option ignored, as its type is not supported: %s' % k)


    def process_kwargs(self, kwargs, series_type):
        allowed_args = PLOT_OPTION_ALLOWED_ARGS[series_type]
        allowed_args.update(PLOT_OPTION_ALLOWED_ARGS["common"])

        for k, v in kwargs.items():
            if k in allowed_args:
                if v is None:
                    self.__dict__[k] = None
                elif k == "dataLabels" and isinstance(v, list):
                    self.__dict__[k] = [Labels(**label) for label in v]
                elif SeriesOptions.__validate_options__(k,v,allowed_args[k]):
                    if isinstance(allowed_args[k], tuple):
                        if allowed_args[k][0] is MapObject and not isinstance(v, MapObject):
                            self.__dict__.update({k:MapObject(v)})
                        elif isinstance(v, dict):
                            self.__dict__.update({k:allowed_args[k][0](**v)})
                        elif isinstance(v, list):
                            if not v:
                                self.__dict__[k] = []
                            elif len(v) == 1:
                                self.__dict__.update({k:allowed_args[k][0](**v[0])})
                            else:
                                self.__dict__.update({k:allowed_args[k][0](**v[0])})
                                for item in v[1:]:
                                    self.__dict__[k].update(item)
                        elif isinstance(v, CommonObject) or isinstance(v, ArrayObject) or \
                            isinstance(v, CSSObject) or isinstance(v, SVGObject) or isinstance(v, ColorObject) or \
                            isinstance(v, JSfunction) or isinstance(v, Formatter) or isinstance(v, datetime.datetime):
                            self.__dict__.update({k:v})
                        else:
                            self.__dict__.update({k:allowed_args[k][0](v)})
                    else:
                        self.__dict__.update({k:plain(v, RawJavaScriptText)})
                else:
                    print(k,v)
                    if not self.suppress_errors:
                        raise OptionTypeError("Option Type Mismatch: Expected: %s" % (allowed_args[k],))

    def load_defaults(self, series_type):
        self.process_kwargs(DEFAULT_OPTIONS.get(series_type,{}),series_type)

    def __getattr__(self, item):
        if self.__dict__.get(item) in (None, []):
            return None # Attribute Not Set
        else:
            return True


class Series(object):
    """Series class for input data """

    def __init__(self, data, series_type="line", suppress_errors=False, **kwargs):
        if series_type not in PLOT_OPTION_ALLOWED_ARGS:
            raise OptionTypeError("Series type not supported: %s" % series_type)

        # List of dictionaries. Each dict contains data and properties,
        # which need to handle before construct the object for series
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    for k, v in item.items():
                        if k in DATA_SERIES_ALLOWED_OPTIONS:
                            if v is None:
                                pass
                            elif k == "dataLabels" and isinstance(v, list):
                                item[k] = [Labels(**label) for label in v]
                            elif SeriesOptions.__validate_options__(k,v,DATA_SERIES_ALLOWED_OPTIONS[k]):
                                if isinstance(DATA_SERIES_ALLOWED_OPTIONS[k], tuple):
                                    if isinstance(v, dict):
                                        item.update({k:DATA_SERIES_ALLOWED_OPTIONS[k][0](**v)})
                                    elif isinstance(v, datetime.datetime):
                                        item.update({k:v})
                                    else:
                                        item.update({k:DATA_SERIES_ALLOWED_OPTIONS[k][0](v)})
                                else:
                                    item.update({k:v})

        self.__dict__.update({
          "data": data,
          "type": series_type,
          })

        if not suppress_errors:
            warn_unknown(series_type, kwargs, DATA_SERIES_ALLOWED_OPTIONS,
                         PLOT_OPTION_ALLOWED_ARGS["common"], PLOT_OPTION_ALLOWED_ARGS.get(series_type, {}))

        # Series propertie can be input as kwargs, which is handled here
        for k, v in kwargs.items():
            if k in DATA_SERIES_ALLOWED_OPTIONS:
                if v is None:
                    self.__dict__[k] = None
                elif k == "dataLabels" and isinstance(v, list):
                    self.__dict__[k] = [Labels(**label) for label in v]
                elif SeriesOptions.__validate_options__(k,v,DATA_SERIES_ALLOWED_OPTIONS[k]):
                    if isinstance(DATA_SERIES_ALLOWED_OPTIONS[k], tuple):
                        if isinstance(v, dict):
                            self.__dict__.update({k:DATA_SERIES_ALLOWED_OPTIONS[k][0](**v)})
                        elif isinstance(v, datetime.datetime):
                            self.__dict__.update({k:v})
                        else:
                            self.__dict__.update({k:DATA_SERIES_ALLOWED_OPTIONS[k][0](v)})
                    else:
                        self.__dict__.update({k:plain(v, RawJavaScriptText)})
                else:
                    if not suppress_errors:
                        raise OptionTypeError("Option Type Mismatch: Expected: %s" % (DATA_SERIES_ALLOWED_OPTIONS[k],))

    def __jsonable__(self):
        return self.__dict__

    def __options__(self):
        return self.__dict__


extend_series('Highmaps', PLOT_OPTION_ALLOWED_ARGS, globals())
