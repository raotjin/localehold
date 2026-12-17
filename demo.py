import json
import subprocess
import sys
import tempfile
from pathlib import Path


def build(root):
    header = "Key,Source,Context,Example,ro,fr\n"
    (root / "old.csv").write_text(
        header + "hi,Hi {user},,,Salut {user},Bonjour {user}\n"
    )
    (root / "new.csv").write_text(header + "hi,Hi {user},,,,Bonjour {name}\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        build(root)
        cli = (
            ["localehold"]
            if "--installed" in sys.argv
            else [
                sys.executable,
                str(Path(__file__).with_name("localehold.py").resolve()),
            ]
        )
        args = ["new.csv", "--before", "old.csv"]
        print("Example: localehold " + " ".join(args), file=sys.stderr, flush=True)
        result = subprocess.run(
            cli + args, check=False, cwd=root, stdout=subprocess.PIPE, text=True
        )
        if result.returncode != 1:
            raise SystemExit("Unexpected demo exit code: " + str(result.returncode))
        json.loads(result.stdout)
        print(result.stdout, end="")
