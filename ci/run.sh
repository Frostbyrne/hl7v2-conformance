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
    # fasthl7-main: same runner code against FastHL7 built from source at an unreleased commit (fix for FastHL7#57)
    FASTHL7_COMMIT=1e0ffd75306581621054e05be72c5e0321c3bd9a
    rm -rf ext/FastHL7 && git clone -q https://github.com/wokket/FastHL7 ext/FastHL7 \
      && git -C ext/FastHL7 checkout -q "$FASTHL7_COMMIT" || echo "CLONE FAILED fasthl7-main"
    (cd runners/fasthl7-main && dotnet build -c Release -o bin -nologo -v q) || echo "BUILD FAILED fasthl7-main"
    { echo "wokket/FastHL7 built from source at $(git -C ext/FastHL7 rev-parse HEAD) ($(git -C ext/FastHL7 describe --tags 2>/dev/null))";
      (cd runners/fasthl7-main && dotnet list package --include-transitive);
      (cd ext/FastHL7/src/FastHl7 && dotnet list package --include-transitive); } > out/versions-fasthl7-main.txt 2>&1 || true
    FASTHL7_RUNNER_NAME=fasthl7-main run fasthl7-main dotnet runners/fasthl7-main/bin/fasthl7-main-runner.dll
    ;;
  rust)
    (cd runners/rust && cargo build --release --locked) || echo "BUILD FAILED rust"
    run hl7-parser runners/rust/target/release/hl7-parser
    run rust-hl7 runners/rust/target/release/rust-hl7
    (cd runners/rust && cargo tree --depth 1) > out/versions-rust.txt 2>&1 || true
    ;;
  *) echo "unknown toolchain $tc"; exit 2 ;;
esac
