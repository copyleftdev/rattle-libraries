# scopeguard

**Defer cleanup until scope exit in Rattle.** Register a rollback once. Let an early return or a failed `?` trigger it. Cancel it when the operation succeeds.

This library has no external dependencies. It uses a single optional closure, with no heap allocation by the guard itself. The API is inspired by Rust’s [scopeguard](https://docs.rs/scopeguard/) and implemented independently for Rattle.

## Try it

Add the library to a Maraca application with `maraca add scopeguard@0.1.1`. To develop against a checkout next to your application, use `maraca add scopeguard --path ../scopeguard`.

Save this example as `src/main.rt` and run `maraca run`. The assertions check that failed validation triggers rollback and successful validation cancels it.

```rust
use scopeguard::{cancel, on_exit};

fn commit(rolled_back: &mut bool, validation: Result<(), u8>) -> Result<(), u8> {
    let rollback = on_exit(|| *rolled_back = true);
    validation?;
    cancel(rollback);
    Ok(())
}

fn main() {
    let mut failed = false;
    assert_eq!(commit(&mut failed, Err(7)), Err(7));
    assert!(failed);

    let mut saved = false;
    assert_eq!(commit(&mut saved, Ok(())), Ok(()));
    assert!(!saved);
}
```

Keep the guard in a named binding such as `let _cleanup = on_exit(...);`. A bare `let _ = ...` can drop it immediately. The closure must accept no arguments, return `()`, and satisfy Rattle’s `Unconditional` and `Drop` bounds.

## Control the callback

| Call | Result |
|---|---|
| `on_exit(action)` | Create an armed guard. Moving it transfers responsibility to the new owner. |
| `is_armed(&guard)` | Check whether an action is pending. |
| `run_now(&mut guard)` | Take and invoke a pending action, returning `true`. An empty guard returns `false`. |
| `disarm(&mut guard)` | Transfer the callback to the caller as an `Option`. The guard is now empty. |
| `cancel(guard)` | Consume the guard and discard the pending action. Return whether one existed. |

Dropping an armed guard invokes its callback. Dropping an empty guard does nothing. A callback can still panic or fail to finish. Rattle [aborts on panic](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md#panics-abort), so cleanup cannot be relied on after a panic, process exit, abort, or leak.

## Check the release

```sh
maraca verify --locked
maraca audit --locked --mutate
cargo rattle prove --offline --no-cache
```

The five public contracts cover the pending callback, the result of each operation and the state it leaves behind. If an armed guard drops normally, its trait contract establishes the callback’s declared postcondition. The caller decides what that postcondition promises about external effects. Cancellation can still run destructors for captured values.

Maraca runs the 12 checks in [src/tests.rt](src/tests.rt). They exercise ordinary exit, early returns, both outcomes of `?`, cancellation, ownership transfer, immediate execution and repeated disarming. They also check that cancelling after `run_now` leaves the action count at one and that cancellation releases captured resources. To check a final executable with Cargo Rattle, run `cargo rattle prove` in the consuming application as well.

Tested on x86-64 Linux with Maraca 0.1.14 and its Rattle 0.1.0 toolchain, and with Rattle Foundation Preview 3. Both toolchains are experimental.

## Reproduce the benchmarks

Run `maraca bench --json` from a source checkout containing `benches/bench.rt`. Each workload starts with a fresh guard. The first drops it normally, the second cancels it, and the third calls `run_now` twice to check that the callback runs only once.

Each workload warms up for 20,000 operations, then runs nine batches of 200,000 operations. The harness reports the median batch time divided by the batch size. The published measurements take the median of five such runs. The timings include the loop, optimization barriers and result checks. Compare results on the same hardware and toolchain.

## License

MIT. See [LICENSE](LICENSE).
