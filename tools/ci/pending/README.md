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
| `android-build.yml` | `.github/workflows/android-build.yml` | integration branch **and** `main` | #170 |
| `android-daily.yml` | `.github/workflows/android-daily.yml` | `main` only | #170 |

## Daily APK (#170): what goes where

1. Integration branch: copy `android-build.yml` (the commands above).
2. `main`: a small pull request with **both** `android-build.yml` and `android-daily.yml`. Scheduled workflows run
   only from `main`, and a manual start (`workflow_dispatch`, which the daily job uses) only works for a workflow
   file that is on `main`. The build itself then uses the file of the tag, that is, the integration branch.
3. Test once by hand: Actions > Android daily > Run workflow, tick "force". The APK should come to Telegram in
   about 30–60 minutes (the first run is slower: no Library cache).
