"""ADR-0033 addendum 2 (precision), draft 1: weight bytes per precision for set B.

Arithmetic only. Standard library only. Loads no model, reads no weight file, uses no network.

Inputs (copied by hand from the records named, nothing measured here):
  - parameter counts and tensor counts: SOURCE_VERIFICATION.md of 2026-11-30 (safetensors headers);
  - limits: ADR-0033 section 14 (34 GiB peak footprint, 24 GiB in the batch-size rule, 4 GiB free)
    and section 5 (48 GiB machine); section 11 (other studies hold up to 12 GiB).

What it does NOT give: any measured footprint. Weight bytes are a lower bound on a process's
peak memory; activations, the key-value cache, the framework and any load-time transient come on top.
"""

from __future__ import annotations

GIB = 1024**3
GB = 1000**3

MODELS = [
    # (name, parameters from header shapes, header tensors, tied output head)
    ("Qwen/Qwen2.5-0.5B-Instruct", 494_032_768, 290, True),
    ("Qwen/Qwen2.5-1.5B-Instruct", 1_543_714_304, 338, True),
    ("Qwen/Qwen2.5-7B-Instruct", 7_615_616_512, 339, False),
    ("zai-org/GLM-4-9B-0414", 9_400_279_040, 523, False),
]

PEAK_CAP_GIB = 34  # ADR-0033 section 14 and 10.1 (MEMORY)
BATCH_RULE_GIB = 24  # ADR-0033 sections 7 and 14
FREE_MARGIN_GIB = 4  # ADR-0033 sections 11 and 14
MACHINE_GIB = 48  # ADR-0033 section 5
OTHER_STUDIES_GIB = 12  # ADR-0033 section 11 ("other studies hold up to 12 GiB")


def fmt(n_bytes: int) -> str:
    return f"{n_bytes:>15,d} B = {n_bytes / GB:6.2f} GB = {n_bytes / GIB:6.2f} GiB"


def main() -> None:
    print("ADR-0033 addendum 2, draft 1: weight bytes by precision (arithmetic; nothing measured)")
    print(
        f"limits: peak {PEAK_CAP_GIB} GiB; batch rule {BATCH_RULE_GIB} GiB; free margin {FREE_MARGIN_GIB} GiB; "
        f"machine {MACHINE_GIB} GiB; other studies up to {OTHER_STUDIES_GIB} GiB"
    )
    print()
    for name, n, tensors, tied in MODELS:
        b16 = 2 * n
        b32 = 4 * n
        print(f"{name}  (parameters {n:,d}; header tensors {tensors}; tied output head: {tied})")
        print(f"  2 bytes per parameter (bfloat16 or float16): {fmt(b16)}")
        print(f"  4 bytes per parameter (float32):             {fmt(b32)}")
        head32 = PEAK_CAP_GIB * GIB - b32
        print(
            f"  float32 weights against the {PEAK_CAP_GIB} GiB peak cap:   "
            f"{'ABOVE the cap by' if head32 < 0 else 'below the cap by'} {abs(head32) / GIB:5.2f} GiB "
            f"(weights alone; no activation, cache or framework byte counted)"
        )
        rule32 = BATCH_RULE_GIB * GIB - b32
        print(
            f"  float32 weights against the {BATCH_RULE_GIB} GiB batch rule:  "
            f"{'ABOVE by' if rule32 < 0 else 'below by'} {abs(rule32) / GIB:5.2f} GiB"
            f"{' (no batch size, not even 1, can meet the rule)' if rule32 < 0 else ''}"
        )
        need = b32 + FREE_MARGIN_GIB * GIB
        left = (MACHINE_GIB - OTHER_STUDIES_GIB) * GIB - need
        print(
            f"  float32 weights + {FREE_MARGIN_GIB} GiB free margin against {MACHINE_GIB} - {OTHER_STUDIES_GIB} = "
            f"{MACHINE_GIB - OTHER_STUDIES_GIB} GiB: {'short by' if left < 0 else 'spare'} {abs(left) / GIB:5.2f} GiB"
        )
        head16 = PEAK_CAP_GIB * GIB - b16
        print(f"  16-bit weights against the {PEAK_CAP_GIB} GiB peak cap:    below the cap by {head16 / GIB:5.2f} GiB")
        print()
    total16 = sum(2 * n for _, n, _, _ in MODELS)
    total32 = sum(4 * n for _, n, _, _ in MODELS)
    print(f"all four, 16-bit:  {fmt(total16)}  (one model in memory at a time; the sum is not a requirement)")
    print(f"all four, float32: {fmt(total32)}")


if __name__ == "__main__":
    main()
