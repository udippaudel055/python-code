#!/bin/python3

import requests
import argparse
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

requests.packages.urllib3.disable_warnings()

# ---------------- GLOBAL ----------------
headers = {"User-Agent": "Mozilla/5.0 (DirBruteforce)"}
results = []

# ---------------- SCAN FUNCTION ----------------
def scan(url, path, extensions, output_box):
    for ext in extensions:
        full_url = f"{url}/{path}{ext}"
        try:
            r = requests.get(full_url, headers=headers, timeout=5, verify=False)
            if r.status_code in [200, 301, 302, 403]:
                output_box.insert(tk.END, f"[+] Found: {full_url} ({r.status_code})\n")
                output_box.see(tk.END)
                results.append(f"{full_url} ({r.status_code})")
        except:
            pass

# ---------------- START SCAN ----------------
def start_scan():
    output_box.delete(1.0, tk.END)
    results.clear()

    url = url_entry.get()
    wordlist = wordlist_entry.get()
    threads = int(threads_entry.get())
    ext_input = ext_entry.get()

    if not url.startswith(("http://", "https://")):
        messagebox.showerror("Error", "Include http:// or https://")
        return

    try:
        with open(wordlist, "r") as f:
            words = f.read().splitlines()
    except:
        messagebox.showerror("Error", "Wordlist not found")
        return

    extensions = [""]
    if ext_input:
        extensions += ["." + e.strip() for e in ext_input.split(",")]

    output_box.insert(tk.END, "[+] Scan started...\n")

    def threaded_scan():
        with ThreadPoolExecutor(max_workers=threads) as executor:
            for word in words:
                executor.submit(scan, url, word, extensions, output_box)
        output_box.insert(tk.END, "\n[✔] Scan completed\n")

    threading.Thread(target=threaded_scan, daemon=True).start()

# ---------------- SAVE OUTPUT ----------------
def save_results():
    if not results:
        messagebox.showinfo("Info", "No results to save")
        return

    file = filedialog.asksaveasfilename(defaultextension=".txt")
    if file:
        with open(file, "w") as f:
            for r in results:
                f.write(r + "\n")
        messagebox.showinfo("Saved", "Results saved successfully")

# ---------------- GUI ----------------
root = tk.Tk()
root.title("Directory Bruteforcer")
root.geometry("750x500")
root.resizable(False, False)

tk.Label(root, text="Target URL").place(x=20, y=20)
url_entry = tk.Entry(root, width=50)
url_entry.place(x=120, y=20)

tk.Label(root, text="Wordlist").place(x=20, y=60)
wordlist_entry = tk.Entry(root, width=50)
wordlist_entry.place(x=120, y=60)

tk.Label(root, text="Threads").place(x=20, y=100)
threads_entry = tk.Entry(root, width=10)
threads_entry.insert(0, "10")
threads_entry.place(x=120, y=100)

tk.Label(root, text="Extensions").place(x=20, y=140)
ext_entry = tk.Entry(root, width=30)
ext_entry.place(x=120, y=140)
tk.Label(root, text="(php,txt,js)").place(x=360, y=140)

tk.Button(root, text="Start Scan", width=15, command=start_scan).place(x=120, y=180)
tk.Button(root, text="Save Output", width=15, command=save_results).place(x=260, y=180)

output_box = scrolledtext.ScrolledText(root, width=90, height=15)
output_box.place(x=20, y=230)

root.mainloop()
