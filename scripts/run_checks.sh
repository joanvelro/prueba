## 1 PEP8 + Complejidad + Orden de imports (Ruff)
echo "Run Ruff, complexity and import order analyzer"
# ruff check src test interface --fix
ruff check src test interface --extend-exclude "*.ipynb"

## 2 Tipado código (mypy)
echo "Run mypy - Type hinting analyzer"
python -m mypy src test interface --ignore-missing-imports  --install-types --non-interactive --namespace-packages --explicit-package-bases --show-error-codes --warn-return-any --warn-redundant-casts --disallow-untyped-decorators --disallow-untyped-calls --disallow-untyped-defs --disallow-any-generics

## 3 Código Muerto (Vulture)
echo "Run vulture - Death code analyzer"
python -m vulture --min-confidence 100 src test interface