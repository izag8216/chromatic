# Contributing to chromatic

## Development Setup

```bash
git clone https://github.com/izag8216/chromatic.git
cd chromatic
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests

```bash
pytest -v
```

## Code Style

- Python 3.10+
- Type hints on all public functions
- Max 400 lines per file
- No external API calls

## Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit PR with clear description
