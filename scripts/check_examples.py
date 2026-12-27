"""Check the release metadata and run the README examples against local code."""

import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import tomllib


ROOT = Path(__file__).resolve().parents[1]
LIBRARIES = ("scopeguard", "anyhow", "toml_edit", "thiserror")


def check_examples(readme, libraries):
    text = readme.read_text(encoding="utf-8")
    programs = re.findall(
        r"^```rust(,compile_fail)?\n(.*?)^```$", text, re.MULTILINE | re.DOTALL
    )
    if not any(not flag for flag, _ in programs):
        raise ValueError(f"No Rattle program in {readme}")
    paths = {}
    for name in libraries:
        folder = ROOT / name
        seed = tomllib.loads((folder / "maraca.toml").read_text())["seed"]
        project = json.loads((folder / "Rattle.json").read_text())
        if seed["name"] != name or project["name"] != name:
            raise ValueError(f"Unexpected package name in {folder}")
        version = seed["version"]
        if project["version"] != version or f"maraca add {name}@{version}" not in text:
            raise ValueError(f"Check {name} version in manifests and {readme}")
        paths[name] = f"{name} = {{ path = {json.dumps(str(folder))} }}"

    for flag, program in programs:
        dependencies = [path for name, path in paths.items() if f"{name}::" in program]
        print(f"Checking {readme.relative_to(ROOT)}{flag}", flush=True)
        with TemporaryDirectory(prefix="rattle-example-") as temp:
            app = Path(temp)
            (app / "src").mkdir()
            (app / "src/main.rt").write_text(program, encoding="utf-8")
            (app / "maraca.toml").write_text(
                '[seed]\nname = "example"\nversion = "0.0.0"\n'
                'kind = "bin"\nedition = "2026"\n'
                '[toolchain]\nrattle = "0.1.0"\nrequire_proved = true\n'
                '[dependencies]\n' + "\n".join(dependencies) + "\n",
                encoding="utf-8",
            )
            subprocess.run(["maraca", "lock"], cwd=app, check=True)
            if flag:
                result = subprocess.run(
                    ["maraca", "build", "--frozen"], cwd=app, text=True, capture_output=True
                )
                diagnostic = result.stdout + result.stderr
                if result.returncode == 0 or "this impl applies to some of the same types" not in diagnostic:
                    raise ValueError(f"Expected conflicting From implementations\n{diagnostic}")
                continue
            for args in (["run", "--frozen"], ["verify", "--frozen", "--brief"]):
                subprocess.run(["maraca", *args], cwd=app, check=True)


if __name__ == "__main__":
    for lib in LIBRARIES:
        check_examples(ROOT / lib / "README.md", [lib])
    check_examples(ROOT / "README.md", ("scopeguard", "anyhow", "thiserror"))
