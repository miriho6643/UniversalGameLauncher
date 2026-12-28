import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from core.game_manager import GameManager
from core.process_manager import ProcessManager
from core.storage import load_json, save_json
from launchers.steam import SteamAdapter
from launchers.epic import EpicAdapter
from launchers.xbox import XboxAdapter
from launchers.registry import detect_launchers

BG = "#17191f"
PANEL = "#222630"
FG = "#edf0f5"
ACCENT = "#7c9cff"

class UniversalLauncherApp:
    def __init__(self):
        self.games = GameManager()
        self.settings = load_json("settings.json", {})
        self.launchers = []
        self.root = tk.Tk()
        self.root.title("Universal Game Launcher")
        self.root.geometry(f"{self.settings.get('window_width',1100)}x{self.settings.get('window_height',720)}")
        self.root.configure(bg=BG)
        self._style()
        self._build()
        if self.settings.get("scan_on_start", True):
            self.scan()

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, foreground=FG, fieldbackground=PANEL,
                        rowheight=32, borderwidth=0)
        style.configure("Treeview.Heading", background="#303644", foreground=FG, relief="flat")
        style.map("Treeview", background=[("selected", "#394d78")])
        style.configure("TButton", padding=8)

    def _build(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=20, pady=18)
        tk.Label(top, text="UNIVERSAL GAME LAUNCHER", bg=BG, fg=FG,
                 font=("Segoe UI", 20, "bold")).pack(side="left")
        tk.Button(top, text="⟳ Spiele suchen", command=self.scan, bg="#303644", fg=FG,
                  relief="flat", padx=12, pady=8).pack(side="right", padx=4)
        tk.Button(top, text="+ Spiel hinzufügen", command=self.add_game, bg=ACCENT, fg="#10131a",
                  relief="flat", padx=12, pady=8).pack(side="right", padx=4)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        left = tk.Frame(body, bg=PANEL, width=220)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)
        tk.Label(left, text="BIBLIOTHEK", bg=PANEL, fg="#9da8bb",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16, pady=(18, 8))
        self.count_label = tk.Label(left, text="0 Spiele", bg=PANEL, fg=FG, font=("Segoe UI", 15))
        self.count_label.pack(anchor="w", padx=16)
        tk.Label(left, text="ERKANNTE LAUNCHER", bg=PANEL, fg="#9da8bb",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=16, pady=(28, 8))
        self.launcher_label = tk.Label(left, text="Noch nicht gesucht", bg=PANEL, fg=FG,
                                       justify="left", wraplength=185)
        self.launcher_label.pack(anchor="w", padx=16)
        tk.Button(left, text="Einstellungen", command=self.settings_dialog, bg="#303644",
                  fg=FG, relief="flat").pack(side="bottom", fill="x", padx=12, pady=12)

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        self.search = tk.Entry(right, bg=PANEL, fg=FG, insertbackground=FG, relief="flat",
                               font=("Segoe UI", 11))
        self.search.pack(fill="x", pady=(0, 10), ipady=9)
        self.search.insert(0, "Spiele filtern …")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        self.tree = ttk.Treeview(right, columns=("name", "source", "id"), show="headings")
        self.tree.heading("name", text="Spiel")
        self.tree.heading("source", text="Launcher")
        self.tree.heading("id", text="App-ID")
        self.tree.column("name", width=360)
        self.tree.column("source", width=150)
        self.tree.column("id", width=120)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.launch_selected())
        actions = tk.Frame(right, bg=BG)
        actions.pack(fill="x", pady=12)
        for label, command in [("▶ Starten", self.launch_selected),
                               ("Konfigurieren", self.edit_selected),
                               ("Entfernen", self.remove_selected)]:
            tk.Button(actions, text=label, command=command, bg="#303644", fg=FG,
                      relief="flat", padx=14, pady=9).pack(side="left", padx=(0, 8))
        self.status = tk.Label(self.root, text="Bereit", bg="#111318", fg="#aeb8c9",
                               anchor="w", padx=18, pady=8)
        self.status.pack(fill="x", side="bottom")

    def refresh(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        query = self.search.get().lower()
        for game in sorted(self.games.games, key=lambda x: x.get("name", "").lower()):
            if query not in " ".join([game.get("name",""), game.get("source","")]).lower():
                continue
            self.tree.insert("", "end", values=(game.get("name",""), game.get("source",""),
                                                game.get("app_id","")), iid=str(self.games.games.index(game)))
        self.count_label.config(text=f"{len(self.games.games)} Spiele")

    def scan(self):
        self.status.config(text="Suche nach Launchern und installierten Spielen …")
        self.root.update_idletasks()
        self.launchers = detect_launchers()
        found = []
        for adapter in (SteamAdapter(), EpicAdapter(), XboxAdapter()):
            try:
                found.extend(adapter.scan_games())
            except Exception as exc:
                self.status.config(text=f"Scan-Hinweis: {exc}")
        for game in found:
            self.games.add_or_update(game)
        names = [x["name"] for x in self.launchers]
        self.launcher_label.config(text="\n".join("• " + n for n in names) if names else "Keine bekannten Launcher gefunden")
        self.refresh()
        self.status.config(text=f"Scan abgeschlossen – {len(found)} Einträge gefunden. Andere Launcher können manuell ergänzt werden.")

    def selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Auswahl", "Bitte zuerst ein Spiel auswählen.")
            return None
        return self.games.games[int(selection[0])]

    def launch_selected(self):
        game = self.selected()
        if not game: return
        try:
            ProcessManager.launch(game)
            self.status.config(text=f"Starte {game.get('name')} …")
        except Exception as exc:
            messagebox.showerror("Start fehlgeschlagen", str(exc))

    def add_game(self):
        name = simpledialog.askstring("Spiel hinzufügen", "Name des Spiels:")
        if not name: return
        exe = filedialog.askopenfilename(title="Spiel-EXE auswählen", filetypes=[("Programme", "*.exe"), ("Alle Dateien", "*.*")])
        if not exe: return
        args = simpledialog.askstring("Startparameter", "Startparameter (optional):", initialvalue="")
        self.games.add_or_update({"name": name, "source": "custom", "app_id": "",
                                  "executable": exe, "working_directory": str(__import__("pathlib").Path(exe).parent),
                                  "startup_args": args or "", "detected": False})
        self.refresh()

    def edit_selected(self):
        game = self.selected()
        if not game: return
        args = simpledialog.askstring("Startparameter", "Startparameter:", initialvalue=" ".join(game.get("startup_args", [])) if isinstance(game.get("startup_args"), list) else game.get("startup_args",""))
        if args is None: return
        game["startup_args"] = args
        self.games.save()
        self.status.config(text=f"Einstellungen für {game['name']} gespeichert.")

    def remove_selected(self):
        game = self.selected()
        if game and messagebox.askyesno("Entfernen", f"{game['name']} aus der Bibliothek entfernen?"):
            self.games.remove(game)
            self.refresh()

    def settings_dialog(self):
        hide = tk.BooleanVar(value=self.settings.get("hide_other_launchers", True))
        win = tk.Toplevel(self.root)
        win.title("Einstellungen")
        win.configure(bg=BG)
        win.resizable(False, False)
        tk.Label(win, text="Launcher-Verhalten", bg=BG, fg=FG,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=18, pady=18)
        tk.Checkbutton(win, text="Andere Launcher möglichst im Hintergrund halten",
                       variable=hide, bg=BG, fg=FG, selectcolor=PANEL,
                       activebackground=BG).pack(anchor="w", padx=18)
        tk.Label(win, text="Hinweis: Verstecken funktioniert nur, wenn der jeweilige Launcher\n"
                           "einen offiziellen Hintergrund-/Tray-Modus unterstützt. Der UGL\n"
                           "beendet oder manipuliert keine fremden Prozesse.",
                 bg=BG, fg="#aeb8c9", justify="left").pack(padx=18, pady=12)
        def save():
            self.settings["hide_other_launchers"] = hide.get()
            save_json("settings.json", self.settings)
            win.destroy()
        tk.Button(win, text="Speichern", command=save, bg=ACCENT, fg="#10131a",
                  relief="flat", padx=16, pady=8).pack(pady=14)

    def run(self):
        self.refresh()
        self.root.mainloop()
