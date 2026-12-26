import json
import tempfile
import unittest
from pathlib import Path

import scan

ADDRESS = {
    "address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
    "chain_stats": {
        "funded_txo_sum": 500_000_000,
        "spent_txo_sum": 100_000_000,
        "tx_count": 2,
    },
    "mempool_stats": {"funded_txo_sum": 10_000, "spent_txo_sum": 0},
}

TX = {
    "txid": "ab" * 32,
    "status": {"confirmed": True, "block_height": 800_000},
    "vin": [
        {"prevout": {"scriptpubkey_address": "1abc", "value": 250_000_000}},
    ],
    "vout": [
        {"n": 0, "scriptpubkey_address": "bc1qexample", "value": 1_500_000_000},
        {"n": 1, "scriptpubkey_address": "3change", "value": 49_000_000},
    ],
}


class ClassifyTests(unittest.TestCase):
    def test_txid(self):
        self.assertEqual(scan.classify("ab" * 32), "tx")

    def test_address(self):
        self.assertEqual(scan.classify("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"), "address")
        self.assertEqual(scan.classify("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"), "address")

    def test_rejects_a_sentence(self):
        self.assertEqual(scan.classify("send the coins"), "bad")


class ReadTests(unittest.TestCase):
    def test_balance_is_funded_minus_spent(self):
        self.assertEqual(scan.confirmed_balance(ADDRESS), 400_000_000)
        self.assertEqual(scan.unconfirmed_balance(ADDRESS), 10_000)

    def test_whale_outputs_keep_the_large_ones(self):
        rows = scan.whale_outputs([TX], 10 * scan.SATS)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["address"], "bc1qexample")
        self.assertEqual(rows[0]["sats"], 1_500_000_000)

    def test_address_render_names_no_one(self):
        text = scan.render_address(ADDRESS, [TX])
        self.assertIn("4 BTC", text)
        self.assertIn("A balance is not a name.", text)

    def test_tx_render_lists_both_sides(self):
        text = scan.render_tx(TX)
        self.assertIn("bc1qexample", text)
        self.assertIn("block 800000", text)

    def test_watchlist_replaces_the_same_address(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "watches.jsonl"
            scan.save_watch("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "genesis", path)
            scan.save_watch("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "again", path)
            rows = scan.load_watches(path)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["label"], "again")
            saved = path.read_text()
            self.assertEqual(json.loads(saved), rows[0])


if __name__ == "__main__":
    unittest.main()
