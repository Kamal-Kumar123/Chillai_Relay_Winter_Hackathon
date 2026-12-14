# Testing

## Unit Tests (42 passed)
```bash
cd backend
python -m pytest tests/unit/ -v
```

### Test Coverage
- Inventory validation (4 tests)
- Item compatibility (7 tests)
- Greedy allocation (3 tests)
- Risk scoring (8 tests)
- State transitions (8 tests)
- Allocation validation (3 tests)
- Weather risk (4 tests)
- Cloud LLM blocking (5 tests)

## Concurrency Tests
```bash
python scripts/test_concurrency.py
```
Tests concurrent volunteer claims ensuring exactly one winner.

## Benchmark Tests
```bash
python scripts/benchmark_allocator.py
```
Compares greedy vs CP-SAT allocation performance.

## AI Tests
Requires Ollama running with qwen3:8b model.
Test extraction accuracy with multilingual inputs.
