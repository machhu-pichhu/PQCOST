import oqs
import time
import statistics

ITERATIONS = 100
MESSAGE = b"PQCost benchmark test message 2026"

print("Running PQC benchmarks - 100 iterations each...")
print()

# ── KEM algorithms (Kyber) ──────────────────────────────
kem_algs = [
    ('ML-KEM-512',  'Kyber512'),
    ('ML-KEM-768',  'Kyber768'),
    ('ML-KEM-1024', 'Kyber1024'),
]

print("=== KEY ENCAPSULATION MECHANISMS (KEM) ===")
print(f"{'Algorithm':<14} {'KeyGen(ms)':<12} {'Encaps(ms)':<12} {'Decaps(ms)':<12} {'PubKey(B)':<11} {'Ciphertext(B)'}")
print("-" * 75)

for name, alg in kem_algs:
    # Key generation times
    kg_times = []
    enc_times = []
    dec_times = []

    for _ in range(ITERATIONS):
        # Key generation
        start = time.perf_counter()
        kem = oqs.KeyEncapsulation(alg)
        public_key = kem.generate_keypair()
        end = time.perf_counter()
        kg_times.append((end - start) * 1000)

        # Encapsulation
        start = time.perf_counter()
        ciphertext, shared_secret_enc = kem.encap_secret(public_key)
        end = time.perf_counter()
        enc_times.append((end - start) * 1000)

        # Decapsulation
        start = time.perf_counter()
        shared_secret_dec = kem.decap_secret(ciphertext)
        end = time.perf_counter()
        dec_times.append((end - start) * 1000)

    pub_key_size = len(public_key)
    cipher_size = len(ciphertext)

    print(f"{name:<14} {statistics.median(kg_times):<12.4f} {statistics.median(enc_times):<12.4f} {statistics.median(dec_times):<12.4f} {pub_key_size:<11} {cipher_size}")

print()

# ── Signature algorithms (Dilithium) ───────────────────
sig_algs = [
    ('ML-DSA-44', 'ML-DSA-44'),
    ('ML-DSA-65', 'ML-DSA-65'),
]

print("=== DIGITAL SIGNATURE ALGORITHMS (DSA) ===")
print(f"{'Algorithm':<14} {'KeyGen(ms)':<12} {'Sign(ms)':<12} {'Verify(ms)':<12} {'PubKey(B)':<11} {'Signature(B)'}")
print("-" * 75)

for name, alg in sig_algs:
    kg_times = []
    sign_times = []
    verify_times = []

    for _ in range(ITERATIONS):
        # Key generation
        start = time.perf_counter()
        sig = oqs.Signature(alg)
        public_key = sig.generate_keypair()
        end = time.perf_counter()
        kg_times.append((end - start) * 1000)

        # Signing
        start = time.perf_counter()
        signature = sig.sign(MESSAGE)
        end = time.perf_counter()
        sign_times.append((end - start) * 1000)

        # Verification
        verifier = oqs.Signature(alg)
        start = time.perf_counter()
        is_valid = verifier.verify(MESSAGE, signature, public_key)
        end = time.perf_counter()
        verify_times.append((end - start) * 1000)

    pub_key_size = len(public_key)
    sig_size = len(signature)

    print(f"{name:<14} {statistics.median(kg_times):<12.4f} {statistics.median(sign_times):<12.4f} {statistics.median(verify_times):<12.4f} {pub_key_size:<11} {sig_size}")

print()
print("Done. Screenshot this entire output.")