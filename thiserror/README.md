# thiserror for Rattle

[![thiserror version and proof tier](https://maraca.dev/badge/thiserror.svg)](https://maraca.dev/#/seeds/thiserror)
[![thiserror quality](https://maraca.dev/badge/thiserror.svg?metric=score)](https://maraca.dev/api/v1/seeds/thiserror/score)
[![Verify](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml)

Declare a public error enum once. Callers can match on the original value, print a readable message with `Display`, or log just the static summary. Each enum implements `std::error::Error`. The library has no external dependencies.

## Wrap a configuration error

In a Maraca application, install the package with the following command.

```sh
maraca add thiserror@0.1.0
```

Save this example as `src/main.rt` and run `maraca run`. The `?` operator moves the original `ConfigError` into `AppError::Config`. Formatting the result includes both messages.

```rust
use thiserror::{error_enum, error_from, ErrorMessage};

error_enum!(ConfigError {
    MissingPort => "missing port",
    InvalidPort(port: u32) => "invalid port",
});

error_enum!(AppError {
    Config(cause: ConfigError) => "configuration failed",
});

error_from!(ConfigError => AppError::Config);

fn port(input: Result<u32, ConfigError>) -> Result<u32, AppError> {
    let value = input?;
    Ok(value)
}

fn main() {
    let error = port(Err(ConfigError::InvalidPort(70000))).unwrap_err();
    assert_eq!(error.summary(), "configuration failed");
    assert_eq!(error.message(), "configuration failed: invalid port: 70000");
    assert_eq!(format!("{}", error), error.message());
    assert_eq!(port(Ok(443)).unwrap(), 443);
}
```

## Choose how much to display

For `ConfigError::InvalidPort(70000)`, import `thiserror::ErrorMessage` to use the first two methods.

| Expression | Result | Use |
| --- | --- | --- |
| `error.summary()` | `"invalid port"` | Borrow a static label without formatting the payload. |
| `error.message()` | `"invalid port: 70000"` | Build an owned string. |
| `format!("{}", error)` | `"invalid port: 70000"` | Use standard formatting. The generated `Display` writes directly to the formatter. |

Use a unit variant for a fixed message or a tuple variant for one typed detail. In `InvalidPort(port: u32)`, the name `port` binds the value during formatting. Match the value with `ConfigError::InvalidPort(n)`. Labels are literal strings, so braces and percent signs print as written. A present detail always adds a colon and a space, even for an empty string.

Enums with only unit variants derive `Debug`, `Clone`, `Copy`, `PartialEq` and `Eq`. An enum with a payload derives `Debug` and `Drop`. Its payloads must support `Debug`, `Display` and `Drop`.

## Select a conversion

Use `error_from!` once per source and target type pair. If a read and a write can both fail with the same error type, construct the relevant variant at each call site. Two implicit conversions would make `?` ambiguous. This example must fail to compile.

```rust,compile_fail
use thiserror::{error_enum, error_from};

error_enum!(Inner { Absent => "absent" });
error_enum!(Outer {
    Read(err: Inner) => "read",
    Write(err: Inner) => "write",
});

error_from!(Inner => Outer::Read);
error_from!(Inner => Outer::Write);

fn main() {}
```

For application context, see the [example with anyhow](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/README.md#keep-a-typed-cause). The caller can still inspect the original variant.

## Guarantees and scope

The [contracts](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/thiserror/src/lib.rt) specify the exact text produced by `render(summary, detail)` and appended by `append(&mut out, summary, detail)`. AnTT verifies that the existing buffer stays intact and the separator appears exactly when the detail is present. The [tests](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/thiserror/src/tests.rt) and example programs exercise macro expansion, conversions and formatting. The two proofs cover only the string helpers.

This independent Rattle implementation uses declarative macros. Version 0.1.0 supports non-generic enums with at most one field per variant. It has no Rust derive attributes, automatic `source()` chain or backtrace capture.

## Development

Run these commands in the library directory.

```sh
maraca verify --frozen
maraca audit --level full_spec --mutate --locked
maraca bench --json
```

The [benchmark](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/thiserror/benches/bench.rt) measures borrowing a summary, rendering an integer detail and appending to a newly allocated buffer with a prefix.

[Changelog](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/CHANGELOG.md) · [MIT license](https://github.com/copyleftdev/rattle-libraries/blob/thiserror-v0.1.0/thiserror/LICENSE)
