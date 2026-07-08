# Pipeline Roadview

관로 도면 데이터를 지도와 로드뷰 분석에 활용하기 위한 Python 코어 라이브러리입니다.
기존 `PipelineRoadviewViewer` GUI에서 재사용 가능한 분석 로직을 분리해, SHP/DXF 관로 객체를 읽고 좌표 변환, 길이 계산, 지도 표시용 경로 생성, Kakao Local 주소 조회, Kakao Roadview HTML 생성을 독립적으로 사용할 수 있게 정리했습니다.

## 주요 기능

- SHP/DXF 파일에서 관로 객체를 읽어 `AssetFeature` 모델로 변환
- EPSG 좌표계를 WGS84 위경도로 변환
- 선형/폴리곤 지오메트리의 중간점, 길이, 지도 표시 경로 계산
- 여러 입력 파일의 객체를 색상과 출처 정보로 구분
- Kakao Local REST API를 이용한 역지오코딩
- Kakao Roadview용 단일 객체 HTML payload 생성
- 기존 GUI 앱과 분리된 테스트 가능한 코어 모듈 제공

## 폴더 구성

```text
roadview_core/
  colors.py       # 파일별 표시 색상과 대비 색상
  constants.py    # 기본 EPSG, 표시 제한, Kakao endpoint 등 상수
  geometry.py     # Shapely/pyproj 기반 지오메트리 처리
  kakao.py        # Kakao Local REST API 클라이언트
  loaders.py      # SHP/DXF 로더
  models.py       # AssetFeature 도메인 모델
  payloads.py     # 길이/속성 표시와 Roadview HTML 생성
  settings.py     # 설정 파일 파싱 및 비밀값 제거
tests/
  test_core.py
```

## 설치

Python 3.11 이상을 권장합니다.

```powershell
cd D:\Codex\pipeline_roadview
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## 사용 예시

```python
from pathlib import Path

from roadview_core.kakao import KakaoRestClient
from roadview_core.loaders import load_feature_sources
from roadview_core.payloads import build_roadview_html

features, truncated = load_feature_sources(
    paths=[Path(r"D:\data\pipe.shp")],
    epsg=5186,
    limit=2000,
)

first = features[0]

kakao = KakaoRestClient("YOUR_KAKAO_REST_KEY")
address = kakao.reverse_geocode(first.lon(), first.lat())

html = build_roadview_html(first, "YOUR_KAKAO_JAVASCRIPT_KEY")
```

## 설정과 API 키

실제 Kakao REST API 키와 JavaScript 키는 저장소에 포함하지 않습니다.
`config.example.json`은 빈 값만 가진 예시 파일이며, 실제 키는 개인 PC의 비공개 설정 파일이나 환경변수에서 관리해야 합니다.

공개 저장소에 올리지 않는 항목:

- 실제 `pipeline_roadview_viewer.config.json`
- `.env` 및 로컬 비밀 설정 파일
- worker 실행 로그와 작업 파일
- PyInstaller `build/`, `dist/` 산출물
- Python cache와 테스트 cache

## 테스트

```powershell
cd D:\Codex\pipeline_roadview
python -m pytest -q
```

현재 포함된 테스트는 색상/설정 파싱, 모델 접근자, payload 생성의 기본 동작을 확인합니다.

## 배경

원본 GUI 프로그램은 PyQt, Kakao Map/Roadview WebView, SHP/DXF 로딩, Kakao API 호출, 설정 저장 로직이 하나의 대형 파일에 섞여 있었습니다. 이 저장소는 그중 관로 로드뷰 분석에 재사용할 수 있는 코어만 분리한 첫 번째 라이브러리 버전입니다.
