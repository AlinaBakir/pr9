import subprocess
import datetime
import os
import socket
import sys

class GitAutomation:
    def __init__(self, repo_path="."):
        self.repo_path = repo_path
        self.ensure_git_repo()

    def ensure_git_repo(self):
        """Git репозиторийін тексеру және қажет болса бастау"""
        git_dir = os.path.join(self.repo_path, ".git")
        if not os.path.exists(git_dir):
            result = subprocess.run(
                "git init", 
                cwd=self.repo_path, 
                shell=True, 
                capture_output=True, 
                text=True
            )
            if result.returncode == 0:
                print("Репозиторий инициализацияланды.")
            else:
                print(f"Репозиторийді инициализациялау қатесі: {result.stderr}")
                sys.exit(1)

    def run_command(self, command):
        """Команданы орындау"""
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
            print(f"✓ {command} сәтті орындалды.")
            if result.stdout.strip():
                print(f"   Шығыс: {result.stdout.strip()}")
        else:
            error_text = (result.stderr or "").strip()
            print(f"✗ Қате: {command} - {error_text}")

        return result

    def check_internet(self, hosts=["github.com", "8.8.8.8", "1.1.1.1"], timeout=5):
        """Интернет байланысын тексеру"""
        for host in hosts:
            try:
                if ":" in host:  # IP мекенжайы
                    socket.create_connection((host, 443), timeout=timeout)
                else:  # Домен аты
                    socket.create_connection((host, 443), timeout=timeout)
                print(f"✓ Интернет байланысы бар ({host})")
                return True
            except (socket.gaierror, socket.timeout, OSError):
                print(f"✗ {host} қолжетімсіз")
                continue
        return False

    def get_current_branch(self):
        """Ағымдағы branch алу"""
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
            # Branch жоқ болса, негізгі branch құру
            branch = "main"
            result = subprocess.run(
                "git branch -a",
                cwd=self.repo_path,
                shell=True,
                capture_output=True,
                text=True
            )
            if "main" in result.stdout or "master" in result.stdout:
                # Бар болса, басқа branch табу
                branch = "main" if "main" in result.stdout else "master"
            else:
                self.run_command(f"git checkout -b {branch}")
        return branch

    def has_changes(self):
        """Өзгерістер бар ма тексеру"""
        result = subprocess.run(
            "git status --porcelain",
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True
        )
        return bool(result.stdout.strip())

    def ensure_remote(self, desired_url=None):
        """Remote репозиторийін тексеру"""
        if desired_url is None:
            desired_url = "https://github.com/AlinaBakir/pr9"

        result = subprocess.run(
            "git remote get-url origin",
            cwd=self.repo_path,
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        if result.returncode != 0:
            print(f"Remote origin қосылуда: {desired_url}")
            self.run_command(f"git remote add origin {desired_url}")
        else:
            current = result.stdout.strip()
            if current != desired_url:
                print(f"Remote URL өзгерту: {current} → {desired_url}")
                self.run_command(f"git remote set-url origin {desired_url}")
            else:
                print("✓ Remote URL дұрыс")

    def automate(self, message=None):
        """Негізгі автоматтандыру функциясы"""
        print("Git автоматтандыру басталды...")

        # Өзгерістер бар ма тексеру
        if not self.has_changes():
            print("✓ Өзгерістер жоқ, commit қажет емес")
            return

        # Файлдарды қосу
        self.run_command("git add .")

        # Commit құру
        if message is None:
            message = f"Автоматты commit: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        commit_result = self.run_command(f'git commit -m "{message}"')
        
        # Commit сәтті болмаса (мысалы, автордың email орнатылмаған)
        if commit_result.returncode != 0:
            print("Commit сәтсіз аяқталды. Git конфигурациясын тексеріңіз:")
            print("  git config --global user.email \"your-email@example.com\"")
            print("  git config --global user.name \"Your Name\"")
            return

        # Remote тексеру
        self.ensure_remote()

        # Branch алу
        branch = self.get_current_branch()
        print(f"Ағымдағы branch: {branch}")

        # Интернетті тексеру
        if self.check_internet():
            print(f"✓ Интернет бар, git push {branch} branch-іне орындалады...")
            push_result = self.run_command(f"git push -u origin {branch}")
            
            if push_result.returncode != 0:
                print("Push сәтсіз. Remote branch жоқ болуы мүмкін.")
                print("Бірінші рет push үшін: git push --set-upstream origin {branch}")
        else:
            print("✗ Интернет жоқ, git push орындалмайды.")

        print("✓ Барлық операциялар аяқталды!")


if __name__ == "__main__":
    try:
        git_auto = GitAutomation()
        git_auto.automate()
    except KeyboardInterrupt:
        print("\n✗ Бағдарлама пайдаланушымен тоқтатылды")
    except Exception as e:
        print(f"\n✗ Күтпеген қате: {e}")