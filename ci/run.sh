#!/usr/bin/env bash
# Run one toolchain's runners on the corpus: bash ci/run.sh <python|node|go|java|dotnet|rust>
# Output: out/<runner>.jsonl (one line per case), out/<runner>.stderr.txt (capped), out/versions-<toolchain>.txt
set -uo pipefail
cd "$(dirname "$0")/.."
export REPO_ROOT="$PWD" TZ=UTC
mkdir -p out
CASES=corpus/cases.jsonl
tc="$1"
run() {  # run <name> <command...>: a crash of one runner does not stop the others
  local name="$1"; shift
  echo "::group::$name"
  local t0=$SECONDS
  timeout 900 "$@" "$CASES" "out/$name.jsonl" 2> >(head -c 2000000 > "out/$name.stderr.txt")
  echo "exit $? after $((SECONDS - t0)) s; $(wc -l < "out/$name.jsonl" 2>/dev/null || echo 0) lines"
  sleep 1; tail -5 "out/$name.stderr.txt"
  echo "::endgroup::"
}
case "$tc" in
  python)
    python -m venv /tmp/venv && /tmp/venv/bin/pip install -q -r runners/python/requirements.txt
    run python-hl7 /tmp/venv/bin/python -I runners/python/python_hl7.py
    run hl7apy /tmp/venv/bin/python -I runners/python/hl7apy_runner.py
    /tmp/venv/bin/pip freeze > out/versions-python.txt
    ;;
  node)
    (cd runners/node && npm ci --no-audit --no-fund) || echo "INSTALL FAILED node"
    for r in node-hl7-client hl7v2 medplum redox-hl7-v2 hl7-standard simple-hl7; do
      run "$r" node runners/node/run.mjs "$r"
    done
    (cd runners/node && npm ls --depth 0) > out/versions-node.txt 2>&1
    ;;
  go)
    (cd runners/go && go build -o "$REPO_ROOT/gorunner" .) || echo "BUILD FAILED go"
    run lenaten-hl7 ./gorunner
    (cd runners/go && go list -m all) > out/versions-go.txt 2>&1
    ;;
  java)
    (cd runners/hapi && mvn -q -B package dependency:build-classpath -Dmdep.outputFile=cp.txt -DskipTests) || echo "BUILD FAILED hapi"
    (cd runners/hapi && mvn -q -B dependency:list -DoutputFile="$REPO_ROOT/out/versions-java.txt") || true
    run hapi java -Xmx2g -cp "runners/hapi/target/classes:$(cat runners/hapi/cp.txt)" HapiRunner
    ;;
  dotnet)
    (cd runners/nhapi && dotnet build -c Release -o bin -nologo -v q) || echo "BUILD FAILED nhapi"
    (cd runners/nhapi && dotnet list package --include-transitive) > out/versions-dotnet.txt 2>&1 || true
    run nhapi dotnet runners/nhapi/bin/nhapi-runner.dll
    (cd runners/fasthl7 && dotnet build -c Release -o bin -nologo -v q) || echo "BUILD FAILED fasthl7"
    (cd runners/fasthl7 && dotnet list package --include-transitive) > out/versions-fasthl7.txt 2>&1 || true
    run fasthl7 dotnet runners/fasthl7/bin/fasthl7-runner.dll
    ;;
  rust)
    (cd runners/rust && cargo build --release --locked) || echo "BUILD FAILED rust"
    run hl7-parser runners/rust/target/release/hl7-parser
    run rust-hl7 runners/rust/target/release/rust-hl7
    (cd runners/rust && cargo tree --depth 1) > out/versions-rust.txt 2>&1 || true
    ;;
  *) echo "unknown toolchain $tc"; exit 2 ;;
esac
