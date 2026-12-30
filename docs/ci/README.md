# CI and GitHub Pages Workflows

## Continuous integration (enabled)

The test workflow lives in [`.github/workflows/ci.yml`](../../.github/workflows/ci.yml). On every push
and pull request to `main` it installs the package on Python 3.11, 3.12 and 3.13, runs
`nist-map validate --strict`, and runs `pytest` with coverage.

## GitHub Pages (optional, not enabled)

`pages.yml` in this directory deploys the static explorer (`docs/index.html`) to GitHub Pages.
It is intentionally kept here rather than in `.github/workflows/`:

- GitHub Pages for a **private** repository requires a paid GitHub plan (Pro, Team, or Enterprise).
  On a free plan, keep the repository private and open `docs/index.html` locally in a browser instead.
- Enable it only after the repository is public or the account plan supports Pages for private repositories.

To enable Pages:

1. In the repository settings, open **Pages** and set **Source** to **GitHub Actions**.
2. Copy the workflow into place and push:

```bash
mkdir -p .github/workflows
cp docs/ci/pages.yml .github/workflows/pages.yml
git add .github/workflows/pages.yml
git commit -m "ci: enable GitHub Pages deployment for the static explorer"
git push
```

3. Check the **Actions** tab for the `Deploy Explorer to GitHub Pages` run.
