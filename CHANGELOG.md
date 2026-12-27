# Changelog

Dates are in UTC. Each library can be released independently.

## [thiserror 0.1.0](https://github.com/copyleftdev/rattle-libraries/tree/thiserror-v0.1.0/thiserror) · 2026-12-27

- Declare errors with `error_enum!` and choose a conversion for `?` with `error_from!`. Match the typed payload after adding application context with `anyhow`.
- Added contracts for `render` and `append`, 15 tests and examples for nested errors and conflicting conversions.

## [toml_edit 0.1.0](https://github.com/copyleftdev/rattle-libraries/tree/toml_edit-v0.1.0/toml_edit) · 2026-12-27

- Preview and render a change to a dependency version literal. The four public contracts cover byte preservation, the old version, its location and selected error conditions.
- Added 15 unit tests and a comparison against 864 generated TOML manifests.
- The scopeguard and anyhow packages remain at 0.1.2.

## [0.1.2](https://github.com/copyleftdev/rattle-libraries/compare/v0.1.1...v0.1.2) · 2026-12-27

- Both packages now link to their public source repository. Their READMEs link to the tagged code, tests and benchmark harnesses and display the live Maraca proof tier and quality score.
- GitHub Actions checks contracts, tests, mutations and all three README examples.
- The public APIs, contracts and implementations are unchanged from 0.1.1.

## [0.1.1](https://github.com/copyleftdev/rattle-libraries/tree/v0.1.1) · 2026-12-27

- **anyhow** added `pop_context` to move out the outermost message and keep the cause and earlier messages. Tests distinguish an empty message from an absent one.
- **scopeguard** added tests for cancelling after immediate execution and releasing resources captured by a cancelled callback.
- Both libraries gained benchmark harnesses with warm-up runs and median timings.

## 0.1.0

- **scopeguard** introduced deferred cleanup, early execution, cancellation and callback transfer.
- **anyhow** introduced typed error reports, eager and lazy context, validation helpers and message inspection.
