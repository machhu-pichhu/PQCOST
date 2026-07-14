import time
import statistics
from cryptography.hazmat.primitives.asymmetric import rsa, ec
from cryptography.hazmat.backends import default_backend

def benchmark(label, func, n=100):
    times = []
    for i in range(n):
        start = time.perf_counter()
        func()
        end = time.perf_counter()
        times.append((end - start) * 1000)
    avg = statistics.mean(times)
    med = statistics.median(times)
    print(f"{label}: Avg={avg:.2f}ms Median={med:.2f}ms")

print("Running benchmarks...")
benchmark("RSA-2048", lambda: rsa.generate_private_key(65537, 2048, default_backend()))
benchmark("RSA-4096", lambda: rsa.generate_private_key(65537, 4096, default_backend()))
benchmark("ECC P-256", lambda: ec.generate_private_key(ec.SECP256R1(), default_backend()))
benchmark("ECC P-384", lambda: ec.generate_private_key(ec.SECP384R1(), default_backend()))
print("Done.")