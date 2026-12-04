# City map staging / 도시 지도 준비

`python3 tools/prepare_city.py world.json raw-osm.osm.gz new-stage`

This new optional module prepares a copied engine's input from existing OSM XML gzip data. It validates the world bounds, preserves the original tags, produces tools/site.json and a data provenance report, and refuses to overwrite an existing directory. It needs Python 3.9+ and the standard library only. It does not fetch DEM, verify individual building heights, build a 3D map, or deploy a city.

다음에는 검증된 원본 엔진을 별도 폴더에 복사하고 실제 고도 자료를 확보하여 지도 생성 도구를 실행한다. 원자료 범위가 명시되어 있지 않으면 실제 범위를 별도로 검증한다. 추정 높이와 실제 확인 높이는 분리한다. 용암동의 기존 배포는 새 판의 브라우저 검증 이전에 교체하지 않는다.

Retain OSM attribution and per-source evidence. Test this tool on a small controlled OSM fixture before processing a large city. No execution or real-world conversion has been verified by this commit.
