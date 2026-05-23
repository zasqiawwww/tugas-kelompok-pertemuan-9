import socket
import threading
import sys

LOCAL_FILES = ["DataRiset.pdf", "Laporan.docx"]

def register_file(filename):
    if filename not in LOCAL_FILES:
        LOCAL_FILES.append(filename)
        print(f"[REGISTER] File '{filename}' berhasil didaftarkan.")
    else:
        print(f"[INFO] File '{filename}' sudah ada.")

# PENGGUNAAN: python p2p_node.py <IP_SAYA> <PORT_SAYA>
if len(sys.argv) < 3:
    print("Format salah! Gunakan: python p2p_node.py <IP_SAYA> <PORT_SAYA>")
    sys.exit()

MY_IP = sys.argv[1]
MY_PORT = int(sys.argv[2])

search_counter = 0
counter_lock = threading.Lock()

# WAJIB SAMA DI SEMUA NOTEBOOK
KNOWN_PEERS = [
    ('192.168.156.14', 5001),
    ('192.168.156.73', 5001),
    ('192.168.156.65', 5001)
]

def handle_client(conn, addr):
    global search_counter
    try:
        data = conn.recv(1024).decode()
        if data.startswith("SEARCH"):
            filename = data.split(":")[1]
            with counter_lock:
                search_counter += 1
                print(f"[COUNTER] Total SEARCH diterima: {search_counter}")
            print(f"\n[REQUEST] Peer {addr} mencari file: {filename}")
            if filename in LOCAL_FILES:
                conn.send(f"FOUND: '{filename}' ada di {MY_IP}:{MY_PORT}".encode())
            else:
                conn.send(f"NOT FOUND: '{filename}' tidak ada di {MY_IP}".encode())
    except:
        pass
    finally:
        conn.close()

def server_mode():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((MY_IP, MY_PORT))
    s.listen(5)
    print(f"[*] Node aktif di {MY_IP}:{MY_PORT}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr)).start()

def search_file(filename):
    for p_ip, p_port in KNOWN_PEERS:
        if p_ip == MY_IP and p_port == MY_PORT:
            continue
        try:
            c = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            c.settimeout(2)
            c.connect((p_ip, p_port))
            c.send(f"SEARCH:{filename}".encode())
            response = c.recv(1024).decode()
            print(f"[RESPONSE] Dari {p_ip}:{p_port} -> {response}")
            c.close()
        except:
            print(f"[ERROR] Peer {p_ip} tidak dapat dijangkau.")

# 1. Jalankan server di background
threading.Thread(target=server_mode, daemon=True).start()

# 2. Main Loop UI — hanya 1 loop
while True:
    print("\n--- P2P MENU ---")
    cmd = input("1. Search File\n2. Register File\n3. Show Counter\n4. Exit\nPilihan: ")
    if cmd == '1':
        fname = input("Masukkan nama file: ")
        search_file(fname)
    elif cmd == '2':
        fname = input("Nama file yang mau didaftarkan: ")
        register_file(fname)
    elif cmd == '3':
        print(f"[COUNTER] Total SEARCH diterima node ini: {search_counter}")
    else:
        break