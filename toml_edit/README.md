# toml_edit for Rattle

[![toml_edit version and proof tier](https://maraca.dev/badge/toml_edit.svg)](https://maraca.dev/#/seeds/toml_edit)
[![toml_edit quality](https://maraca.dev/badge/toml_edit.svg?metric=score)](https://maraca.dev/api/v1/seeds/toml_edit/score)
[![Verify](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml)

Upgrade one dependency in a Maraca manifest without rewriting the rest of the file. Preview the previous version and its byte offset, then render a new string. Comments, indentation, quotes, line endings and the final newline stay exactly as they were.

```diff
 [dependencies]
 # Upgrade after checking rollback behavior
-scopeguard   =   "0.1.1"  # cleanup
+scopeguard   =   "0.1.2"  # cleanup
```

[Source](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/toml_edit/src/lib.rt) · [Scanner](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/toml_edit/src/scan.rt) · [Tests](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/toml_edit/src/tests.rt) · [Benchmarks](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/toml_edit/benches/bench.rt)

## Install

```sh
maraca add toml_edit@0.1.0
```

## Preview an upgrade

Save this as `src/main.rt` in a Maraca application and run `maraca run`. The assertions check the old value, its byte offset and the entire output.

```rust
use toml_edit::{edit_dependency, previous, render, start};

fn main() {
    let text = "[dependencies]\nscopeguard   =   \"0.1.1\"  # cleanup\n";
    let edit = edit_dependency(text, "scopeguard", "0.1.2").unwrap();
    assert_eq!(previous(&edit), "0.1.1");
    assert_eq!(start(&edit), "[dependencies]\nscopeguard   =   \"".len());
    let updated = render(&edit);
    assert_eq!(updated, "[dependencies]\nscopeguard   =   \"0.1.2\"  # cleanup\n");
}
```

`Edit` borrows the original text and the replacement. `render` returns an owned `String`. The library performs no file or registry operations.

**Version resolution stays with Maraca.** The editor changes the version text in `maraca.toml`. A bare version such as `"0.1.1"` can already resolve to a compatible release such as `0.1.2`. After saving the manifest, run `maraca lock` and review the resolved versions. If the existing resolution still applies, the lockfile can stay byte-identical.

## Supported input

Start with a valid TOML manifest using simple bare table headers and bare keys. Use one assignment per line, LF or CRLF, and one `[dependencies]` section. Only the requested dependency must use a single- or double-quoted version literal. Both versions need a numeric `major.minor.patch` core. Optional prerelease and build identifiers are supported, as in `1.0.0-rc.2+build.007`. Numeric core and numeric prerelease components cannot have leading zeroes.

For untrusted files, validate the full document separately. This scanner handles a limited subset of TOML. It leaves unrelated single-line values opaque and does not validate all TOML grammar or resolve versions. Quoted keys, dotted keys or tables, arrays of tables, multiline constructs and triple-quote sequences in values are outside the supported subset. A target specified as an inline table, range, wildcard, path or escaped string is refused.

## Handle a failed edit

Match on `edit_dependency` in application code. A `Failure` contains the requested `dependency` and an `EditError` in `kind`. It leaves the input untouched.

| Error | Meaning |
| --- | --- |
| `InvalidName` | Supply a nonempty key with ASCII letters, digits, underscores or hyphens. |
| `InvalidVersion` | The proposed version is empty or has invalid syntax. |
| `Missing` | No target entry was found in the dependencies table. |
| `Duplicate` | The target key or dependencies section appeared twice. |
| `Unsupported` | The scanner encountered unsupported syntax or an unsupported existing version. |

## What is verified

The AnTT contracts prove that a successful preview partitions the original bytes into a prefix, a nonempty old value and a suffix. The requested replacement is retained. Rendering joins that same prefix and suffix around the replacement. The accessors return the exact old value and prefix length. Failure contracts cover the requested name and specific empty-input errors.

The choice of which span represents the dependency is tested separately. The [comparison suite](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/scripts/test_toml_edit.py) checks 864 generated manifests against exact expected bytes and Python’s TOML parser. This is independent Rattle code inspired by [Rust’s toml_edit](https://docs.rs/toml_edit/).

## Reproduce the checks

Run these commands in the `toml_edit` source directory. The comparison suite requires Python 3.11 or later.

```sh
maraca verify --frozen
maraca audit --level full_spec --locked --mutate
python3 ../scripts/test_toml_edit.py
maraca bench --json
```

The benchmark measures a successful preview, rendering a prepared edit, and duplicate rejection. Each workload warms up for 2,000 operations before nine timed batches of 10,000. The registry measurements take the median of five runs, each reporting the median batch time per operation.

## License

[MIT](https://github.com/copyleftdev/rattle-libraries/blob/toml_edit-v0.1.0/toml_edit/LICENSE)
