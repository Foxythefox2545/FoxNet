"""FNTP Receiver extension: adds a tab and a quick-open toolbar button."""
from __future__ import annotations
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from fntp_core import prepare_transfer
from receiver_core import ReceiverError, stage_package

PLUGIN_ID = "fntp-receiver"

def create_tab(parent: tk.Misc, app: object) -> None:
    tk.Label(parent, text="FNTP Receiver — local staging test", bg="#07111f",
        fg="#32c8ef", font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=22, pady=(22, 6))
    tk.Label(parent, text="Test receiver-side validation by staging a selected .fnp package on this PC. "
        "This does not open a network port or connect to a router.", bg="#07111f",
        fg="#9bb0c8", wraplength=800, justify="left").pack(anchor="w", padx=22, pady=(0, 14))
    package_var = tk.StringVar()
    folder_var = tk.StringVar(value=str(Path.home() / "FoxNet-Staging"))
    def choose_package():
        selected = filedialog.askopenfilename(title="Choose an FNP package to receive",
            filetypes=[("FoxNet Plugin Package", "*.fnp")])
        if selected: package_var.set(selected)
    def choose_folder():
        selected = filedialog.askdirectory(title="Choose receiver staging folder")
        if selected: folder_var.set(selected)
    row = tk.Frame(parent, bg="#07111f")
    row.pack(fill="x", padx=22, pady=5)
    ttk.Button(row, text="Choose .fnp package", command=choose_package).pack(side="left")
    ttk.Entry(parent, textvariable=package_var).pack(fill="x", padx=22, pady=5)
    row2 = tk.Frame(parent, bg="#07111f")
    row2.pack(fill="x", padx=22, pady=(12, 5))
    ttk.Button(row2, text="Choose staging folder", command=choose_folder).pack(side="left")
    ttk.Entry(parent, textvariable=folder_var).pack(fill="x", padx=22, pady=5)
    output = tk.Text(parent, height=12, bg="#101f32", fg="#eaf4ff",
        insertbackground="#eaf4ff", relief="flat", wrap="word", font=("Consolas", 9))
    output.pack(fill="both", expand=True, padx=22, pady=14)
    output.insert("1.0", "Receiver idle. Select a package and staging folder.")
    output.configure(state="disabled")
    def show_result(value):
        output.configure(state="normal"); output.delete("1.0", "end")
        output.insert("1.0", value); output.configure(state="disabled")
    def stage_selected():
        package, staging = package_var.get().strip(), folder_var.get().strip()
        if not package or not staging:
            messagebox.showwarning("FNTP Receiver", "Choose a package and staging folder."); return
        try:
            offer = prepare_transfer(package)
            with Path(package).open("rb") as stream:
                result = stage_package(stream, staging, expected_size=offer["package_size"],
                    expected_sha256=offer["sha256"], expected_plugin_id=offer["plugin_id"],
                    expected_plugin_version=offer["plugin_version"])
            show_result("PACKAGE STAGED — LOCAL TEST\\n\\n"
                f"State: {result['state']}\\nPlugin: {result['plugin_id']}\\n"
                f"Version: {result['plugin_version']}\\nSize: {result['package_size']} bytes\\n"
                f"SHA-256: {result['sha256']}\\nSaved to: {result['staged_path']}\\n\\n"
                "Installed: NO\\nExecution: DISABLED\\nNetwork transfer: NOT USED")
        except (OSError, ValueError, ReceiverError) as exc:
            show_result("RECEIVE REJECTED\\n\\n" + str(exc))
            messagebox.showerror("FNTP Receiver", str(exc))
    ttk.Button(parent, text="Validate and stage package", command=stage_selected).pack(
        anchor="e", padx=22, pady=(0, 16))

def register(app) -> None:
    tab = app.add_extension_tab(PLUGIN_ID + ".tab", "FNTP Receiver", create_tab)
    app.add_extension_button(PLUGIN_ID + ".open", "Open FNTP Receiver",
                             lambda: app.tabs.select(tab))
