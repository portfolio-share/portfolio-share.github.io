# Module & Architecture Records

이 문서는 프로젝트의 핵심 결정 사항, 잘 작동하는 기술 및 모듈화된 기능을 시간순으로 기록하고 유지하는 용도입니다.

## [2026-05-10 02:54] 서버리스 아키텍처 및 모음 페이지(Collection Page) 도입
- **내용**: 로컬 기반의 Flask + SQLite 백엔드 구조를 폐기하고, 참고자료(20260403-참고자료-서버없이-백엔드서비스만들기.pdf)의 내용을 바탕으로 **GitHub 생태계(Issues + Actions + Pages)**를 백엔드로 활용하는 서버리스(Serverless) 구조로 전면 개편함.
- **핵심 모듈/결정사항**:
  1. **모음 페이지(Collection Page) 생성**: 관리자 전용 링크가 아닌, 에어드랍 등으로 누구나 전달받아 여러 포트폴리오를 한 번에 볼 수 있는 퍼블릭 공유 페이지(`index.html`) 제작.
  2. **GitHub Issues = DB**: 각 포트폴리오 정보를 Issue로 등록(제목, URL, 만료시간).
  3. **GitHub Actions = 자동 만료 봇**: 만료 시간이 지난 Issue를 찾아 자동으로 Close 상태로 변경하여 페이지에서 숨김 처리.
  4. **GitHub API (fetch)**: 프론트엔드에서 `https://api.github.com/repos/{owner}/{repo}/issues` 를 호출하여 실시간으로 활성화된(Open) 포트폴리오만 렌더링.
  5. **Iframe 우회 로직 유지**: Streamlit(`?embed=true`) 및 YouTube 자동 변환 로직은 뷰어(`viewer.html`)에 그대로 적용하여 원본 링크 은닉 유지.
