# DEM acquisition / 실제 고도 확보

Install Python 3.9+ and Pillow (`python3 -m pip install Pillow`). Run `python3 tools/fetch_dem.py STAGE` after `prepare_city.py`. It downloads only the Mapzen Terrarium z15 tiles covering the configured bbox; preserves URL, bytes and SHA-256; verifies 256x256 PNGs; refuses more than 64 tiles. A failure does not produce a complete provenance report. Retain the original DEM data and attribution, and do not claim surveyed height accuracy. This does not run the game engine.

단위 검사: `python3 -m unittest discover -s tests` (Pillow 필요). 합성 테스트 타일은 실제 지형이 아니다. 실제 타일을 확보한 뒤 원본 엔진의 지도 빌더를 실행하고 지형 범위와 건물, 도로, 출발점을 검증한다.
