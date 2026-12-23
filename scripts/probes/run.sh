#!/usr/bin/env bash
# The M0 probes that gate, on x86_64 ELF, aarch64 (qemu) and PE (wine): P1's language forms (p1_lang.cyr) and literals
# (p1_literals.py), P2's complex arithmetic and RK4 (p2_hisab.py), and P7's number text. P2's other half, the math functions, is
# scripts/oracle/cr_verify.py. Every log is in build/probes/.
#
#   bash scripts/probes/run.sh
#
# The probes run side by side. Every build is `--locked`, which only reads lib/ (scripts/oracle/targets.py says more).
set -u
cd "$(dirname "$0")/../.." || exit 2
OUT=build/probes
mkdir -p "$OUT"
export WINEDEBUG=-all
ulimit -c 0
fail=0

declare -A job
scripts=("p1_literals" "p2_hisab" "p2_hisab --mutants" "p7_text")
for s in "${scripts[@]}"; do
    set -- $s
    python3 -I -B "scripts/probes/$1.py" "${@:2}" > "$OUT/${s// /}.txt" 2>&1 &
    job[$s]=$!
done

lang() { # lang <target> [its build flag] [its runner]: any warning fails the build
    rm -f "$OUT/p1-$1.txt"
    if ! cyrius build --locked ${2:+"$2"} scripts/probes/p1_lang.cyr "$OUT/p1-$1" > "$OUT/p1-$1.build" 2>&1 || grep -qi 'warning' "$OUT/p1-$1.build"; then
        cat "$OUT/p1-$1.build"
        return 1
    fi
    ${3:+"$3"} "$OUT/p1-$1" > "$OUT/p1-$1.out" 2> "$OUT/p1-$1.err"
    local rc=$?
    tr -d '\r' < "$OUT/p1-$1.out" > "$OUT/p1-$1.txt"
    return $rc
}
lang elf &
elf=$!
lang aarch64 --aarch64 qemu-aarch64 &
aarch64=$!
lang pe --win wine &
pe=$!
for t in elf aarch64 pe; do
    wait "${!t}" || { echo "FAIL: p1_lang on $t (exit $?)"; cat "$OUT/p1-$t.txt"; fail=1; }
done
for t in elf aarch64 pe; do
    echo "$t: $(tail -1 "$OUT/p1-$t.txt")"
    grep -qE '^p1_lang: [1-9][0-9]* checks, 0 failed$' "$OUT/p1-$t.txt" || { echo "FAIL: p1_lang on $t gave no clean verdict"; fail=1; }
    cmp -s "$OUT/p1-elf.txt" "$OUT/p1-$t.txt" || { echo "FAIL: p1_lang's output on $t differs from ELF's"; fail=1; }
done
for s in "${scripts[@]}"; do
    wait "${job[$s]}" || { echo "FAIL: $s"; fail=1; }
    cat "$OUT/${s// /}.txt"
done
[ "$fail" -eq 0 ] && echo "probes: all pass"
exit "$fail"
