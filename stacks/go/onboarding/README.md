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
  For one required case, use `scripts/test.sh --require-pass example.org/app/mail TestSend/retry -run '^TestSend$/^retry$' ./mail`.
  This optional gate requires `jq` and the exact import path and reported test
  name. It checks events, not selection syntax: [Go can run a parent alone](https://pkg.go.dev/cmd/go#hdr-Testing_flags).
  A missing, skipped or failed required case fails the gate even if another
  test passed. Ordinary summary counts remain top-level; check other requested
  cases separately. Verify the project's required gates before adopting.
- [lint.sh](scripts/lint.sh) uses golangci-lint; absent tooling reports a skip.
  Compare [golangci.yml](golangci.yml) with the project's `.golangci.yml`
  before adopting rules. `--fix` changes files.
- For a selected Go file use `goimports -d path/file.go` when the project
  uses goimports, otherwise `gofmt -d path/file.go`. Inspect the diff, not
  just exit status. Use `-w` instead of `-d` only for authorized edits.

If the service also owns a database, evaluate [backend setup](../../backend/onboarding/README.md)
separately. Database changes are not part of a routine Go build.
