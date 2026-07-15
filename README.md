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

## OpenAI Build Week 제출 메모

PipeView AI는 OpenAI Build Week의 Work & Productivity 카테고리에 맞춰 제출한 관로 현장 점검 보조 프로젝트입니다. 목표는 설계 도면이나 GIS 파일의 관로 중심선을 읽어 점검 후보 지점으로 변환하고, 좌표/주소/Roadview 컨텍스트를 빠르게 확인할 수 있게 하는 것입니다.

Codex와 GPT-5.6은 다음 작업에 사용했습니다.

- 기존 대형 Windows GUI 프로토타입에서 재사용 가능한 Python 코어 경계를 찾고 분리했습니다.
- SHP/DXF 로더, 좌표 변환, 길이/중간점 계산, Kakao Local API 래퍼, Kakao Roadview HTML payload 생성을 독립 모듈로 정리했습니다.
- 공개 저장소에 올려도 되는 파일과 제외해야 하는 Kakao 키/로컬 로그/빌드 산출물을 구분했습니다.
- 테스트 가능한 최소 라이브러리 형태로 패키징하고 `pytest` 기반 기본 검증을 추가했습니다.

심사자는 아래 순서로 동작을 확인할 수 있습니다.

```powershell
git clone https://github.com/kdhchgo-bit/pipeline_roadview.git
cd pipeline_roadview
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
python -m pytest -q
```

Kakao reverse geocoding과 Roadview HTML 생성을 실제 지도 서비스에 연결하려면 개인 Kakao REST API 키와 JavaScript 키가 필요합니다. 공개 저장소에는 실제 키를 포함하지 않으며, `config.example.json`을 안전한 설정 템플릿으로 사용합니다.
