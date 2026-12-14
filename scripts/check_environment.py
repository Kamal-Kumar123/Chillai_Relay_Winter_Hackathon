"""Check development environment prerequisites."""
import shutil
import subprocess
import sys


def check(name, command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        version = result.stdout.strip() or result.stderr.strip()
        print(f"  ✓ {name}: {version}")
        return True
    except Exception as e:
        print(f"  ✗ {name}: NOT FOUND ({e})")
        return False


def main():
    print("=== Chillai Relay Environment Check ===\n")

    checks = [
        ("Python", [sys.executable, "--version"]),
        ("Node.js", ["node", "--version"]),
        ("npm", ["npm", "--version"]),
        ("Git", ["git", "--version"]),
        ("Docker", ["docker", "--version"]),
    ]

    results = {}
    for name, cmd in checks:
        results[name] = check(name, cmd)

    print(f"\n  Ollama: ", end="")
    try:
        result = subprocess.run(["ollama", "--version"], capture_output=True, text=True, timeout=10)
        print(f"✓ {result.stdout.strip()}")
        results["Ollama"] = True
    except Exception:
        print("✗ Not found (install from https://ollama.ai)")
        results["Ollama"] = False

    print(f"\n--- Summary ---")
    all_ok = all(results.values())
    for name, ok in results.items():
        status = "PASS" if ok else "FAIL"
        print(f"  {name}: {status}")

    if all_ok:
        print("\n✓ All prerequisites met!")
    else:
        print("\n✗ Some prerequisites missing. Install them before proceeding.")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
