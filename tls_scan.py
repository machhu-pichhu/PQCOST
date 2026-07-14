import ssl
import socket
import csv
from datetime import datetime

ORGANISATIONS = [
    # Mid-tier UK banks and building societies
    ("Yorkshire Building Society", "www.ybs.co.uk",                        "Financial"),
    ("Leeds Building Society",     "www.leedsbuildingsociety.co.uk",       "Financial"),
    ("Coventry Building Society",  "www.coventrybuildingsociety.co.uk",    "Financial"),
    ("Metro Bank",                 "www.metrobank.plc.uk",                 "Financial"),
    ("Aldermore Bank",             "www.aldermore.co.uk",                  "Financial"),
    ("Shawbrook Bank",             "www.shawbrook.co.uk",                  "Financial"),
    ("TSB Bank",                   "www.tsb.co.uk",                        "Financial"),
    ("First Direct",               "www.firstdirect.com",                  "Financial"),
    ("Skipton Building Society",   "www.skipton.co.uk",                    "Financial"),
    # NHS trusts
    ("Leeds Teaching Hospitals",   "www.leedsth.nhs.uk",                  "Healthcare"),
    ("Manchester NHS Trust",       "mft.nhs.uk",                           "Healthcare"),
    ("Birmingham NHS Trust",       "www.uhb.nhs.uk",                       "Healthcare"),
    ("Bristol NHS Trust",          "www.uhbristol.nhs.uk",                 "Healthcare"),
    ("Sheffield Teaching Hosp",    "www.sth.nhs.uk",                       "Healthcare"),
    ("Liverpool NHS Trust",        "www.liverpoolft.nhs.uk",               "Healthcare"),
    ("Newcastle NHS Trust",        "www.newcastle-hospitals.nhs.uk",       "Healthcare"),
    ("Nottingham NHS Trust",       "www.nuh.nhs.uk",                       "Healthcare"),
    # Local councils
    ("Leeds City Council",         "www.leeds.gov.uk",                     "Government"),
    ("Manchester City Council",    "www.manchester.gov.uk",                "Government"),
    ("Birmingham City Council",    "www.birmingham.gov.uk",                "Government"),
    ("Bristol City Council",       "www.bristol.gov.uk",                   "Government"),
    ("Sheffield City Council",     "www.sheffield.gov.uk",                 "Government"),
    ("Liverpool City Council",     "www.liverpool.gov.uk",                 "Government"),
    ("Nottingham City Council",    "www.nottinghamcity.gov.uk",            "Government"),
    ("Cardiff Council",            "www.cardiff.gov.uk",                   "Government"),
    # Control cases -- known PQC status
    ("Cloudflare (control)",       "www.cloudflare.com",                   "Control"),
    ("NCSC (control)",             "www.ncsc.gov.uk",                      "Control"),
]

def scan(org, domain, sector):
    result = {
        "Organisation": org,
        "Domain": domain,
        "Sector": sector,
        "TLS_Version": "Unknown",
        "Cipher_Suite": "Unknown",
        "Key_Bits": "Unknown",
        "PQC_Detected": "No",
        "Status": "OK",
        "Scanned": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as s:
                result["TLS_Version"] = s.version()
                cipher = s.cipher()
                if cipher:
                    result["Cipher_Suite"] = cipher[0]
                    result["Key_Bits"] = str(cipher[2])
                c = result["Cipher_Suite"].upper()
                if any(x in c for x in ["MLKEM", "ML-KEM", "KYBER", "X25519MLKEM"]):
                    result["PQC_Detected"] = "Yes"
    except socket.timeout:
        result["Status"] = "TIMEOUT"
    except ssl.SSLError as e:
        result["Status"] = "SSL_ERROR"
    except Exception as e:
        result["Status"] = "ERROR: " + str(e)[:40]
    return result

print("PQCost Pilot TLS Scan")
print("Date: " + datetime.now().strftime("%Y-%m-%d %H:%M"))
print("Scanning " + str(len(ORGANISATIONS)) + " UK organisations...")
print()
print("Organisation         Sector       TLS      PQC   Status")
print("-" * 65)

results = []
for org, domain, sector in ORGANISATIONS:
    r = scan(org, domain, sector)
    results.append(r)
    print(f"{org:<21} {sector:<12} {r['TLS_Version']:<8} {r['PQC_Detected']:<5} {r['Status']}")

pqc_count = sum(1 for r in results if r["PQC_Detected"] == "Yes")
ok_count  = sum(1 for r in results if r["Status"] == "OK")

print()
print("=" * 65)
print("RESULTS SUMMARY")
print("=" * 65)
print("Total scanned:        " + str(len(results)))
print("Successfully reached: " + str(ok_count))
print("PQC detected:         " + str(pqc_count))
if ok_count > 0:
    print("PQC adoption rate:    " + str(round(pqc_count / ok_count * 100, 1)) + "% of reachable sites")
print()

for sector in ["Financial", "Healthcare", "Government", "Control"]:
    s = [r for r in results if r["Sector"] == sector and r["Status"] == "OK"]
    p = [r for r in s if r["PQC_Detected"] == "Yes"]
    if s:
        print("  " + sector.ljust(14) + str(len(p)) + "/" + str(len(s)) + " PQC-ready")

csv_path = r"C:\Users\tanji\OneDrive - University of Hertfordshire\Desktop\tls_scan_results.csv"
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print()
print("CSV saved to Desktop: tls_scan_results.csv")
print("Screenshot this entire terminal output for Appendix C.")