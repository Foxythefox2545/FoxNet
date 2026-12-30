"""FoxNet Studio: create, validate and install .fnp packages."""
from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from fnp_core import (
    FnpError, build_package, inspect_package, install_package,
    list_installed, uninstall_plugin,
)

BG = "#07111f"
PANEL = "#101f32"
CYAN = "#32c8ef"
TEXT = "#eaf4ff"
MUTED = "#9bb0c8"


class FoxNetStudio(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("FoxNet Studio")
        self.geometry("920x680")
        self.minsize(760, 560)
        self.configure(bg=BG)
        self._style()
        self._header()
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0, 18))
        self.creator_tab = tk.Frame(self.tabs, bg=BG)
        self.flasher_tab = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(self.creator_tab, text="  Plugin Creator  ")
        self.tabs.add(self.flasher_tab, text="  Plugin Flasher  ")
        self._build_creator()
        self._build_flasher()
        self.refresh_installed()

    def _style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=TEXT, padding=(18, 10))
        style.map("TNotebook.Tab", background=[("selected", "#17334b")],
                  foreground=[("selected", CYAN)])
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        foreground=TEXT, rowheight=28)
        style.configure("Treeview.Heading", background="#17334b", foreground=CYAN,
                        relief="flat")
        style.configure("TButton", padding=(12, 8))
        style.configure("TEntry", padding=7)

    def _header(self) -> None:
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=25, pady=(20, 15))
        tk.Label(top, text="FOXNET STUDIO", bg=BG, fg=CYAN,
                 font=("Segoe UI", 24, "bold")).pack(anchor="w")
        tk.Label(top, text="Universal plugin package creator and installer  •  FNP 1.0",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

    def _label(self, parent, text: str, row: int) -> None:
        tk.Label(parent, text=text, bg=BG, fg=MUTED,
                 font=("Segoe UI", 10)).grid(
            row=row, column=0, sticky="w", padx=(0, 12), pady=7
        )

    def _entry(self, parent, row: int, variable: tk.StringVar) -> None:
        ttk.Entry(parent, textvariable=variable).grid(
            row=row, column=1, sticky="ew", pady=6
        )

    def _build_creator(self) -> None:
        frame = self.creator_tab
        tk.Label(frame, text="Create a universal FoxNet plugin package",
                 bg=BG, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(
            anchor="w", padx=22, pady=(20, 4)
        )
        tk.Label(frame, text="Build a metadata-only .fnp package. Plugin code is not executed.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(
            anchor="w", padx=22, pady=(0, 15)
        )
        form = tk.Frame(frame, bg=BG)
        form.pack(fill="x", padx=24)
        form.columnconfigure(1, weight=1)
        self.plugin_id = tk.StringVar(value="example.network-plugin")
        self.plugin_name = tk.StringVar(value="Example Network Plugin")
        self.plugin_version = tk.StringVar(value="0.1.0")
        self.plugin_author = tk.StringVar()
        self.plugin_description = tk.StringVar()
        self.plugin_capabilities = tk.StringVar(value="network.read")
        fields = [
            ("Plugin ID", self.plugin_id),
            ("Display name", self.plugin_name),
            ("Version", self.plugin_version),
            ("Author", self.plugin_author),
            ("Description", self.plugin_description),
            ("Capabilities (comma separated)", self.plugin_capabilities),
        ]
        for row, (label, variable) in enumerate(fields):
            self._label(form, label, row)
            self._entry(form, row, variable)

        note = tk.Frame(frame, bg=PANEL, padx=15, pady=12)
        note.pack(fill="x", padx=24, pady=18)
        tk.Label(note, text="FNP 1.0 package contents", bg=PANEL, fg=CYAN,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(note,
                 text="manifest.json  •  README.md  •  adapter.json (declarative, no executable operations)",
                 bg=PANEL, fg=TEXT, wraplength=760, justify="left").pack(
            anchor="w", pady=(5, 0)
        )
        ttk.Button(frame, text="Create .fnp package", command=self.create_package).pack(
            anchor="e", padx=24, pady=(2, 12)
        )

    def _build_flasher(self) -> None:
        frame = self.flasher_tab
        tk.Label(frame, text="Install and manage FoxNet plugins",
                 bg=BG, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(
            anchor="w", padx=22, pady=(20, 4)
        )
        tk.Label(frame, text="Packages are validated before installation. No plugin code is run.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(
            anchor="w", padx=22, pady=(0, 14)
        )
        actions = tk.Frame(frame, bg=BG)
        actions.pack(fill="x", padx=22, pady=(0, 12))
        ttk.Button(actions, text="Choose .fnp package", command=self.choose_package).pack(side="left")
        ttk.Button(actions, text="Refresh installed", command=self.refresh_installed).pack(
            side="left", padx=8
        )
        self.package_path = tk.StringVar()
        ttk.Entry(frame, textvariable=self.package_path).pack(
            fill="x", padx=22, pady=(0, 8)
        )
        self.package_details = tk.Text(
            frame, height=8, bg=PANEL, fg=TEXT, insertbackground=TEXT,
            relief="flat", wrap="word", font=("Consolas", 9)
        )
        self.package_details.pack(fill="x", padx=22, pady=(0, 14))
        self.package_details.insert("1.0", "Choose a .fnp package to inspect it.")
        self.package_details.configure(state="disabled")
        ttk.Button(frame, text="Validate and install package",
                   command=self.install_selected).pack(
            anchor="e", padx=22, pady=(0, 14)
        )
        tk.Label(frame, text="Installed plugins", bg=BG, fg=CYAN,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=22, pady=(0, 6))
        columns = ("name", "version", "id")
        self.plugin_tree = ttk.Treeview(frame, columns=columns, show="headings", height=7)
        self.plugin_tree.heading("name", text="Plugin")
        self.plugin_tree.heading("version", text="Version")
        self.plugin_tree.heading("id", text="Plugin ID")
        self.plugin_tree.column("name", width=250)
        self.plugin_tree.column("version", width=100)
        self.plugin_tree.column("id", width=300)
        self.plugin_tree.pack(fill="both", expand=True, padx=22, pady=(0, 8))
        ttk.Button(frame, text="Uninstall selected plugin",
                   command=self.uninstall_selected).pack(
            anchor="e", padx=22, pady=(0, 14)
        )

    def _set_details(self, text: str) -> None:
        self.package_details.configure(state="normal")
        self.package_details.delete("1.0", "end")
        self.package_details.insert("1.0", text)
        self.package_details.configure(state="disabled")

    def create_package(self) -> None:
        manifest = {
            "id": self.plugin_id.get().strip(),
            "name": self.plugin_name.get().strip(),
            "version": self.plugin_version.get().strip(),
            "author": self.plugin_author.get().strip(),
            "description": self.plugin_description.get().strip(),
            "capabilities": [
                item.strip() for item in self.plugin_capabilities.get().split(",")
                if item.strip()
            ],
        }
        destination = filedialog.asksaveasfilename(
            title="Save FoxNet plugin package",
            defaultextension=".fnp",
            filetypes=[("FoxNet Plugin Package", "*.fnp")],
            initialfile=(manifest["id"] or "plugin") + ".fnp",
        )
        if not destination:
            return
        try:
            readme = "# " + manifest["name"] + "\n\n" + manifest["description"]
            build_package(destination, manifest, readme)
            messagebox.showinfo("FoxNet Studio", f"Package created:\n{destination}")
            self.package_path.set(destination)
            self.inspect_selected()
            self.tabs.select(self.flasher_tab)
        except (FnpError, OSError) as exc:
            messagebox.showerror("Package creation failed", str(exc))

    def choose_package(self) -> None:
        path = filedialog.askopenfilename(
            title="Choose an FNP package",
            filetypes=[("FoxNet Plugin Package", "*.fnp"), ("All files", "*.*")],
        )
        if path:
            self.package_path.set(path)
            self.inspect_selected()

    def inspect_selected(self) -> bool:
        path = self.package_path.get().strip()
        if not path:
            return False
        try:
            result = inspect_package(path)
            manifest = result["manifest"]
            details = (
                "VALID FNP PACKAGE\n\n"
                f"Name: {manifest['name']}\n"
                f"ID: {manifest['id']}\n"
                f"Version: {manifest['version']}\n"
                f"Author: {manifest['author']}\n"
                f"Description: {manifest['description']}\n"
                f"Capabilities: {', '.join(manifest.get('capabilities', [])) or 'None'}\n"
                f"Files: {', '.join(result['files'])}\n"
                f"Size: {result['size']} bytes\n\n"
                "Execution: DISABLED — metadata only"
            )
            self._set_details(details)
            return True
        except (FnpError, OSError) as exc:
            self._set_details("PACKAGE INVALID\n\n" + str(exc))
            return False

    def install_selected(self) -> None:
        if not self.inspect_selected():
            messagebox.showerror("FoxNet Studio", "The package did not pass validation.")
            return
        try:
            info = inspect_package(self.package_path.get())
            plugin_id = info["manifest"]["id"]
            existing = any(item["id"] == plugin_id for item in list_installed())
            overwrite = False
            if existing:
                overwrite = messagebox.askyesno(
                    "Replace installed plugin?",
                    f"'{plugin_id}' is already installed. Replace its metadata package?"
                )
                if not overwrite:
                    return
            target = install_package(self.package_path.get(), overwrite=overwrite)
            self.refresh_installed()
            messagebox.showinfo(
                "FoxNet Studio",
                f"Plugin metadata installed:\n{target}\n\nPlugin execution remains disabled."
            )
        except (FnpError, OSError) as exc:
            messagebox.showerror("Installation failed", str(exc))

    def refresh_installed(self) -> None:
        if not hasattr(self, "plugin_tree"):
            return
        for item in self.plugin_tree.get_children():
            self.plugin_tree.delete(item)
        for plugin in list_installed():
            self.plugin_tree.insert(
                "", "end", iid=plugin["id"],
                values=(plugin["name"], plugin["version"], plugin["id"])
            )

    def uninstall_selected(self) -> None:
        selected = self.plugin_tree.selection()
        if not selected:
            messagebox.showwarning("FoxNet Studio", "Select an installed plugin first.")
            return
        plugin_id = selected[0]
        if not messagebox.askyesno(
            "Uninstall plugin", f"Remove '{plugin_id}' from this Windows user profile?"
        ):
            return
        try:
            uninstall_plugin(plugin_id)
            self.refresh_installed()
            messagebox.showinfo("FoxNet Studio", f"Uninstalled {plugin_id}.")
        except (FnpError, OSError) as exc:
            messagebox.showerror("Uninstall failed", str(exc))


if __name__ == "__main__":
    FoxNetStudio().mainloop()
