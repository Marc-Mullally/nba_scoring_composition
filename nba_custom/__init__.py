"""Custom Dash/React scoring visualization (no Plotly or npm required)."""
from dash.development.base_component import Component

<<<<<<< HEAD
__version__ = "0.1.0"
=======
__version__ = "0.0.1"
>>>>>>> main

_js_dist = [{"relative_package_path": "scoring_component.js", "namespace": "nba_custom"}]


class ScoringComposition(Component):
    _namespace = "nba_custom"
    _type = "ScoringComposition"
    _prop_names = ["id", "data", "selectedTeam", "clickedTeam", "className", "style"]
    _valid_wildcard_attributes = []
    _available_properties = _prop_names
    _available_wildcard_properties = []
    _js_dist = _js_dist

    def __init__(self, id=None, data=None, selectedTeam="ALL", clickedTeam=None,
                 className=None, style=None, **kwargs):
        super().__init__(id=id, data=[] if data is None else data,
                         selectedTeam=selectedTeam, clickedTeam=clickedTeam,
                         className=className, style=style, **kwargs)


__all__ = ["ScoringComposition"]
