# DataPersistence POC

Part of the S-Semi "반도체 시료 생산주문관리 시스템" mission 1 PoC set. This POC
demonstrates the **데이터 영속성 처리 (data persistence)** slice: a reusable,
file-based JSON persistence layer for `Sample` and `Order` records that
survives an application restart, with full CRUD support.

## What it demonstrates

- A generic, reusable `JsonFileStore` that loads/saves a list of dict
  records to a JSON file with an **atomic write** (write to a temp file
  in the same directory, `fsync`, then `os.replace` into place) so a
  crash mid-write can never leave a corrupted data file behind, plus an
  in-process lock for basic thread-safety.
- `SampleRepository` and `OrderRepository` classes built on top of that
  store, exposing CRUD operations:
  - **Sample**: `create` (등록), `list_all` / `get_by_id` / `search_by_name`
    (조회), `update` / `adjust_stock` (속성 수정 / 재고 증감), `delete` (삭제).
  - **Order**: `create` (접수, defaults to `RESERVED`), `list_all` /
    `get_by_id` / `list_by_status` (조회), `transition_status` (상태 전이,
    validated against an explicit state machine), `delete` (취소).
- Order status transitions are restricted to the rules from the spec:
  - `RESERVED` → `CONFIRMED` / `PRODUCING` / `REJECTED`
  - `PRODUCING` → `CONFIRMED`
  - `CONFIRMED` → `RELEASE`
  - Any other transition raises `ValueError`.
- Data schema (shared across POC teams):
  - `Sample`: `{id, name, avg_production_time_min, yield, stock}`
  - `Order`: `{order_id, sample_id, customer_name, quantity, status, created_at}`
- **Restart persistence**: creating a fresh `SampleRepository` /
  `OrderRepository` instance pointed at the same JSON file picks up all
  previously saved records — proven both by a dedicated test and by
  running the demo script twice in a row.

## Project layout

```
datapersistence-poc/
  src/datapersistence/
    storage.py      # generic atomic JSON file store
    models.py       # Sample / Order dataclasses + OrderStatus state machine
    repository.py   # SampleRepository / OrderRepository (CRUD)
  demo.py            # console CLI demo
  tests/             # pytest suite
  data/              # created at runtime; holds samples.json / orders.json (gitignored)
```

## Requirements

- Python 3.14+ (see `.python-version`)
- [uv](https://docs.astral.sh/uv/) (or `python -m uv` if not installed globally)

## How to run the demo

```bash
cd datapersistence-poc
uv run demo.py
```

The first run creates `data/samples.json` and `data/orders.json`, adds a
new sample and a new order, and walks the order through
`RESERVED → PRODUCING → CONFIRMED → RELEASE`. Run it again and you'll
see the records from the previous run still printed under "Existing
samples (loaded from disk, if any)" — confirming the data survived the
process restart, plus a newly created sample/order on top.

To reset the demo data, delete the `data/` folder.

## How to run the tests

```bash
cd datapersistence-poc
uv run pytest -v
```

28 tests cover:
- `JsonFileStore`: creating a missing file, save/load round trips, no
  leftover `.tmp` file after a write, and raising on a corrupted file.
- `SampleRepository`: create/duplicate-id guard, list/search, update,
  stock increase/decrease (including the "cannot go below zero" guard),
  delete, and restart persistence.
- `OrderRepository`: create with default `RESERVED` status, list/filter
  by status, every valid and invalid status transition, delete, and
  restart persistence.

## Known limitations

- Concurrency safety is limited to an in-process `threading.Lock`; there
  is no cross-process file locking, so two separate OS processes writing
  to the same file at the same time could still race (acceptable for a
  POC; a production system would need a file lock or a real database).
- No schema migration support — the JSON schema is assumed fixed across
  runs.
- `Order.delete` (취소) is implemented as an unconditional hard delete
  with no status restrictions, since the spec marks it optional.
- No REST/network layer; this POC only demonstrates the persistence
  layer and repository API via a console script and tests.
