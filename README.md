# Rattle libraries

[![Verify](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml)
[![Latest release](https://img.shields.io/github/v/release/copyleftdev/rattle-libraries?sort=date&label=release)](https://github.com/copyleftdev/rattle-libraries/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-2563eb.svg)](LICENSE)

**Three dependency-free libraries for Rattle.** Edit a manifest without losing its comments, clean up on early returns, or explain why an operation failed.

| Library | Purpose | Maraca release | Quality |
| --- | --- | --- | --- |
| [toml_edit](toml_edit) | Update a quoted dependency version while keeping comments, spacing and line endings. | [![toml_edit version and proof tier](https://maraca.dev/badge/toml_edit.svg)](https://maraca.dev/#/seeds/toml_edit) | [![toml_edit quality](https://maraca.dev/badge/toml_edit.svg?metric=score)](https://maraca.dev/api/v1/seeds/toml_edit/score) |
| [scopeguard](scopeguard) | Run a cleanup callback on scope exit or cancel it after a successful operation. | [![scopeguard version and proof tier](https://maraca.dev/badge/scopeguard.svg)](https://maraca.dev/#/seeds/scopeguard) | [![scopeguard quality](https://maraca.dev/badge/scopeguard.svg?metric=score)](https://maraca.dev/api/v1/seeds/scopeguard/score) |
| [anyhow](anyhow) | Attach context to an error and keep its typed cause available to the caller. | [![anyhow version and proof tier](https://maraca.dev/badge/anyhow.svg)](https://maraca.dev/#/seeds/anyhow) | [![anyhow quality](https://maraca.dev/badge/anyhow.svg?metric=score)](https://maraca.dev/api/v1/seeds/anyhow/score) |

## Upgrade a dependency

Run `maraca add toml_edit@0.1.0` to [preview and render a version change](toml_edit#preview-an-upgrade). The surrounding bytes stay intact.

```diff
 [dependencies]
-scopeguard   =   "0.1.1"  # cleanup
+scopeguard   =   "0.1.2"  # cleanup
```

## Try a rollback

In a [Maraca](https://maraca.dev/#/docs) application, install the two libraries.

```sh
maraca add scopeguard@0.1.2
maraca add anyhow@0.1.2
```

Save the example as `src/main.rt` and run `maraca run`. Port zero returns an error through `?`, which drops the guard and rolls back once. Port 443 succeeds and cancels the guard. The program exits silently when all assertions pass.

```rust
use anyhow::{ensure, wrap};
use scopeguard::{cancel, on_exit};

fn configure(port: u16, rollback: &mut u8) -> anyhow::Result<u16> {
    let guard = on_exit(|| *rollback = (*rollback).saturating_add(1));
    ensure(port > 0, "port is zero")?;
    cancel(guard);
    Ok(port)
}

fn main() {
    let mut rollbacks = 0u8;
    let failed = wrap(configure(0, &mut rollbacks), "start server").unwrap_err();
    assert_eq!(format!("{}", failed), "start server: port is zero");
    assert_eq!(rollbacks, 1);
    assert_eq!(configure(443, &mut rollbacks).unwrap(), 443);
    assert_eq!(rollbacks, 1);
}
```

## What the proofs cover

- [toml_edit](toml_edit/src/lib.rt) proves that the prefix and suffix of a successful edit are copied unchanged. The [comparison suite](scripts/test_toml_edit.py) checks which value was selected in 864 manifests.
- [scopeguard](scopeguard/src/lib.rt) specifies how each operation changes the pending callback. Normal destruction of an armed guard establishes the callback’s declared postcondition. A process abort can prevent cleanup.
- [anyhow](anyhow/src/lib.rt) specifies how each transformation preserves the cause and changes the list of messages. Tests check the text a user sees. The lazy message builder supplies its own termination and panic guarantees.

The badges show the registry’s latest assessment. Read the contracts for the guarantees on a particular revision. These are independent projects for the Rattle research preview.

## Development

Run `python3 scripts/check_examples.py` to exercise the four README examples against this checkout. The [contributor guide](CONTRIBUTING.md) covers toolchains, tests, proofs and benchmarks.

Find a specific library version in the [release tags](https://github.com/copyleftdev/rattle-libraries/tags). See the [changelog](CHANGELOG.md) for changes by version and the [MIT license](LICENSE) for reuse terms.
