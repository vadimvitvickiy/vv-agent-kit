# Go onboarding

Identify the intended module or workspace, toolchain, build tags and CI package
selection. Keep working Make targets and existing configuration. In a workspace,
verify which modules the package pattern actually reaches.

- [build.sh](scripts/build.sh) runs `go build` and `go vet`. Start from the
  intended module root and pass explicit packages when `./...` is too broad.
- [test.sh](scripts/test.sh) reads Go test JSON. Select a known test with
  `scripts/test.sh -run '^TestName$' ./path` and confirm its package and result
  in the report. Verify a no-match filter fails. Check race support and cgo
  availability before interpreting failures. Reports default to `.build/reports`.
- [lint.sh](scripts/lint.sh) uses golangci-lint; absent tooling reports a skip.
  Compare [golangci.yml](golangci.yml) with the project's `.golangci.yml`
  before adopting rules. `--fix` changes files.
- For a selected Go file use `goimports -d path/file.go` when the project
  uses goimports, otherwise `gofmt -d path/file.go`. Inspect the diff, not
  just exit status. Use `-w` instead of `-d` only for authorized edits.

If the service also owns a database, evaluate [backend setup](../../backend/onboarding/README.md)
separately. Database changes are not part of a routine Go build.
