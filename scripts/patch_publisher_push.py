import re
from pathlib import Path

file_path = Path("scripts/youtube_cloud_publisher.py")
content = file_path.read_text(encoding="utf-8")

old_func_pattern = r"def commit_and_push_queue\(queue_file, commit_msg\):.*?(?=\ndef delete_scheduled_videos)"

new_func = """def commit_and_push_queue(queue_file, commit_msg):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        log("Not running in GitHub Actions. Skipping git push.")
        return

    try:
        log("Running in GitHub Actions. Committing and pushing updated queue...")
        subprocess.run(["git", "config", "--global", "user.name", "github-actions[bot]"], check=True)
        subprocess.run(["git", "config", "--global", "user.email", "github-actions[bot]@users.noreply.github.com"], check=True)
        subprocess.run(["git", "add", str(queue_file)], check=True)
        subprocess.run(["git", "commit", "-m", commit_msg], check=True)

        for attempt in range(5):
            res = subprocess.run(["git", "push", "origin", "main"], capture_output=True, text=True)
            if res.returncode == 0:
                log("Queue state pushed to GitHub successfully.")
                return
            log(f"[GIT PUSH] Attempt {attempt + 1} rejected. Pulling rebase and retrying...")
            subprocess.run(["git", "pull", "--rebase", "origin", "main"], capture_output=True)
            time.sleep(2)

        log("[WARN] git push failed after 5 rebase attempts.")
    except Exception as e:
        log(f"[GIT ERROR] Failed to commit and push queue: {e}")
"""

content_updated, count = re.subn(old_func_pattern, new_func, content, flags=re.DOTALL)
if count > 0:
    file_path.write_text(content_updated, encoding="utf-8")
    print("Successfully patched youtube_cloud_publisher.py!")
else:
    print("Pattern match failed!")
