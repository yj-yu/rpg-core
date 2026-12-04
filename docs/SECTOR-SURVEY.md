# Sector survey / 구역별 도로·건물 조사

Run `node tools/sector_survey.cjs SOURCE.geojson WORLD.json SOURCE_REVISION NEW_OUTPUT.json` (Node 18+, no dependencies). Fixtures: `node tests/sector_survey.test.cjs`. Optional source review planner; not a renderer or replacement for the original MIT reconstruction skill's audit_map.py. Reuses the preserved Yongam GeoJSON format and WORLD manifest. Output refuses to overwrite an existing file.

250 m grid, one representative sector per source object, clipped road length, source height/lane/width/sidewalk/surface tags and bridge/tunnel/layered way inspection candidates. Building selection uses conservative bounding boxes. Strict interior line intersections are not proof of grade separation, connectivity, passability or actual deck elevations. No source geometry overwritten, no scene or photographic coverage claimed.

한국어: 실제 지물 ID를 유지하며 250m 구역별 조사 계획을 만든다. 모든 항목은 미관찰 상태이며 도로 양방향 접근과 횡단면, 건물 외벽, 층수와 포장 근거를 별도로 검증한다. 입체교차 후보는 비교 위치일 뿐 실제 교량 높이와 통행 가능성을 추정하지 않는다. 이전·이후 게임 캡처와 실제 사진 출처·날짜·방향은 원본 스킬의 검토 기록에 남긴다.

Source example: https://github.com/yj-yu/yongam-rpg/blob/1588e8960160b70a442c48a4be0820ffdb000033/data/world.geojson (© OpenStreetMap contributors, ODbL). [NGII precision road map](https://www.data.go.kr/data/15059912/fileData.do) is KOGL Type 1; local coverage/download unverified. [Cheongju intersection traffic dataset](https://www.data.go.kr/data/15040832/fileData.do) lists directional lane observations: dated intersection evidence, not whole-street lane counts. [Road status SHP](https://www.data.go.kr/data/15125057/fileData.do) is KOGL Type 4 (no derivatives/commercial use); do not import it into the modifiable open world. No official data rows or street imagery acquired this round.
