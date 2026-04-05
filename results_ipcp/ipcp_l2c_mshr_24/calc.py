#!/usr/bin/env python3
import sys
import os
import glob
import re

# Check if heading is provided
if len(sys.argv) < 2:
    print("Usage: ./calc.py \"Your Heading Name\"")
    sys.exit(1)

heading = sys.argv[1]
res_file = "res.txt"

# Regex patterns
ipc_pattern = re.compile(r'CPU 0 cumulative IPC:\s+([0-9.]+)')
load_pattern = re.compile(r'cpu0->(\S+)\s+LOAD\s+ACCESS:\s+\d+\s+HIT:\s+\d+\s+MISS:\s+(\d+)\s+MSHR_MERGE:\s+(\d+)')
pref_pattern = re.compile(r'cpu0->(\S+)\s+PREFETCH REQUESTED:\s+\d+\s+ISSUED:\s+(\d+)\s+USEFUL:\s+(\d+)')

def analyze_trace(filepath):
    loads = {}
    prefs = {}
    ipc = 0.0
    
    with open(filepath, 'r') as f:
        for line in f:
            if 'CPU 0 cumulative IPC:' in line and 'instructions:' in line:
                match = ipc_pattern.search(line)
                if match: ipc = float(match.group(1))
            elif ' LOAD ' in line and 'ACCESS:' in line:
                match = load_pattern.search(line)
                if match:
                    loads[match.group(1)] = {'misses': int(match.group(2)), 'mshr_merge': int(match.group(3))}
            elif ' PREFETCH REQUESTED:' in line:
                match = pref_pattern.search(line)
                if match:
                    prefs[match.group(1)] = {'issued': int(match.group(2)), 'useful': int(match.group(3))}
                    
    # Find active cache
    active_cache = None
    for cache, data in prefs.items():
        if data['issued'] > 0:
            active_cache = cache
            break
            
    # Fallback for baseline or incomplete traces
    if not active_cache:
        if not loads: return 0, 0, 0, 0, 0.0
        active_cache = 'cpu0_L2C' if 'cpu0_L2C' in loads else list(loads.keys())[0]
        
    load_misses = loads.get(active_cache, {'misses': 0})['misses']
    late_prefetches = loads.get(active_cache, {'mshr_merge': 0})['mshr_merge']
    issued = prefs.get(active_cache, {'issued': 0})['issued']
    useful = prefs.get(active_cache, {'useful': 0})['useful']
    
    return load_misses, late_prefetches, issued, useful, ipc

# Find trace files (ignore res.txt or the script itself)
traces = sorted([f for f in glob.glob('*.txt') if f != 'res.txt'])

if not traces:
    print("No trace files found in this directory.")
    sys.exit(0)

# APPEND to res.txt
with open(res_file, 'a') as out:
    # Write Heading
    out.write(f"\n{heading}\n")
    # Write Table Header
    out.write(f"{'Trace File':<40} | {'IPC':<8} | {'Accuracy (%)':<15} | {'Coverage (%)':<15} | {'Lateness (%)':<15}\n")
    out.write("-" * 105 + "\n")

    for trace in traces:
        load_misses, late_prefetches, issued, useful, ipc = analyze_trace(trace)
        
        # Calculate Metrics
        accuracy = (useful / issued) * 100 if issued > 0 else 0.0
        misses_eliminated = useful
        total_misses = load_misses + late_prefetches + useful 
        coverage = (misses_eliminated / total_misses) * 100 if total_misses > 0 else 0.0
        lateness = (late_prefetches / useful) * 100 if useful > 0 else 0.0
        
        # Write Row
        out.write(f"{trace:<40} | {ipc:<8.4f} | {accuracy:<15.2f} | {coverage:<15.2f} | {lateness:<15.2f}\n")

print(f"Successfully processed {len(traces)} files. Results appended to {res_file}.")
