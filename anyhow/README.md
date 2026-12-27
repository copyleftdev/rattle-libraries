# anyhow for Rattle

[![anyhow version and proof tier](https://maraca.dev/badge/anyhow.svg)](https://maraca.dev/#/seeds/anyhow)
[![anyhow quality](https://maraca.dev/badge/anyhow.svg?metric=score)](https://maraca.dev/api/v1/seeds/anyhow/score)
[![Verify](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/copyleftdev/rattle-libraries/actions/workflows/verify.yml)

Add context to failures while keeping the original error available to your code. A user can see `start server: connect: 503` and your retry logic can still read the number `503`.

This dependency-free Rattle library is inspired by Rust’s [anyhow](https://docs.rs/anyhow/). Its API uses typed causes and ordinary functions. Backtraces and dynamic error erasure are outside its scope.

[Source](https://github.com/copyleftdev/rattle-libraries/blob/v0.1.2/anyhow/src/lib.rt) · [Tests](https://github.com/copyleftdev/rattle-libraries/blob/v0.1.2/anyhow/src/tests.rt) · [Benchmarks](https://github.com/copyleftdev/rattle-libraries/blob/v0.1.2/anyhow/benches/bench.rt) · [Changelog](https://github.com/copyleftdev/rattle-libraries/blob/v0.1.2/CHANGELOG.md)

## Install

```sh
maraca add anyhow@0.1.2
```

## Example

Save this as `src/main.rt` in a Maraca application and run `maraca run`. A successful run exits silently.

```rust
use anyhow::{context, ensure, from_option, pop_context, root_cause, wrap};

fn port(input: Option<u16>) -> anyhow::Result<u16> {
    let value = from_option(input, "missing port")?;
    ensure(value > 0, "port is zero")?;
    Ok(value)
}

fn main() {
    assert_eq!(port(Some(443)).unwrap(), 443);
    let missing = wrap(port(None), "start server").unwrap_err();
    assert_eq!(format!("{}", missing), "start server: missing port");

    let response: Result<(), u16> = Err(503);
    let mut report = wrap(context(response, "connect"), "start server").unwrap_err();
    assert_eq!(*root_cause(&report), 503);
    assert_eq!(format!("{}", report), "start server: connect: 503");

    let heading = pop_context(&mut report).unwrap();
    assert_eq!(heading.as_str(), "start server");
    assert_eq!(format!("{}", report), "connect: 503");
}
```

## Choose an error type

Use `anyhow::Result<T>` for an application error with an owned string as its cause. Use `anyhow::Result<T, E>` to keep a specific cause type such as a status code. The alias expands to `core::result::Result<T, anyhow::Error<E>>`. The `?` operator propagates reports with the same cause type.

| Operation | Function | Behavior |
| --- | --- | --- |
| Start a report | `error(cause)` or `msg(text)` | Keep an arbitrary cause or copy text into an owned string. |
| Validate input | `ensure(condition, text)` | Return `Ok(())` on success and a message on failure. |
| Require a value | `from_option(input, text)` | Keep the value in `Some` or explain a missing value. |
| Explain a raw result | `context(input, text)` | Add the first message on failure and pass successes through. |
| Defer formatting | `with_context(input, make)` | Call `make` once on failure to produce a `String`. Drop it unused on success. |
| Explain an existing report | `wrap(input, text)` | Append a message and keep the same cause and earlier messages. |
| Inspect a report | `root_cause(&report)` and `contexts(&report)` | Borrow the cause and the messages in insertion order, innermost first. |
| Separate a heading | `pop_context(&mut report)` | Move out the outermost message as `Some(String)`. Return `None` when only the cause remains. |
| Recover ownership | `into_parts(report)` | Take the cause and the `Vec<String>` of messages. |

Use `wrap` at each new boundary after the first `context` call. Calling `context` on an existing report would make that report a nested cause. For a cause implementing `Display`, formatting prints the outermost message first and finishes with the cause. The library keeps repeated and empty messages.

## Verify locally

Run `maraca verify --frozen` in the package directory to check the contracts and run the tests. Run `maraca audit --mutate --locked` to check whether the proofs catch generated changes.

All eleven public functions have contracts describing their results. The termination and panic guarantees for `with_context` depend on the supplied closure and its destructor. The 16 tests include Unicode formatting, message order and the difference between an empty message and a missing one.

## Reproduce the benchmarks

Run `maraca bench --json` from a source checkout containing `benches/bench.rt`. The three workloads measure a successful call that skips message construction, a failed connection with one message, and a two-message failure followed by extracting the heading. Error timings include creating and dropping the report.

Each workload warms up for 20,000 operations, then runs nine batches of 200,000 operations. The harness reports the median batch time divided by the batch size. For the registry measurements, take the median of five such runs. The timings include the loop, optimization barriers and result checks. Compare results on the same hardware and toolchain.

## License

[MIT](https://github.com/copyleftdev/rattle-libraries/blob/v0.1.2/anyhow/LICENSE)
