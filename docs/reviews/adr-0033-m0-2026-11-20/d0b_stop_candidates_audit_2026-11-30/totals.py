"""Item 5: conservative cumulative totals for the human lead's ruling (integer bytes). Run: python3 -I totals.py"""
LIMIT = 50_000_000_000
BASE = 1_502_260_446          # inventoried ledger total (33 rows, failed row included)
WT2 = 7_030_741               # WikiText-2, pre-ledger, ruling pending (choice 14)
M0_ROWS = 25_958_573 + 297_802  # M0 attempt-2 file of record, 14 wheels at full size + attempt 1's one real fetch (regex 2026.11.30)
LOWER_STRING_TIE = 2_078_383  # certifi 2026.11.20, pyyaml 6.0.4, charset-normalizer 3.5.3: named by M0 attempt-1 file, fetched 11-21/11-23, unpacked bytes
UPPER = 2_067_332_154         # every uv-cache entry born after 2026-11-15 (clerk's apparent bytes incl. 1,839 symlink bytes)
ON_1115 = 101_066_919         # uv-cache entries born on 2026-11-15 (clerk's apparent bytes)
INDEX_META = 26_368_440       # simple-v25 index metadata files modified after 2026-11-15 (cached size, not transfer)
A_BYTES = 2_178_846_706       # class (a), judged NOT A FETCH; shown only as a stress line
SET_B = 38_162_000_477
DATASETS = 1_000_000_000

rows = [
    ("1 minimum: ledger + M0 rows + 0 unledgered packages", BASE + M0_ROWS),
    ("2 = 1 + WikiText-2", BASE + WT2 + M0_ROWS),
    ("3 = 2 + lower bound, string-tied packages (2,078,383)", BASE + WT2 + M0_ROWS + LOWER_STRING_TIE),
    ("4 = 2 + upper bound, every post-11-15 cache entry (2,067,332,154)", BASE + WT2 + M0_ROWS + UPPER),
    ("5 = 4 + on-11-15 cache entries + post-11-15 index metadata", BASE + WT2 + M0_ROWS + UPPER + ON_1115 + INDEX_META),
    ("6 stress = 5 + class (a) bytes (judged not a fetch)", BASE + WT2 + M0_ROWS + UPPER + ON_1115 + INDEX_META + A_BYTES),
]
print(f"{'case':70s} {'before M0 fetch':>16s} {'+ set B + datasets':>20s} {'headroom':>16s} fits")
for name, pre in rows:
    post = pre + SET_B + DATASETS
    print(f"{name:70s} {pre:>16,d} {post:>20,d} {LIMIT - post:>16,d} {post <= LIMIT}")
print("M0 ceiling check (planned total incl. clerk's 1,150,000,000 allowance + 1 GB):", f"{BASE + SET_B + 1_150_000_000 + 1_000_000_000:,d}")
print("max unledgered bytes that still let set B + datasets fit (from case 2):", f"{LIMIT - (BASE + WT2 + M0_ROWS + SET_B + DATASETS):,d}")
