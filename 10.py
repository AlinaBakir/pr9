import subprocess

def get_changed_files():
    result = subprocess.run(["git", "status", "--short"], capture_output=True, text=True)
    if result.returncode != 0:
        print("Git командасын орындау кезінде қате пайда болды.")
        return []

    lines = result.stdout.strip().split("\n")
    changed = [line for line in lines if line.strip()]
    
    print("Өзгерген файлдар:")
    for line in changed:
        print(line)

    return changed


def count_changed_files():
    changed_files = get_changed_files()
    count = len(changed_files)

    print(f"\nӨзгерістер саны: {count}")
    return count


if __name__ == "__main__":
    count_changed_files()