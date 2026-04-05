#!/usr/bin/env python3
import os
import re
import glob

# Set to L2C because your ChampSim output shows the prefetcher operating at the L2 Cache
CACHE_LEVEL = "L2C"

# Regex patterns to extract the numbers from the text
load_pattern = re.compile(rf'cpu0->cpu0_{CACHE_LEVEL}\s+LOAD\s+ACCESS:\s+\d+\s+HIT:\s+\d+\s+MISS:\s+(\d+)\s+MSHR_MERGE:\s+(\d+)')
pref_pattern = re.compile(rf'cpu0->cpu0_{CACHE_LEVEL}\s+PREFETCH REQUESTED:\s+\d+\s+ISSUED:\s+(\d+)\s+USEFUL:\s+(\d+)')

def analyze_trace(filepath):
    load_misses = 0
    late_prefetches = 0  # LOAD MSHR_MERGE
    issued = 0
    useful = 0
    
    with open(filepath, 'r') as f:
        for line in f:
            # Look for L2C Load stats
            if f'cpu0->cpu0_{CACHE_LEVEL} LOAD' in line and 'ACCESS:' in line:
                match = load_pattern.search(line)
                if match:
                    load_misses = int(match.group(1))
                    late_prefetches = int(match.group(2))
            
            # Look for L2C Prefetch stats
            elif f'cpu0->cpu0_{CACHE_LEVEL} PREFETCH REQUESTED:' in line:
                match = pref_pattern.search(line)
                if match:
                    issued = int(match.group(1))
                    useful = int(match.group(2))
                    
    return load_misses, late_prefetches, issued, useful

def main():
    # Find all .txt files in the current directory
    files = glob.glob('*.txt')
    if not files:
        print("No .txt trace files found in the current directory.")
        return

    # Print Table Header
    print(f"{'Trace File':<40} | {'Accuracy (%)':<15} | {'Coverage (%)':<15} | {'Lateness (%)':<15}")
    print("-" * 94)

    for file in sorted(files):
        load_misses, late_prefetches, issued, useful = analyze_trace(file)
        
        # 1. Accuracy = Useful Prefetches / Total Prefetches Issued
        accuracy = (useful / issued) * 100 if issued > 0 else 0.0
        
        # 2. Coverage = Misses Eliminated / Total Misses 
        # Baseline total misses = load_misses + late_prefetches + useful (eliminated misses)
        misses_eliminated = useful
        total_misses = load_misses + late_prefetches + useful 
        coverage = (misses_eliminated / total_misses) * 100 if total_misses > 0 else 0.0
        
        # 3. Lateness = Late Prefetches / Useful Prefetches
        lateness = (late_prefetches / useful) * 100 if useful > 0 else 0.0
        
        # Print row
        print(f"{file:<40} | {accuracy:<15.2f} | {coverage:<15.2f} | {lateness:<15.2f}")

if __name__ == "__main__":
    main()
