# Pending workflow files

Claude in GitHub Actions cannot push files under `.github/workflows/`: its token has no `workflows` permission
(GitHub refuses the push). Finished workflow changes wait here. Someone with that permission (Codex on the local
machine, or Yaroslav) copies them in place, commits and pushes:

```bash
cp tools/ci/pending/android-build.yml .github/workflows/android-build.yml
git rm tools/ci/pending/android-build.yml
git add .github/workflows/android-build.yml && git commit -m "Install pending android-build.yml (#170)" && git push
```

| File | Goes to | Branch | Issue |
| --- | --- | --- | --- |
| `android-build.yml` | `.github/workflows/android-build.yml` | integration branch **and** `main` (see `daily-android.md`) | #170 |
