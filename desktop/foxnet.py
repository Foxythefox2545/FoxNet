import json
import socket
import subprocess
import tkinter as tk
import urllib.request
import webbrowser
from tkinter import messagebox, ttk

BG = "#0b1220"
PANEL = "#121e30"
CYAN = "#35d6e8"
FG = "#e8f1fb"

def windows_network_info():
    info = {"hostname": socket.gethostname(), "ipv4": "Unavailable", "gateway": "Unavailable", "dns": "See ipconfig /all"}
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("1.1.1.1", 80))
        info["ipv4"] = s.getsockname()[0]
        s.close()
    except OSError:
        try:
            info["ipv4"] = socket.gethostbyname(socket.gethostname())
        except OSError:
            pass
    if __import__("os").name == "nt":
        try:
            output = subprocess.check_output(["ipconfig"], text=True, errors="replace")
            for line in output.splitlines():
                low = line.lower()
                if "default gateway" in low and ":" in line:
                    candidate = line.split(":", 1)[1].strip()
                    if candidate and "." in candidate:
                        info["gateway"] = candidate
                        break
        except Exception:
            pass
    return info

class FoxNet(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FoxNet • Network Manager")
        self.geometry("760x570")
        self.minsize(650, 500)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TButton", padding=8)
        tk.Label(self, text="FOXNET", bg=BG, fg=CYAN, font=("Segoe UI", 25, "bold")).pack(anchor="w", padx=24, pady=(20, 0))
        tk.Label(self, text="Universal network information • Read-only mode", bg=BG, fg=FG, font=("Segoe UI", 10)).pack(anchor="w", padx=26, pady=(0, 18))
        self.info = windows_network_info()
        panel = tk.Frame(self, bg=PANEL, padx=18, pady=15)
        panel.pack(fill="x", padx=24)
        self.rows = {}
        for label, key in [("Computer", "hostname"), ("Local IPv4", "ipv4"), ("Default gateway", "gateway"), ("DNS", "dns")]:
            row = tk.Frame(panel, bg=PANEL)
            row.pack(fill="x", pady=6)
            tk.Label(row, text=label, width=19, anchor="w", bg=PANEL, fg="#9fb2c9", font=("Segoe UI", 10)).pack(side="left")
            value = tk.Label(row, text=self.info[key], anchor="w", bg=PANEL, fg=FG, font=("Segoe UI", 10, "bold"))
            value.pack(side="left", fill="x", expand=True)
            self.rows[key] = value
        actions = tk.Frame(self, bg=BG)
        actions.pack(fill="x", padx=24, pady=18)
        ttk.Button(actions, text="Refresh IP information", command=self.refresh).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Check internet", command=self.check_internet).pack(side="left", padx=8)
        tk.Label(self, text="Router administration", bg=BG, fg=CYAN, font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=25, pady=(8, 5))
        router = tk.Frame(self, bg=BG)
        router.pack(fill="x", padx=24)
        self.gateway_entry = ttk.Entry(router)
        self.gateway_entry.pack(side="left", fill="x", expand=True, ipady=5)
        if self.info["gateway"] != "Unavailable":
            self.gateway_entry.insert(0, self.info["gateway"])
        ttk.Button(router, text="Open login page", command=self.open_router).pack(side="left", padx=8)
        tk.Label(self, text="FoxNet never stores router passwords or changes router settings. Only open administration pages for networks you are authorized to manage.", wraplength=690, justify="left", bg=BG, fg="#9fb2c9", font=("Segoe UI", 9)).pack(anchor="w", padx=25, pady=20)

    def refresh(self):
        self.info = windows_network_info()
        for key, widget in self.rows.items():
            widget.config(text=self.info[key])
        self.gateway_entry.delete(0, "end")
        if self.info["gateway"] != "Unavailable":
            self.gateway_entry.insert(0, self.info["gateway"])

    def check_internet(self):
        try:
            urllib.request.urlopen("https://www.google.com/generate_204", timeout=5).close()
            messagebox.showinfo("FoxNet", "Internet connection is reachable.")
        except Exception as exc:
            messagebox.showwarning("FoxNet", f"Internet check failed or was blocked.\n{exc}")

    def open_router(self):
        address = self.gateway_entry.get().strip()
        if not address:
            messagebox.showwarning("FoxNet", "Enter your router's gateway address first.")
            return
        if "://" not in address:
            address = "http://" + address
        if not address.startswith(("http://", "https://")):
            messagebox.showerror("FoxNet", "Use an HTTP or HTTPS router address.")
            return
        webbrowser.open(address)

if __name__ == "__main__":
    FoxNet().mainloop()
