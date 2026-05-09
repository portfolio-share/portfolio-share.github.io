# 일시적 포트폴리오 공유 시스템 워크플로우 (Serverless by GitHub)

본 문서는 별도의 백엔드 서버 없이 **GitHub 생태계(Issues, Actions, Pages)**를 활용하여, 포트폴리오의 원본 링크를 숨기고 설정된 기간 동안만 접근 가능한 모음 페이지 및 임시 링크를 제공하는 시스템의 아키텍처를 정의합니다.

## 1. 시스템 개요 및 요구사항
- **목적:** 에어드랍처럼 특정 시점에 '포트폴리오 모음 페이지'를 상대방에게 공유하고, 이 모음 페이지 안의 포트폴리오들을 일시적으로만 열람할 수 있게 합니다.
- **주요 기능:**
  - **서버리스(Serverless):** 호스팅, DB, 자동화 서버 비용 $0 (완전 무료 풀스택).
  - **포트폴리오 모음 페이지 (Collection Page):** 공유 가능한 메인 페이지로, 현재 유효한 포트폴리오 목록이 표시됩니다.
  - **임시 링크 자동 만료:** GitHub Actions를 활용하여 만료 시간이 지난 포트폴리오는 자동으로 비활성화(Issue Close) 처리됩니다.
  - **원본 링크 은닉:** Viewer 페이지에서 Iframe 변환 로직(Streamlit, YouTube 처리 포함)을 통해 원본 주소를 숨깁니다.

## 2. 아키텍처 (GitHub 활용)
- **데이터베이스 (GitHub Issues):** 
  - Issue 1개가 1개의 포트폴리오 링크 데이터를 의미합니다.
  - 제목: 포트폴리오 이름
  - 본문: JSON 형태 (원본 URL, 만료 시간, 썸네일 등)
  - 상태: Open(활성), Closed(만료됨)
- **자동화 서버 (GitHub Actions):** 
  - 주기적(예: 10분마다)으로 실행되어 Open 상태인 Issue들의 만료 시간을 체크하고, 기간이 지난 Issue를 Closed 상태로 변경합니다.
- **프론트엔드 및 호스팅 (GitHub Pages):**
  - JavaScript `fetch()`를 사용하여 GitHub Issues API를 호출, 데이터를 화면에 렌더링합니다.

## 3. 화면 구성

### 3.1 포트폴리오 모음 페이지 (Collection Page - `index.html`)
- **접근:** 관리자가 다른 사람에게 전달하는 **대표 공유 링크**입니다.
- **기능:** 
  - GitHub API를 호출하여 상태가 `Open`이고 특정 라벨(예: `portfolio`)이 붙은 Issue 목록을 가져옵니다.
  - 각 포트폴리오를 트렌디한 카드 형태(Glassmorphism 등)로 나열합니다.
  - 클릭 시 `viewer.html?id=이슈번호` 로 이동합니다.

### 3.2 뷰어 화면 (Viewer - `viewer.html`)
- **기능:** 전달받은 이슈 번호로 원본 URL을 확인한 후 화면 전체를 Iframe으로 띄웁니다.
- **보안/우회:** Streamlit(`?embed=true`), YouTube(`/embed/`) 등의 자동 변환 로직이 포함됩니다.
- **만료 처리:** 만약 해당 Issue가 이미 Closed 상태이거나 없으면 에러 화면을 띄웁니다.

### 3.3 관리 (GitHub 직접 활용 또는 Admin Page)
- **링크 생성:** 관리자는 GitHub Repository의 Issues 탭에서 직접 Issue를 생성하거나, 별도의 로컬 Admin 페이지에서 GitHub Personal Access Token(PAT)을 이용해 API로 Issue를 생성합니다.

## 4. 워크플로우 (Workflow)

1. **포트폴리오 등록 (관리자)**
   - 관리자가 새 포트폴리오(Issue)를 등록합니다. (만료 시간 설정 포함)
   - Issue 상태는 `Open`이 됩니다.

2. **모음 페이지 공유 (관리자 -> 방문자)**
   - 관리자가 `username.github.io/repo` 주소(모음 페이지)를 방문자에게 전달합니다.

3. **포트폴리오 열람 (방문자)**
   - 방문자가 모음 페이지에서 유효한 포트폴리오 카드들을 봅니다.
   - 카드를 클릭하여 뷰어 화면으로 진입, Iframe으로 렌더링된 실제 포트폴리오를 확인합니다.

4. **자동 만료 (GitHub Actions 로봇)**
   - 백그라운드에서 GitHub Actions가 주기적으로 돌아가며 만료 시간이 지난 Issue를 찾아 `Close` 처리합니다.
   - Close된 포트폴리오는 모음 페이지에서 즉시 사라지며, 기존 뷰어 주소로 직접 접속해도 접근이 거부됩니다.
