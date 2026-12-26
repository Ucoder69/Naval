# Naval

**Naval** `v0.9` is a lightweight, terminal-based E2EE LAN chat application built for developers, sysadmins, and privacy enthusiasts who need a dark, zero-cloud local communication channel. By keeping the interface in the terminal and traffic strictly on your local network, Naval provides a fast, zero-bloat alternative to conventional messaging apps.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)
![Encryption](https://img.shields.io/badge/Crypto-Curve25519%20%2B%20XChaCha20Poly1305-238636?style=flat-square)
![Network](https://img.shields.io/badge/Discovery-mDNS%20LAN-0077B5?style=flat-square)

---
## Features

- **End-to-End Encryption (E2EE):** Generates an ephemeral **Curve25519** keypair per session and derives a 32-byte shared symmetric key via **ECDH**, encrypting all payloads with **XChaCha20-Poly1305 (AEAD)**.
- **MITM Protection:** Generates a deterministic **12-digit safety number** (`XXXX-XXXX-XXXX`) from sorted public keys so peers can verify handshakes out-of-band.
- **Zero-Config LAN Discovery:** Built-in **mDNS autotuning** automatically discovers peers on the local network without manual IP hunting.
- Sustains **180 MB/s (1.4+ Gbps)** loopback / encrypted pipeline throughput

---
## Quick Start

```bash
# 1. Clone the repository
git clone [https://github.com/ucoder69/Naval.git](https://github.com/ucoder69/Naval.git)
cd Naval

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch Naval
python main_cli.py
```
---
## Chat Commands
 ```
|Command                - Description|
/quit                   - Ends chats with the host/client
/send [file_address]    - Start transfer of files to the sendee
/mode [status/modes]    - "/mode status" returns current status of the transfer chunk size and queue.
                           If followed by "/mode modes" changes mode manually to specified mode.
                           Below are supported modes:

|Mode     - Chunk size(MB) - Queue - Description|
balanced  - 2              - 32    - Default balanced throughput
normal*   - 3              - 32    - High throughput for constrained local links
turbo     - 4              - 64    - Higher throughput for fast local links
turbo+    - 8              - 128   - Maximum throughput for high-speed transfers

* This mode is exclusive to /mode function and cannot be picked up from auto-tune.
 ```

---
## Disclaimer

Naval `v0.9` is currently in **Active** development. While it uses standard cryptographic primitives via PyNaCl (libsodium), always verify safety numbers before transmitting sensitive data on untrusted networks. Known-peer key storage (TOFU / pinning) is currently in the works for `v1.0`.

---
