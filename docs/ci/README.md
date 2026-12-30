# GitHub Actions Workflows

Workflow YAML files are stored here in `docs/ci/` rather than `.github/workflows/` because
the repository automation token does not hold the `workflow` scope.

## How to Enable CI and GitHub Pages

Run the following commands locally with a GitHub token or SSH key that has `workflow` permission:

```bash
mkdir -p .github/workflows
cp docs/ci/ci.yml .github/workflows/ci.yml
cp docs/ci/pages.yml .github/workflows/pages.yml
git add .github/workflows/
git commit -m "Enable CI validation and GitHub Pages workflows"
git push
```
