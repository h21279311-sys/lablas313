import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse

COMMON_PORTS = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    25: "SMTP",
    53: "DNS",
    80: "HTTP",
    110: "POP3",
    143: "IMAP",
    443: "HTTPS",
    445: "SMB",
    3306: "MySQL",
    3389: "RDP",
    5432: "PostgreSQL",
    6379: "Redis",
    8080: "HTTP-Alt",
    8443: "HTTPS-Alt",
}


def extract_host(raw_target: str) -> str:
    value = raw_target.strip()
    if not value:
        return ""
    if "://" in value:
        parsed = urlparse(value)
        host = parsed.hostname or ""
    else:
        host = value.split("/")[0].split(":")[0].strip()
    return host


def scan_single_port(host: str, port: int, timeout: float = 1.0):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        status = sock.connect_ex((host, port))
        return port, status == 0


def run_target_scan(raw_target: str, log_callback, stop_flag):
    host = extract_host(raw_target)
    if not host:
        log_callback("[!] Enter a true ip or url")
        return

    log_callback(f"[*] URL: {raw_target.strip()}")
    log_callback(f"[*] TARGET_HOST : {host}")

    try:
        ip_address = socket.gethostbyname(host)
        log_callback(f"[+] IP : {ip_address}")
    except socket.gaierror as exc:
        log_callback(f"[-] FAILD_TO_RESOLVE_HOST : {exc}")
        return

    # محاولة معرفة اسم المضيف العكسي (PTR) إن توفر
    try:
        reverse_name = socket.gethostbyaddr(ip_address)[0]
        log_callback(f"[+] Reverse DNS: {reverse_name}")
    except Exception:
        log_callback("[i] Reverse DNS: noting")

    log_callback(f"[*] THE_SCAN_IS_START : {len(COMMON_PORTS)}")
    open_ports = []

    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = {
            executor.submit(scan_single_port, ip_address, port): port
            for port in sorted(COMMON_PORTS.keys())
        }
        for future in as_completed(futures):
            if stop_flag.is_set():
                log_callback("[!] THE SCAN STOPPED FROM YOU !")
                break
            port, is_open = future.result()
            service = COMMON_PORTS.get(port, "Unknown")
            if is_open:
                open_ports.append((port, service))
                log_callback(f"[OPEN] Port {port}/tcp  -->  {service}")

    log_callback("----------------------------------------")
    if open_ports:
        summary = ", ".join(f"{p} ({s})" for p, s in sorted(open_ports))
        log_callback(f"[+] OPEN_HOSTS : ({len(open_ports)}): {summary}")
    else:
        log_callback("[-] NO HOST FOUND !")
    log_callback("[✓] THE SCAN IS DOWN ... ! ")