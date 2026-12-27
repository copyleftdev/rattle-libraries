# Contributing

A small, focused pull request with a failing example is a good way to start. For an API change, describe the behavior a caller should be able to rely on. Include a regression test and update the corresponding contract and README.

## Set up

The reference environment is Linux x86-64, [Maraca 0.1.14](https://github.com/apenugon/maraca/releases/tag/v0.1.14) and its Rattle 0.1.0 toolchain. Run `maraca toolchain install 0.1.0` after installing the CLI. The README checks use Python 3.11 or later with no third-party modules.

## Check a change

Run the following inside the library you changed.

```sh
maraca fmt --check
maraca verify --frozen
maraca audit --level full_spec --mutate --locked
```

The first command checks AnTT formatting. Verification checks the proof obligations and runs the tests. The mutation audit changes function bodies temporarily, so run it separately from other checks on the same checkout.

If you have [Cargo Rattle](https://github.com/anthropics/rattle) Preview 3 installed, also run `cargo rattle fmt --check` and `cargo rattle prove --offline --no-cache` in that directory. These commands use the Preview 3 compiler. Maraca uses its own pinned compiler.

From the repository root, run `python3 scripts/check_examples.py`. It checks package versions, builds the README examples as temporary applications against local source, runs their assertions and verifies the resulting programs. Run `python3 scripts/test_toml_edit.py` to check the editor against Python’s TOML parser. CI uses read-only repository permissions and never publishes a package.

## Performance changes

Run `maraca bench --json` in the library directory. Compare the same workload before and after the change on the same machine and compiler. Include the input, timing method and variation between runs. A benchmark covers the operations described in the library README.

## Releases

Use `NAME-vX.Y.Z` for a single library, for example `toml_edit-v0.1.0`. The earlier shared tags `v0.1.1` and `v0.1.2` cover scopeguard and anyhow together. The version in each library’s `maraca.toml`, `Rattle.json` and installation example should agree. Record user-visible changes in [CHANGELOG.md](CHANGELOG.md) and update the links to tagged source.

Before tagging, compare public contracts to the previous release with `maraca diff --old-dir OLD --new-dir NEW --prove --fail-on-weakening`. Review changed contracts explicitly. After publishing, verify the downloaded packages and check the signed transparency log with `maraca verify-log` in a consuming application.
