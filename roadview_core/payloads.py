"""Presentation payload helpers for roadview analysis outputs."""

from html import escape
from urllib.parse import quote

from collections.abc import Mapping

from roadview_core.json_types import JsonValue
from roadview_core.models import AssetFeature


def format_length(length_m: float) -> str:
    """Format meters into the viewer's human-readable length label."""
    if length_m <= 0:
        return "-"
    if length_m < 1000:
        return f"{length_m:.0f} m"
    return f"{length_m / 1000:.2f} km"


def attributes_to_text(attributes: Mapping[str, JsonValue]) -> str:
    """Format feature attributes as key-value lines."""
    lines: list[str] = []
    for key, value in attributes.items():
        if key == "geometry":
            continue
        value_str = "" if value is None else str(value)
        lines.append(f"{key}: {value_str}")
    return "\n".join(lines) or "-"


def build_roadview_html(feature: AssetFeature, js_key: str) -> str:
    """Build a standalone Kakao Roadview HTML document for one feature."""
    escaped_key = quote(js_key.strip(), safe="")
    lat = feature.lat()
    lon = feature.lon()
    title = escape(feature.label or feature.object_id)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8" />
  <title>{title}</title>
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: #000;
    }}
    #rv {{
      position: fixed;
      inset: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
    }}
    #rv a,
    #rv button,
    #rv [role="button"],
    #rv [class*="control" i],
    #rv [class*="arrow" i],
    #rv [class*="navigation" i],
    #rv [class*="nav" i],
    #rv [id*="control" i],
    #rv [id*="arrow" i],
    #rv [id*="navigation" i],
    #rv [id*="nav" i] {{
      display: none !important;
      opacity: 0 !important;
      pointer-events: none !important;
    }}
  </style>
  <script src="https://dapi.kakao.com/v2/maps/sdk.js?appkey={escaped_key}&libraries=services"></script>
</head>
<body>
  <div id="rv"></div>
  <script>
    const container = document.getElementById('rv');
    const roadview = new kakao.maps.Roadview(container);
    const roadviewClient = new kakao.maps.RoadviewClient();
    const position = new kakao.maps.LatLng({lat}, {lon});

    function hideRoadviewUi() {{
      const nodes = container.querySelectorAll('*');
      nodes.forEach(function(node) {{
        if (!(node instanceof HTMLElement)) return;
        const rect = node.getBoundingClientRect();
        const style = window.getComputedStyle(node);
        const text = (node.textContent || '').trim();
        const name = `${{node.className || ''}} ${{node.id || ''}} ${{node.getAttribute('title') || ''}} ${{node.getAttribute('aria-label') || ''}}`.toLowerCase();
        const isExplicitUi = /control|arrow|navigation|nav|button|zoom|close|label|copyright|logo/.test(name);
        const isSmallClickable = style.cursor === 'pointer' && rect.width <= 180 && rect.height <= 180;
        const isTextOverlay = text && rect.width <= 260 && rect.height <= 120;
        if (node.tagName === 'A' || node.tagName === 'BUTTON' || isExplicitUi || isSmallClickable || isTextOverlay) {{
          node.style.setProperty('display', 'none', 'important');
          node.style.setProperty('opacity', '0', 'important');
          node.style.setProperty('pointer-events', 'none', 'important');
        }}
      }});
    }}

    const observer = new MutationObserver(hideRoadviewUi);
    observer.observe(container, {{ childList: true, subtree: true, attributes: true }});
    window.setInterval(hideRoadviewUi, 500);

    roadviewClient.getNearestPanoId(position, 100, function(panoId) {{
      if (panoId) {{
        roadview.setPanoId(panoId, position);
        window.setTimeout(hideRoadviewUi, 300);
        window.setTimeout(hideRoadviewUi, 1000);
      }} else {{
        container.innerHTML = '';
      }}
    }});
  </script>
</body>
</html>
"""
