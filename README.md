# Rattle libraries

Two independent MIT-licensed Rattle libraries. Neither has external dependencies.

| Library | Use it to | Maraca |
| --- | --- | --- |
| [scopeguard](scopeguard/README.md) | Defer cleanup across early returns, run it immediately or cancel it. | [Quality score](https://maraca.dev/api/v1/seeds/scopeguard/score) |
| [anyhow](anyhow/README.md) | Propagate errors with context and keep the original cause. | [Quality score](https://maraca.dev/api/v1/seeds/anyhow/score) |

## Use them together

Run these commands in a Maraca application.

```sh
maraca add scopeguard@0.1.1
maraca add anyhow@0.1.1
```

Save this program as `src/main.rt` and run `maraca run`. The first call rejects port zero and rolls back once. The second succeeds and cancels its rollback.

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

## Check the source

Both libraries were checked on Linux x86-64 using Maraca 0.1.14 with its Rattle 0.1.0 compiler and Cargo Rattle Preview 3. From the project root, run the following checks.

```sh
set -eu
for package in scopeguard anyhow; do
  (
    cd "$package"
    cargo rattle fmt --check
    maraca fmt --check
    maraca verify --frozen
    maraca audit --level full_spec --mutate --locked
    cargo rattle prove --offline --no-cache
  )
done
```

The proofs cover the declared contracts. Tests exercise the behavior of callbacks, formatting and error propagation. The benchmark harnesses use optimization barriers and check their results. Run `maraca bench --json` inside either library directory to measure it locally.

See the [scopeguard license](scopeguard/LICENSE) and the [anyhow license](anyhow/LICENSE).
