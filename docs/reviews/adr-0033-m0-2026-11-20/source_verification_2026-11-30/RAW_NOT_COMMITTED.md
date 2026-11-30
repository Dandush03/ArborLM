# The raw responses are not committed

The verification saved every response it relied on under `raw/` (about 30 MB: API JSON, licence and configuration texts, safetensors header ranges, PyPI metadata, and listings and a few source files of the `transformers` repository at three tags). They are kept on this machine at `experiments/_scratch/m0_source_verification_20261130/raw/` and their SHA-256 are in `SHA256SUMS.txt` here.

They are left out of git for one reason: GitHub's push protection flagged strings in one fetched third-party source file (`raw/github/v4.57.1__models_auto_modeling_auto.py`, lines 989 and 1044) as a possible secret. That file is upstream library source read from a public tag, not a credential of this project; the lead did not use the bypass link, because bypassing a security control is not the lead's to do, and removed the raw folder from the commit instead. The licence texts and configuration files of the four models are small and will be fetched again, hashed and recorded with ledger rows at stage D0b.

Astra review: NOT_PERFORMED
