# Road evidence / 도로 근거

Run `python tools/road_evidence.py STAGE` after the copied converter has created campus.json. This optional tool joins road and waterway lines with the preserved OSM ways by exact ordered projected geometry, type and name. An ambiguous, incomplete or unmatched line remains in the map without an invented identifier. The existing map geometry, road type and tunnel flag are unchanged.

The `road_evidence` field records the OSM way ID and original allowed tags. `data/road-evidence.json` reports coverage. Missing tags are unknown. The presence of bridge/layer/width/lanes tags is not verified bridge deck geometry, surveyed dimensions or a permission to enter. Do not infer private access, elevation or legal traffic rules from this step. OSM data retains ODbL attribution.

복제한 지도 변환기 실행 후 사용한다. 실제 OSM 원자료와 정확하게 일치하는 선에만 way ID 및 교량, 터널, 층위, 폭, 차로 수, 보행로, 노면 등 원본 태그를 추가한다. 겹치는 후보가 있거나 원자료가 불완전하면 미확인으로 남긴다. 기존 도로 좌표와 지형은 변경하지 않는다. 태그가 없다고 교량이나 보행로가 없다는 뜻은 아니다. 교량 상판 높이, 실제 폭, 통행 가능 여부는 별도 검증한다.

Test: `python -m unittest discover -s tests`. Fixtures cover exact joins, preservation, ambiguous matches, reversed direction and incomplete nodes. Actual coverage must be checked in a real-map run.
