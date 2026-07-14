# PQCost

A UK-focused framework for quantifying the cost of post-quantum 
cryptography migration.

MSc Cybersecurity -- University of Hertfordshire -- 2026
Student ID: 18057708

## What this project does
- Benchmarks classical (RSA, ECC) and post-quantum (ML-KEM, ML-DSA) 
  algorithms on standard enterprise hardware
- Scans UK organisations for PQC adoption via passive TLS inspection
- Produces a migration cost model calibrated to NCSC 2028/2031/2035 deadlines

## Requirements
Python 3.11, liboqs-python, cryptography library

## How to run the benchmarks
python benchmarking/pqc_bench.py

## How to run the TLS scanner
python scanning/tls_scan.py
