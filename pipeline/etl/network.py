"""Second source: recent Bitcoin blocks from the public mempool.space API.

BRONZE: each API response is saved untouched as a JSON file.
SILVER: one clean row per block (typed, deduplicated, invalid blocks dropped).
The Elliptic model is not applied to this data: it is context about the same network, not model input.
"""
import json
import logging
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger(__name__)

REQUIRED = ("id", "height", "timestamp", "tx_count", "size", "weight")


def fetch_pages(http, base_url, pages):
    """Newest blocks first. Each call returns a page of blocks; the next page starts just below the last height."""
    out, start = [], None
    for _ in range(pages):
        url = f"{base_url}/v1/blocks" + (f"/{start}" if start is not None else "")
        batch = http.get_json(url)
        if not batch:
            break
        out.append(batch)
        start = batch[-1]["height"] - 1
        if start < 0:
            break
    return out


def save_bronze(pages, bronze_dir, run_id):
    """Write each response as it came, one file per page."""
    folder = Path(bronze_dir) / "network" / run_id
    folder.mkdir(parents=True, exist_ok=True)
    for i, page in enumerate(pages):
        (folder / f"blocks_page={i:03d}.json").write_text(json.dumps(page))
    return folder


def transform_blocks(pages):
    rows, seen, stats = [], set(), {"blocks_received": 0, "duplicate_dropped": 0, "invalid_dropped": 0}
    for page in pages:
        for block in page:
            stats["blocks_received"] += 1
            if any(block.get(key) is None for key in REQUIRED):
                stats["invalid_dropped"] += 1
                continue
            if block["height"] in seen:
                stats["duplicate_dropped"] += 1
                continue
            seen.add(block["height"])
            rows.append({
                "height": int(block["height"]),
                "block_hash": block["id"],
                "block_time": datetime.fromtimestamp(block["timestamp"], tz=timezone.utc),
                "tx_count": int(block["tx_count"]),
                "size_bytes": int(block["size"]),
                "weight": int(block["weight"]),
                "median_fee_sat_vb": (block.get("extras") or {}).get("medianFee"),
            })
    stats["kept"] = len(rows)
    return rows, stats


def collect_blocks(http, base_url, pages, bronze_dir, run_id):
    """Extract + bronze + transform. Returns (silver rows, stats)."""
    raw = fetch_pages(http, base_url, pages)
    save_bronze(raw, bronze_dir, run_id)
    rows, stats = transform_blocks(raw)
    stats["pages"] = len(raw)
    return rows, stats
