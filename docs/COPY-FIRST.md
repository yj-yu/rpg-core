# ETAVERSE 개발 원칙: Copy first, adapt second

이 문서는 대학, 도시, 마을 및 기타 RPG를 새로 만들거나 기존 세계를 개선하는 모든 개발 에이전트의 필수 작업 기준이다.

## 1. 기존 구현 우선 (필수)
- 새 저장소가 필요해도 새 엔진이 필요한 것은 아니다. 기존 장소 저장소가 있으면 그 저장소를 개선한다.
- 코드를 작성하기 전에 현재 프로젝트의 AGENTS.md, CLAUDE.md, HANDOFF.md, 템플릿 및 관련 관악/KAIST/POSTECH 등 검증된 구현을 조사한다. 기존 기능과 필요한 기능의 차이를 기록한다.
- 대학은 univ-rpg-template, 도시/마을은 world-rpg-template의 검증된 버전을 기본으로 복제한다. 원본 접근이 막히면 권한 있는 전송이나 검증된 공개 호환판을 이용한다. 접근 실패를 새 엔진을 처음부터 만드는 이유로 삼지 않는다.
- 렌더러, 이동/카메라, 충돌, 차량 및 조작, UI/메뉴, 모바일 조이스틱, 지도/미니맵, 날씨/시간/조명/자연, NPC, 퀘스트, 저장, 멀티플레이, 여행, 사진과 기여 기능은 이미 있는 코드와 에셋을 우선 재사용한다. 빠진 기능은 검증된 모듈을 복제하고 필요한 연결부만 수정한다.
- 지역별 지도, 좌표, 지형, 건물, 상가, 문화, 스토리와 설정은 해당 지역의 실제 자료에 맞춰 교체한다. 학교 전용 콘텐츠를 다른 세계에 무단 이식하지 않는다.

## 2. 중복 구현 금지 및 예외
- 기존 기능이 있는데 다른 이름으로 동일한 엔진, API, 데이터 포맷, 이동/UI 시스템 또는 대체 모듈을 새로 만들지 않는다. 불필요한 리팩터링, 대규모 교체, 의존성 강제 통합도 금지한다.
- 재사용을 검토했는데 실제로 해결할 수 없는 호환성, 성능, 안전 또는 라이선스 문제가 있는 경우에만 최소한의 새 구현을 허용한다. HANDOFF에 검토한 원본 파일/커밋, 재사용 불가 이유, 변경 범위와 검증 계획을 기록한다. 엔진 전체의 교체나 기존 호환 규격 변경은 별도의 명시적 승인 없이는 진행하지 않는다.
- 새로 개발한 범용 기능은 독립 테스트 가능한 단위로 RPG Core 또는 해당 템플릿에 축적하고, 호환되는 저장소에 선택적으로 복제한다. 각 게임은 독립 실행 및 배포 상태를 유지한다. RPG Core를 강제 런타임 의존성으로 만들지 않는다.

## 3. 공유와 검증
- 기존 코드의 출처, 검토한 SHA, 라이선스, 복제 파일과 지역별 수정 내용을 남긴다. 사용자 비공개 자료나 토큰을 다른 저장소로 옮기지 않는다.
- 기존 저장 키, 지도 좌표, 에셋, API, 멀티플레이 규격, 배포 URL과 지역별 설정을 보존한다. 특정 담당 영역의 별도 수정 금지는 해제한다. 병행 작업은 최신 변경과 충돌하지 않도록 조율하며, 필요한 개선은 검증 후 반영한다.
- 일반 버그는 공통 구현을 먼저 고친 뒤 호환성을 확인하여 각 게임에 작은 패치를 적용한다. 로컬 변경을 통째로 덮어쓰지 않고, 검증되지 않은 패치를 일괄 배포하지 않는다.
- 실제 조작, 데스크톱/모바일, 기존 기능 회귀 검사와 빌드 확인 후 정상 main 커밋 및 Pages 검증. force push 금지. 검사 실패 시 기존 공개판을 보존한다.
- 지도/건물/도로 작업은 real-world-reconstruction 스킬에 따라 실제 근거, 허가된 에셋, 전후 비교와 미검증 범위를 기록한다.

## 작업 시작 체크 (HANDOFF에 기록)
1. 기존 기능을 찾은 저장소/파일/검토 SHA는?
2. 복제할 기능, 수정할 지역별 설정, 유지할 기존 호환 규격은?
3. 새 코드가 필요한 이유는? 기존 코드나 작은 어댑터로 해결할 수 없는가?
4. 실제 게임에서 어떤 회귀 테스트로 확인했는가? 적용할 다른 호환 세계는?
5. 실제 main 커밋과 배포 검증 결과는?

## English mandatory rule
Reuse working code first, adapt only the necessary local configuration and interfaces, and add new code only for a demonstrated gap. Search existing repositories and pinned templates before implementation. Never rebuild an equivalent renderer, movement, camera, vehicle, UI, weather, map, save or multiplayer system just because a new world is requested. If reuse is blocked, document the reviewed source revision, exact reason and smallest compatible adapter; preserve the public release. A full engine replacement or breaking compatibility change needs explicit approval. Keep games independently runnable, preserve local/protected code, licenses and secrets, and selectively share proven fixes through reviewed copies from the templates or optional RPG Core. Test the receiving game, then commit to main without force and verify deployment. Record evidence and limitations in HANDOFF.md.
