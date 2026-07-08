# Pipeline Roadview Scan Report

Date: 2026-07-08
Root: `D:\Codex`
Output folder: `D:\Codex\pipeline_roadview_library`

## Level 1 Inventory

Relevant top-level files:

- `pipeline_roadview_viewer.py` - main PyQt/Kakao map and roadview app, 1,710 pure code lines.
- `PipelineRoadviewViewer.spec` - PyInstaller spec, entry script points to `D:\Codex\pipeline_roadview_viewer.py`.
- `build_pipeline_roadview_viewer_exe.py` - onefile PyInstaller builder and dependency installer.
- `pipeline_roadview_viewer.config.json` - runtime state and real Kakao keys; not copied into the library.
- `pipeline_roadview_viewer.ico` - app icon, not needed for the core library.
- `pipe_report_pivot_designer.py`, `PipePivotDesigner.spec`, pipe-report helper scripts - adjacent pipe reporting tools, not part of roadview core.

## Level 2 Inventory

Relevant direct child paths:

- `build\PipelineRoadviewViewer\warn-PipelineRoadviewViewer.txt` - PyInstaller optional import warning list.
- `build\PipelineRoadviewViewer\*.toc`, `*.pkg`, `*.pyz` - build internals, excluded.
- `dist\PipelineRoadviewViewer.exe`, `dist\PipelineRoadviewViewer.zip` - distributable app artifacts, excluded.
- `dist\PipelineRoadviewViewer\_internal\...` - bundled third-party dependencies, excluded.
- `tmp\roadview.js` - minified Kakao roadview runtime payload, excluded from the library.

## Source Structure

`pipeline_roadview_viewer.py` line map:

- 88-143: color, path, boolean, map-mode helpers.
- 147-164: `AssetFeature` model.
- 167-191: `KakaoRestClient`.
- 194-333: geometry normalization, midpoint, length, simplification, path extraction, transform.
- 336-471: SHP/DXF loading and `load_features`.
- 474-547: Qt webview bridge classes.
- 550-1168: `build_map_html`, large embedded Kakao map template.
- 1171-1254: `build_roadview_html`, compact roadview template.
- 1257-1897: `PipelineRoadviewWindow`, GUI state and event handling.
- 1900-1914: GUI event wrapper and main entry point.

## Library Boundary

Included:

- Domain model
- Color/settings helpers
- SHP/DXF geometry loading
- Feature-source annotation
- Kakao reverse geocoding client
- Roadview HTML payload builder

Excluded:

- PyQt widgets and event classes
- Main map webview class
- Large `build_map_html` JavaScript template
- Real runtime config secrets
- PyInstaller build output and bundled dependencies

## Risks

- The original file is oversized and mixes GUI, GIS loading, REST API calls, and HTML templates.
- The config file contains real API keys and should not be used as a reusable template.
- The original builder uses `pip` and PyInstaller onefile packaging; the library only defines reusable Python modules.
- `requests` is retained for compatibility with the existing app dependency set.

## Worker Results

- `w1_source_scan.result.json`: completed. Confirmed the reusable core is concentrated in model/color/settings, Kakao REST, geometry, SHP/DXF loader, and roadview payload logic; GUI and full map template should remain outside the first library cut.
- `w2_packaging_scan.result.json`: completed. Confirmed `rest_key` and `js_key` are sensitive runtime values, PyInstaller `_internal` payloads should be excluded, and `PipelineRoadviewViewer.spec` depends on `pyproj` data collection plus `PyQt5.sip`.
