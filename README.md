# 📦 Phile

**Send a file straight from your laptop to a friend's. No upload to any cloud.**

Built with Python and [libp2p](https://libp2p.io).

## ✨ What it does

- 🔗 Share a file with one link
- 🔒 Encrypted connection between the two laptops
- ✅ Checks that the file arrived exactly as sent
- 🪶 One small Python file, for files under 10 MB

## 🧠 How it works

```
 Sender                                    Receiver
   |  1. share a file, get a link             |
   |  --------- send link by chat --------->  |
   |  <-------- 2. connect with libp2p -----  |
   |  --------- 3. send the file ---------->  |
   |                     4. check fingerprint |
```

The link holds the sender's **address** and the file's **fingerprint** (SHA-256).

## 🚀 Setup (Ubuntu)

```bash
sudo apt update
sudo apt install git python3-pip python3-venv
git clone https://github.com/anmoltyagi18/libp2p-.git
cd libp2p-
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 📤 Send a file

```bash
python phile.py share photo.jpg
```

Copy the link and **keep the window open**.

## 📥 Receive a file

```bash
python phile.py get "PASTE_LINK_HERE"
```

Your file appears as `received_photo.jpg`.

> Opened a new terminal? Run `source .venv/bin/activate` first.

## 🌍 Different Wi-Fi?

Phile asks your router to open a port (UPnP).

| Sender sees | Meaning |
|---|---|
| `Router found` | The link should also work from other networks |
| `Same Wi-Fi only` | Both laptops need to be on the same network |

Some internet providers and firewalls block incoming connections, so sharing across networks may not work everywhere.

## ⚠️ Good to know

- Anyone who has your link can download the file while you're sharing.
- Press `Ctrl + C` to stop sharing.
- The link changes every time you share.