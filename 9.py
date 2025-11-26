import subprocess
import datetime
import os
import socket

class GitAutomation:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.ensure_git_repo()

    def ensure_git_repo(self):
        if not os.path.exists(os.path.join(self.repo_path, ".git")):
            subprocess.run("git init", cwd=self.repo_path, shell=True)
            print("Repozitorii inicializfcialandy.")

    def run_command(self, command):
        result = subprocess.run(
            command,
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        if result.returncode == 0:
            print(f"{command} satti oryndaldy.")
        else:
            error_text = (result.stderr or "").strip()
            print(f"Qate: {error_text}")

        return result

    def check_internet(self, host="github.com", port=443, timeout=5):
        try:
            socket.create_connection((host, port), timeout=timeout)
            return True
        except OSError:
            return False

    def get_current_branch(self):
        result = subprocess.run(
            "git branch --show-current",
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        branch = result.stdout.strip()
        if not branch:
            branch = "main"
            self.run_command(f"git branch -M {branch}")
        return branch

    def ensure_remote(self):
        result = subprocess.run(
            "git remote get-url origin",
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        desired = "https://github.com/AlinaBakir/pr9"

        if result.returncode != 0:
            self.run_command(f"git remote add origin {desired}")
        else:
            current = result.stdout.strip()
            if current != desired:
                self.run_command(f"git remote set-url origin {desired}")

    def automate(self, message=None):
        print("Git automattandyru bastaldy...")

        self.run_command("git add .")

        if message is None:
            message = f"Automattyq commit: {datetime.datetime.now()}"

        self.run_command(f'git commit -m "{message}"')

        self.ensure_remote()

        branch = self.get_current_branch()

        if self.check_internet():
            print(f"Internet bar, git push {branch} branch-ine oryndalady...")
            self.run_command(f"git push -u origin {branch}")
        else:
            print("Internet joq, git push oryndaldy bolmaydy.")

        print("Barlyq operatioalar ayaqtaldy!")


if __name__ == "__main__":
    git_auto = GitAutomation()
    git_auto.automate()
