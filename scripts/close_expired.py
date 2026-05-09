import os
import json
import urllib.request
from datetime import datetime, timezone

# GitHub Actions 환경에서 자동으로 주어지는 토큰과 저장소 정보
GITHUB_TOKEN = os.environ.get('GITHUB_TOKEN')
GITHUB_REPOSITORY = os.environ.get('GITHUB_REPOSITORY') # e.g., "portfolio-share/portfolio-share.github.io"

if not GITHUB_TOKEN or not GITHUB_REPOSITORY:
    print("Missing GITHUB_TOKEN or GITHUB_REPOSITORY environment variable.")
    exit(1)

API_URL = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/issues?state=open&labels=portfolio"

def fetch_open_issues():
    req = urllib.request.Request(API_URL)
    req.add_header('Authorization', f'token {GITHUB_TOKEN}')
    req.add_header('Accept', 'application/vnd.github.v3+json')
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read())
    except Exception as e:
        print(f"Failed to fetch issues: {e}")
        return []

def close_issue(issue_number):
    url = f"https://api.github.com/repos/{GITHUB_REPOSITORY}/issues/{issue_number}"
    req = urllib.request.Request(url, method='PATCH')
    req.add_header('Authorization', f'token {GITHUB_TOKEN}')
    req.add_header('Accept', 'application/vnd.github.v3+json')
    req.add_header('Content-Type', 'application/json')
    data = json.dumps({"state": "closed"}).encode('utf-8')
    try:
        with urllib.request.urlopen(req, data=data) as response:
            print(f"Successfully closed issue #{issue_number}")
    except Exception as e:
        print(f"Failed to close issue #{issue_number}: {e}")

def main():
    issues = fetch_open_issues()
    now = datetime.now(timezone.utc)
    print(f"Checking {len(issues)} open issues at {now.isoformat()}...")

    for issue in issues:
        body = issue.get('body', '')
        if not body:
            continue
            
        try:
            # Markdown 백틱 제거 후 파싱
            clean_body = body.replace('```json', '').replace('```', '').strip()
            data = json.loads(clean_body)
            expires_at_str = data.get('expires_at')
            
            if not expires_at_str:
                continue
                
            # ISO 8601 형식(Z 포함)의 날짜 파싱
            expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
            
            if now > expires_at:
                print(f"Issue #{issue['number']} ({issue['title']}) is expired. Closing...")
                close_issue(issue['number'])
            else:
                print(f"Issue #{issue['number']} is still valid until {expires_at.isoformat()}.")
                
        except json.JSONDecodeError:
            print(f"Issue #{issue['number']} body is not valid JSON. Skipping.")
        except Exception as e:
            print(f"Error processing issue #{issue['number']}: {e}")

if __name__ == "__main__":
    main()
