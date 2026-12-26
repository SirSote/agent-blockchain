# Chain

Public Bitcoin search.

Look up an address, a transaction id, or the large outputs in the latest blocks. A watchlist is addresses you add yourself.

The chain shows amounts and scripts. It does not show a person's name. No API key. No wallet. No trade.

## Run it

```bash
python3 scan.py address 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
python3 scan.py tx <txid>
python3 scan.py whales --min 10 --blocks 1
python3 scan.py watch <address> --label genesis
python3 scan.py watched
python3 -m unittest test_scan.py
```

A whale line is an output of at least 10 BTC. `--min` changes the cutoff. The scan reads at most 3 recent blocks.

Data comes from the public mempool.space API.

## Page

`site/` is the browser page for the same search. The watchlist stays in that browser.

## What this shows

- Public API reads with no key
- Address, transaction, and large-output search
- A watchlist that stores only addresses and labels
- Tests for classify, balance, whale filter, and watchlist replace
