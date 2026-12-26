#!/usr/bin/env python3
"""Public Bitcoin search.

Looks up an address, a transaction, or the large outputs in the latest blocks.
A watchlist is addresses you chose to check again. The chain does not name the holder.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://mempool.space/api"
SATS = 100_000_000
WHALE_BTC = 10
ROOT = Path(__file__).resolve().parent
WATCHES = ROOT / "watches.jsonl"


def classify(query: str) -> str:
    text = query.strip()
    if len(text) == 64 and all(c in "0123456789abcdefABCDEF" for c in text):
        return "tx"
    if text.startswith("bc1") or text.startswith("1") or text.startswith("3"):
        if 26 <= len(text) <= 90 and " " not in text:
            return "address"
    return "bad"


def btc(sats: int) -> str:
    return f"{sats / SATS:.8f}".rstrip("0").rstrip(".")


def confirmed_balance(payload: dict) -> int:
    chain = payload["chain_stats"]
    return int(chain["funded_txo_sum"]) - int(chain["spent_txo_sum"])


def unconfirmed_balance(payload: dict) -> int:
    pool = payload.get("mempool_stats") or {}
    return int(pool.get("funded_txo_sum") or 0) - int(pool.get("spent_txo_sum") or 0)


def output_rows(tx: dict) -> list[dict]:
    rows = []
    for vout in tx.get("vout") or []:
        rows.append(
            {
                "n": vout.get("n"),
                "address": vout.get("scriptpubkey_address") or "",
                "sats": int(vout.get("value") or 0),
            }
        )
    return rows


def input_rows(tx: dict) -> list[dict]:
    rows = []
    for vin in tx.get("vin") or []:
        if vin.get("is_coinbase"):
            rows.append({"address": "coinbase", "sats": 0})
            continue
        prev = vin.get("prevout") or {}
        rows.append(
            {
                "address": prev.get("scriptpubkey_address") or "",
                "sats": int(prev.get("value") or 0),
            }
        )
    return rows


def whale_outputs(txs: list[dict], min_sats: int) -> list[dict]:
    found = []
    for tx in txs:
        for row in output_rows(tx):
            if row["sats"] >= min_sats and row["address"]:
                found.append({"txid": tx.get("txid") or "", **row})
    found.sort(key=lambda row: row["sats"], reverse=True)
    return found


def render_address(payload: dict, txs: list[dict]) -> str:
    chain = payload["chain_stats"]
    lines = [
        payload.get("address") or "",
        f"Confirmed   {btc(confirmed_balance(payload))} BTC",
        f"Unconfirmed {btc(unconfirmed_balance(payload))} BTC",
        f"Transactions {chain.get('tx_count', 0)}",
        "",
    ]
    for tx in txs[:8]:
        status = tx.get("status") or {}
        when = "unconfirmed" if not status.get("confirmed") else f"block {status.get('block_height')}"
        spent = sum(row["sats"] for row in input_rows(tx))
        received = sum(row["sats"] for row in output_rows(tx))
        lines.append(f"{tx.get('txid')}  {when}  in {btc(spent)}  out {btc(received)}")
    lines += ["", "A balance is not a name."]
    return "\n".join(lines)


def render_tx(tx: dict) -> str:
    status = tx.get("status") or {}
    state = "unconfirmed" if not status.get("confirmed") else f"block {status.get('block_height')}"
    lines = [tx.get("txid") or "", state, "", "In"]
    for row in input_rows(tx):
        who = row["address"] or "unknown"
        lines.append(f"  {btc(row['sats']):>16}  {who}")
    lines.append("Out")
    for row in output_rows(tx):
        who = row["address"] or "unknown"
        lines.append(f"  {btc(row['sats']):>16}  {who}")
    lines += ["", "A transaction does not name the holder."]
    return "\n".join(lines)


def render_whales(rows: list[dict], blocks: int, min_btc: float) -> str:
    lines = [f"Outputs of {min_btc:g} BTC or more in the last {blocks} block{'s' if blocks != 1 else ''}", ""]
    if not rows:
        lines.append("None in this window.")
    for row in rows:
        lines.append(f"{btc(row['sats']):>16} BTC  {row['address']}  {row['txid']}")
    lines += ["", "Size is not identity."]
    return "\n".join(lines)


def get_json(url: str, timeout: float = 20):
    req = urllib.request.Request(url, headers={"User-Agent": "sirsote-chain/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.load(resp)
    except urllib.error.URLError as exc:
        raise RuntimeError(f"chain request failed: {exc}") from exc


def lookup_address(address: str, getter=get_json) -> str:
    payload = getter(f"{API}/address/{address}")
    txs = getter(f"{API}/address/{address}/txs")
    return render_address(payload, txs if isinstance(txs, list) else [])


def lookup_tx(txid: str, getter=get_json) -> str:
    return render_tx(getter(f"{API}/tx/{txid}"))


def lookup_whales(min_btc: float, blocks: int, getter=get_json) -> str:
    if blocks < 1 or blocks > 3:
        raise ValueError("blocks must be 1, 2, or 3")
    tip = getter(f"{API}/blocks")
    if not isinstance(tip, list) or not tip:
        raise RuntimeError("no recent blocks")
    found = []
    for block in tip[:blocks]:
        txs = getter(f"{API}/block/{block['id']}/txs")
        found.extend(whale_outputs(txs if isinstance(txs, list) else [], int(min_btc * SATS)))
    return render_whales(found, blocks, min_btc)


def load_watches(path: Path = WATCHES) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def save_watch(address: str, label: str, path: Path = WATCHES) -> list[dict]:
    if classify(address) != "address":
        raise ValueError("that is not a Bitcoin address")
    rows = [row for row in load_watches(path) if row.get("address") != address]
    rows.append({"address": address, "label": label.strip()})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search the public Bitcoin chain.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    address = sub.add_parser("address")
    address.add_argument("value")
    tx = sub.add_parser("tx")
    tx.add_argument("value")
    whales = sub.add_parser("whales")
    whales.add_argument("--min", type=float, default=WHALE_BTC, dest="min_btc")
    whales.add_argument("--blocks", type=int, default=1)
    watch = sub.add_parser("watch")
    watch.add_argument("value")
    watch.add_argument("--label", default="")
    sub.add_parser("watched")
    args = parser.parse_args(argv)

    try:
        if args.cmd == "address":
            if classify(args.value) != "address":
                print("that is not a Bitcoin address", file=sys.stderr)
                return 2
            print(lookup_address(args.value))
        elif args.cmd == "tx":
            if classify(args.value) != "tx":
                print("that is not a transaction id", file=sys.stderr)
                return 2
            print(lookup_tx(args.value))
        elif args.cmd == "whales":
            print(lookup_whales(args.min_btc, args.blocks))
        elif args.cmd == "watch":
            rows = save_watch(args.value, args.label)
            print(f"watching {len(rows)}")
        else:
            rows = load_watches()
            if not rows:
                print("no addresses watched")
            for row in rows:
                label = f"  {row['label']}" if row.get("label") else ""
                print(f"{row['address']}{label}")
    except (RuntimeError, ValueError, KeyError, IndexError) as exc:
        print(f"could not read the chain: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
