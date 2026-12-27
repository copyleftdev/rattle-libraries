"""Compare the Rattle editor with exact expected bytes and Python's TOML reader."""

from itertools import product
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import tomllib


LIBRARY = Path(__file__).resolve().parents[1] / "toml_edit"
PROGRAM = """use toml_edit::{edit_dependency, render};

#[unconfined]
fn main() {
    let mut args = std::env::args();
    let _program = args.next();
    let text = args.next().unwrap();
    let name = args.next().unwrap();
    let version = args.next().unwrap();
    let edit = edit_dependency(text.as_str(), name.as_str(), version.as_str()).unwrap();
    print!("{}", render(&edit));
}
"""


def build(app):
    (app / "src").mkdir()
    (app / "src/main.rt").write_text(PROGRAM, encoding="utf-8")
    (app / "maraca.toml").write_text(
        '[seed]\nname = "check_edit"\nversion = "0.0.0"\nkind = "bin"\nedition = "2026"\n'
        '[toolchain]\nrattle = "0.1.0"\nrequire_proved = true\n'
        '[dependencies]\ntoml_edit = { path = ' + json.dumps(str(LIBRARY)) + ' }\n',
        encoding="utf-8",
    )
    subprocess.run(["maraca", "lock"], cwd=app, check=True)
    subprocess.run(["maraca", "build", "--frozen"], cwd=app, check=True)
    return app / "target/maraca/check_edit"


def check(binary):
    cases = product(
        ("\n", "\r\n"),
        ('"', "'"),
        ("=", "  =  ", "\t=\t"),
        ("scopeguard", "lib-v2", "a_b"),
        ("1.0.0", "10.21.300-alpha.3+build.19"),
        ("0.1.2", "1.0.0", "1.1.0-rc.1+007"),
        ("", "  # keep this 雪"),
        (True, False),
    )
    count = 0
    for nl, quote, eq, name, old, new, comment, final in cases:
        prefix = nl.join([
            "[seed]", 'description = "雪 # demo"', 'version = "1.0.0"', "",
            "[ dependencies ] # production", f"# {name} = '{old}'",
            f"{name}_other = '{old}'", f"  {name}{eq}{quote}",
        ])
        suffix = nl.join([quote + comment, "[dev]", f"{name} = '{old}'"]) + (nl if final else "")
        source = prefix + old + suffix
        actual = subprocess.check_output([binary, source, name, new], timeout=5)
        if actual != (prefix + new + suffix).encode("utf-8"):
            raise AssertionError(f"Unexpected byte change in {source!r} for {new}")
        expected = tomllib.loads(source)
        expected["dependencies"][name] = new
        if tomllib.loads(actual.decode("utf-8")) != expected:
            raise AssertionError(f"Unexpected parsed value in {actual!r}")
        count += 1
    print(f"{count} manifests matched both the expected bytes and parsed values.")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="toml-edit-test-") as work:
        check(build(Path(work)))
