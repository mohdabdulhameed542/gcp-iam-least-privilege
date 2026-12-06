# Contributing

Run the same checks as CI from the repository root. Use Python 3.10 or newer, Terraform 1.6 or newer, and TFLint. The development pins are pytest 9.2.0, Ruff 0.17.6, and mypy 2.4.1.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt -e .
ruff check .
ruff format --check .
mypy --strict src tests
pytest
```

```sh
set -e
terraform fmt -check -recursive
for dir in terraform/org-policy terraform/least-privilege-bindings terraform/github-wif; do
  terraform -chdir="$dir" init -backend=false
  terraform -chdir="$dir" validate
  tflint --chdir="$dir" --config="$PWD/.tflint.hcl" --init
  tflint --chdir="$dir" --config="$PWD/.tflint.hcl"
done
```

Keep pull requests focused. Add tests for behavior changes and cite product references for new IAM claims. Document permission or rollout changes. Keep credentials, Terraform state, plans, and live findings out of pull requests.
