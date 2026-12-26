# Agent Blockchain checklist

Checked 2026-12-26. Chain only. Public Bitcoin search.

Code: `~/src/agent-blockchain/`  
Repo: private `SirSote/agent-blockchain`  
Vault notes: `.sote/agent-blockchain/`  
Live page: `https://www.sirsote.com/p/chain/`

Tick a box only when you did it. No keys. No wallet. No names. Do not sell the room.

## Locked

- [x] Job is public Bitcoin search: address, transaction, large outputs, watchlist
- [x] Data comes from mempool.space. No API key
- [x] CLI exists: `scan.py`
- [x] Python tests passed on 2026-12-26: 8 tests
- [x] Site page exists at `/p/chain/`
- [x] Live page loaded on 2026-12-26
- [x] Live address search returned the genesis address balance and recent transactions
- [x] Live Large prints returned outputs of 10 BTC or more from the latest block
- [x] Page says the chain does not name the holder
- [x] Browser watchlist stays in that browser
- [x] CLI watchlist file is gitignored
- [x] Own private repo: `SirSote/agent-blockchain`

## Later

- [ ] Recheck the live page on a phone: search, large prints, track, remove
- [ ] Run `site/chain.test.js` on a working Node
- [ ] Site address view can show unconfirmed balance, same as the CLI
- [ ] Site transaction view can show inputs, same as the CLI
- [ ] CLI `watched` can refresh each saved address
- [ ] Decide whether the live page should deploy from this repo

## Still closed

- [ ] No private keys, seed phrases, or wallet connect
- [ ] No claim that an address belongs to a person
- [ ] No trade, send, or charge from this tool
- [ ] Do not hand sirsote.com to a client or employer as a portfolio
- [ ] Do not fold Chain into another project's repo
