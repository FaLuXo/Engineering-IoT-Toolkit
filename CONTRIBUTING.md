# Contributing

Thanks for considering a contribution to Engineering IoT Toolkit.

## Development setup

Use Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

The core package has no runtime third-party dependencies. Optional visualization scripts may require additional packages; their project READMEs describe these separately.

## Before opening a pull request

1. Keep changes focused and explain the engineering purpose.
2. Add or update unit tests for changed behavior, including invalid inputs where relevant.
3. Run the full test suite: `python -m unittest discover -s tests -v`.
4. Check package build: `python -m pip wheel . --no-deps --wheel-dir dist`.
5. Update the relevant project README with equations, units, assumptions and limitations.
6. Do not describe an educational calculation as code-compliant or structurally safe unless the required design checks and evidence are actually present.

## Engineering model expectations

- Use SI units in public APIs unless a function clearly states otherwise.
- Include units in parameter names where practical.
- Reject non-finite and physically invalid inputs.
- State support conditions, loading, material assumptions and applicable simplifications.
- Keep measured, report-derived and simulated values clearly distinguished.
- Never invent material properties, safety factors or code parameters to make a model appear complete.

## Pull request checklist

- [ ] Tests added or updated.
- [ ] Full test suite passes locally.
- [ ] Documentation and examples updated.
- [ ] Assumptions, units and limitations stated.
- [ ] No generated artifacts, credentials or private data committed.
