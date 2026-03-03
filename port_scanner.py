"""
Port Scanner Lite - Fast minimal network port scanner
"""
import socket
import sys
import concurrent.futures
from datetime import datetime

COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 3306: "MySQL",
    5432: "PostgreSQL", 6379: "Redis", 8080: "HTTP-Alt", 8443: "HTTPS-Alt", 27017: "MongoDB"
}

def scan_port(host: str, port: int, timeout: float = 0.5) -> dict | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            result = s.connect_ex((host, port))
            if result == 0:
                service = COMMON_PORTS.get(port, "Unknown")
                try:
                    banner = s.recv(1024).decode(errors='ignore').strip()
                except:
                    banner = ""
                return {"port": port, "service": service, "banner": banner[:50]}
    except Exception:
        pass
    return None

def scan(host: str, ports: list):
    print(f"\n🔍 Port Scanner Lite")
    print(f"   Target : {host}")
    print(f"   Ports  : {len(ports)}")
    print(f"   Start  : {datetime.now().strftime('%H:%M:%S')}")
    print(f"\n{'PORT':<8} {'SERVICE':<15} {'STATUS':<10} BANNER")
    print("-" * 55)
    open_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=100) as ex:
        futures = {ex.submit(scan_port, host, p): p for p in ports}
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                open_count += 1
                print(f"{result['port']:<8} {result['service']:<15} \033[32mOPEN\033[0m      {result['banner']}")
    print(f"\n[*] Scan complete. {open_count} open ports found.\n")

if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    ports = list(range(1, 1025)) if len(sys.argv) < 3 else list(map(int, sys.argv[2].split(",")))
    scan(host, ports)
