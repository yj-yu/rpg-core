# RPG Core agent guide / 공용 모듈 작업 기준

Keep modules optional and independently testable. Read README.md, docs/CITY-STAGING.md and HANDOFF.md. Preserve geographic provenance, source licenses and secrets. Do not modify university games. Use controlled fixtures for unit tests and distinguish them from real DEM or browser tests. Commit without force push.

공용 모듈은 독립적으로 검사하고 기존 게임에 필수 의존성을 만들지 않는다. 원자료, 출처, 라이선스 및 검증 결과를 보존한다.

## 필수 개발 원칙: Copy first, adapt second
새 기능이나 세계를 구현하기 전에 [docs/COPY-FIRST.md](docs/COPY-FIRST.md)를 읽는다. 기존 엔진, 공용 시스템, 검증된 기능과 에셋을 먼저 조사하고 복제한다. 지역별 설정과 필요한 연결부만 수정한다. 기존 기능의 중복 구현 및 불필요한 엔진 재작성 금지. 재사용 불가 시 원본 SHA, 이유, 최소 수정 범위와 테스트를 HANDOFF.md에 기록한다. 검증된 공통 개선은 호환 저장소에 선택적으로 공유한다. 기존 저장소 구조와 보호 영역을 유지한다. 정상 main 커밋과 배포 검증을 따른다.

Mandatory: read docs/COPY-FIRST.md before implementing new worlds or shared systems. Reuse verified code first; adapt only local data and necessary interfaces. No duplicate engines or mandatory core extraction. Preserve local and protected code, compatibility and independent deployment.
