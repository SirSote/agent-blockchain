# Chain

Private repo for **Agent Blockchain** only.

Public Bitcoin search. An address, a transaction id, or the large outputs in the latest blocks. A watchlist is addresses you add yourself.

The chain shows amounts and scripts. It does not show a person's name. No key. No wallet. No trade.

## Code

Working copy: `~/src/agent-blockchain/`

```bash
python3 scan.py address 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
python3 scan.py tx <txid>
python3 scan.py whales --min 10 --blocks 1
python3 scan.py watch <address> --label genesis
python3 scan.py watched
python3 -m unittest test_scan.py
```

A whale line is an output of at least 10 BTC. `--min` changes the cutoff. The scan reads at most 3 recent blocks.

## Site

`site/` is the Chain page source. The live deploy still comes from `sirsote-website/p/chain/` until that path is changed on purpose.

Live: `https://www.sirsote.com/p/chain/`

The browser watchlist stays in that browser.

## Notes

Vault copy: `.sote/agent-blockchain/`

Boxes: `CHECKLIST.md`. Status: `STATUS.md`.

More work waits until he opens this project again.
