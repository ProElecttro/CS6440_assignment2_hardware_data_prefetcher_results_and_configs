#!/usr/bin/env python3

import json
import copy
import os
import sys

# -------------------------------
# INPUT ARGUMENT
# -------------------------------
if len(sys.argv) != 2:
    print("Usage: python3 generate_configs.py <prefetcher>")
    print("Options: ghb | ipcp | no | ipstride")
    sys.exit(1)

mode = sys.argv[1].lower()

PREFETCH_MAP = {
    "ghb": "ghb_stride",
    "ipcp": "adaptive_ipcp",
    "no": "no",
    "ipstride": "ip_stride"
}

if mode not in PREFETCH_MAP:
    print("Invalid mode. Use: ghb | ipcp | no | ipstride")
    sys.exit(1)

prefetch_name = PREFETCH_MAP[mode]

BASE_FILE = "base_config.json"
OUT_DIR = f"{mode}_configs"

os.makedirs(OUT_DIR, exist_ok=True)

with open(BASE_FILE, "r") as f:
    base = json.load(f)

# -------------------------------
# APPLY PREFETCHER
# -------------------------------
def apply_prefetch(cfg):
    cfg["L2C"]["prefetcher"] = prefetch_name

    # remove pq_size unless explicitly testing
    if "pq_size" in cfg["L2C"]:
        del cfg["L2C"]["pq_size"]

    return cfg

def save_config(cfg, name):
    path = os.path.join(OUT_DIR, f"{mode}_{name}.json")
    with open(path, "w") as f:
        json.dump(cfg, f, indent=2)
    print("Created:", path)

# -------------------------------
# GENERATORS
# -------------------------------

# ROB
for val in [128, 256, 320]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["ooo_cpu"][0]["rob_size"] = val
    save_config(cfg, f"rob_{val}")

# LQ
for val in [48, 96, 128]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["ooo_cpu"][0]["lq_size"] = val
    save_config(cfg, f"lq_{val}")

# ISSUE WIDTH
for val in [2, 6, 8]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cpu = cfg["ooo_cpu"][0]
    cpu["fetch_width"] = val
    cpu["decode_width"] = val
    cpu["dispatch_width"] = val
    cpu["execute_width"] = val
    cpu["retire_width"] = val
    save_config(cfg, f"issue_{val}")

# L1D MSHR
for val in [24, 32, 48, 64]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["L1D"]["mshr_size"] = val
    save_config(cfg, f"l1d_mshr_{val}")

# L2C MSHR
for val in [24, 32, 48, 64]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["L2C"]["mshr_size"] = val
    save_config(cfg, f"l2c_mshr_{val}")

# PREFETCH QUEUE (special case → allow pq_size)
for val in [16, 32, 64, 128]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["L2C"]["pq_size"] = val
    save_config(cfg, f"prefetchq_{val}")

# LLC SIZE
for val, name in [(3072, "3k"), (4096, "4k"), (6144, "6k"), (8192, "8k")]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["LLC"]["sets"] = val
    save_config(cfg, f"llc_{name}")

# ASSOCIATIVITY
for val in [8, 32]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["LLC"]["ways"] = val
    save_config(cfg, f"assoc_{val}")

# CACHE LINE SIZE
for val in [128, 256]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["block_size"] = val
    save_config(cfg, f"line_{val}")

# REPLACEMENT POLICY
for val in ["lru", "srrip"]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["LLC"]["replacement"] = val
    save_config(cfg, f"llc_{val}")

# DRAM CHANNELS
for val in [2, 4]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["physical_memory"]["channels"] = val
    save_config(cfg, f"dram_{val}ch")

# DRAM LATENCY
for val in [24, 32, 40]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["physical_memory"]["tCAS"] = val
    save_config(cfg, f"dram_lat_{val}")

# L2C LATENCY
for val in [8, 16, 20]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["L2C"]["latency"] = val
    save_config(cfg, f"l2c_lat_{val}")

# L1D LATENCY
for val in [2, 6]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["L1D"]["latency"] = val
    save_config(cfg, f"l1d_lat_{val}")

# PAGE SIZE
for val, name in [(65536, "64kb"), (512000, "500kb")]:
    cfg = apply_prefetch(copy.deepcopy(base))
    cfg["page_size"] = val
    save_config(cfg, f"page_{name}")

print(f"\n✅ All configs generated for: {mode}")
