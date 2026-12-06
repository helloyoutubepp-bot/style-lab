# ID rules

Format: `<type>-<yyyymmdd>-<4 lowercase hexadecimal characters>`.

Examples: `idea-20261206-a3f9`, `color-20261206-4b2e`, `layout-20261206-9c10`.

- Type prefix must match card type.
- Date is creation date in YYYYMMDD.
- Suffix is four random lowercase hex characters; check collisions before filing.
- IDs are permanent: never reuse, rename, or replace an existing ID.
- A derived card receives a new ID and records its parent in `derived_from`.
- If a collision occurs, generate a new suffix before committing.
