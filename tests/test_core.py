from pathlib import Path

from roadview_core.colors import contrast_text_color, default_color_for_path, normalize_hex_color
from roadview_core.models import AssetFeature
from roadview_core.payloads import attributes_to_text, build_roadview_html, format_length
from roadview_core.settings import ViewerSettings, normalize_map_mode, setting_bool


def test_color_helpers_when_invalid_or_dark_input() -> None:
    assert normalize_hex_color("#AABBCC") == "#aabbcc"
    assert normalize_hex_color("bad", "#123456") == "#123456"
    assert contrast_text_color("#000000") == "#ffffff"
    assert contrast_text_color("#ffffff") == "#111111"
    assert default_color_for_path(Path("sample.shp")).startswith("#")


def test_settings_parse_when_raw_values_are_strings() -> None:
    settings = ViewerSettings.from_mapping(
        {
            "last_files": ["a.shp", ""],
            "epsg": "5181",
            "max_objects": "25",
            "show_map_markers": "off",
            "address_box_scale": "250",
            "map_mode": "satellite",
            "file_colors": {"a.shp": "#ff0000"},
        }
    )
    assert settings.last_files == ("a.shp",)
    assert settings.epsg == 5181
    assert settings.max_objects == 25
    assert settings.show_map_markers is False
    assert settings.address_box_scale == 200
    assert settings.map_mode == "skyview"
    assert normalize_map_mode("road") == "roadmap"
    assert setting_bool("yes", False) is True


def test_payload_helpers_when_feature_is_ready() -> None:
    feature = AssetFeature(
        object_id="F1",
        geometry_type="LineString",
        midpoint=(37.5, 127.1),
        length_m=1530.0,
        attributes={"layer": "PIPE", "count": 3},
        label="Main",
    )
    assert feature.lat() == 37.5
    assert feature.lon() == 127.1
    assert format_length(feature.length_m) == "1.53 km"
    assert "layer: PIPE" in attributes_to_text(feature.attributes)
    html = build_roadview_html(feature, "abc 123")
    assert "abc%20123" in html
    assert "new kakao.maps.LatLng(37.5, 127.1)" in html
