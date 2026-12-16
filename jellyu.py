import csv
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import requests
import os
import sys

def resource_path(relative_path):
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

BG_MAIN = "#18181b"
BG_CARD = "#27272a"
BG_INPUT = "#121215"
ACCENT_PURPLE = "#aa5cc3"
ACCENT_HOVER = "#9333ea"
TEXT_MAIN = "#f4f4f5"
TEXT_MUTED = "#d4d4d8"
TEXT_BLUE = "#38bdf8"
TEXT_WARN = "#facc15"
CHECK_GREEN = "#22c55e"
BORDER_COLOR = "#3f3f46"


class SquareCheckOption(tk.Frame):
    def __init__(self, parent, text, variable, value, command=None):
        super().__init__(parent, bg=BG_CARD, cursor="hand2")
        self.variable = variable
        self.value = value
        self.command = command

        self.box = tk.Label(
            self, text="", width=2, height=1, bg=BG_INPUT, fg=CHECK_GREEN,
            font=("Segoe UI", 10, "bold"), highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        self.box.pack(side="left", padx=(0, 8), pady=3)

        self.lbl = tk.Label(self, text=text, bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 10))
        self.lbl.pack(side="left", pady=3)

        for w in (self, self.box, self.lbl):
            w.bind("<Button-1>", self._select)

        self.variable.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def _select(self, _=None):
        self.variable.set(self.value)
        if self.command:
            self.command()

    def refresh(self):
        if self.variable.get() == self.value:
            self.box.config(text="\u2714", highlightbackground=CHECK_GREEN)
        else:
            self.box.config(text="", highlightbackground=BORDER_COLOR)


class SquareMultiCheck(tk.Frame):
    def __init__(self, parent, text, var):
        super().__init__(parent, bg=BG_CARD, cursor="hand2")
        self.var = var

        self.box = tk.Label(
            self, text="", width=2, height=1, bg=BG_INPUT, fg=CHECK_GREEN,
            font=("Segoe UI", 10, "bold"), highlightbackground=BORDER_COLOR, highlightthickness=1
        )
        self.box.pack(side="left", padx=(0, 8), pady=3)

        self.lbl = tk.Label(self, text=text, bg=BG_CARD, fg=TEXT_MAIN, font=("Segoe UI", 10))
        self.lbl.pack(side="left", pady=3)

        for w in (self, self.box, self.lbl):
            w.bind("<Button-1>", self._toggle)

        self.var.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def _toggle(self, _=None):
        self.var.set(not self.var.get())

    def refresh(self):
        if self.var.get():
            self.box.config(text="\u2714", highlightbackground=CHECK_GREEN)
        else:
            self.box.config(text="", highlightbackground=BORDER_COLOR)


class ScrollableFrame(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self.canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=BG_MAIN)

        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win_id, width=e.width))
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        if self.canvas.winfo_height() < self.inner.winfo_reqheight():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

class JellyfinUserManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Jellyu Benutzer- & Bibliotheks-Verwaltung")
        self.root.configure(bg=BG_MAIN)
        scr_w = self.root.winfo_screenwidth()
        scr_h = self.root.winfo_screenheight()
        win_w = min(980, int(scr_w * 0.72))
        win_h = min(980, int(scr_h * 0.88))
        pos_x = max(0, (scr_w - win_w) // 2)
        pos_y = max(0, (scr_h - win_h) // 2 - 15)
        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(720, 620)

        try:
            self.root.iconbitmap(resource_path("jellyu.ico"))
        except Exception:
            pass

        self.csv_path = tk.StringVar()
        self.server_url = tk.StringVar(value="http://DeineJellyfinIP")
        self.api_key = tk.StringVar(value="API-Key-aus-Jellyfin-hier-einsetzen")
        self.default_pw = tk.StringVar(value="1234")
        self.role_profile = tk.StringVar(value="kind")
        self.action_mode = tk.StringVar(value="import")
        self.input_source = tk.StringVar(value="csv")
        self.library_vars = list()

        self._setup_styles()
        self._build_ui(win_h)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0, tabmargins=[2, 4, 2, 0])
        style.configure(
            "TNotebook.Tab",
            background=BG_CARD,
            foreground=TEXT_MUTED,
            padding=[16, 7],
            font=("Segoe UI", 10, "bold"),
            borderwidth=0
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", ACCENT_PURPLE)],
            foreground=[("selected", "#ffffff")],
            padding=[("selected", [16, 7])],
            expand=[("selected", [0, 0, 0, 0])]
        )

    def _make_card(self, parent, title):
        outer = tk.Frame(parent, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=14, pady=10)
        outer.pack(fill="x", padx=12, pady=6)
        tk.Label(outer, text=title, bg=BG_CARD, fg=ACCENT_PURPLE, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 6))
        return outer

    def _make_entry(self, parent, var, readonly=False, width=None):
        kw = {"width": width} if width else {}
        return tk.Entry(
            parent, textvariable=var, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=TEXT_MAIN,
            relief="flat", font=("Segoe UI", 10), highlightbackground=BORDER_COLOR, highlightthickness=1,
            readonlybackground=BG_INPUT, state="readonly" if readonly else "normal", **kw
        )

    def _build_ui(self, win_h):
        header = tk.Label(self.root, text="JellyU - Dein Nutzer und Rechtemanager für Jellyfin Medienserver", bg=BG_MAIN, fg=ACCENT_PURPLE, font=("Segoe UI", 14, "bold"))
        header.pack(anchor="w", padx=22, pady=(10, 4))

        paned = tk.PanedWindow(self.root, orient=tk.VERTICAL, bg=TEXT_BLUE, sashwidth=5, sashrelief="flat", bd=0)
        paned.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        top_area = tk.Frame(paned, bg=BG_MAIN)
        bottom_area = tk.Frame(paned, bg=BG_MAIN)

        top_min = min(560, int(win_h * 0.62))
        paned.add(top_area, minsize=top_min)
        paned.add(bottom_area, minsize=180)

        self.notebook = ttk.Notebook(top_area)
        self.notebook.pack(fill="both", expand=True, padx=2, pady=(2, 6))

        scroll_start = ScrollableFrame(self.notebook)
        scroll_users = ScrollableFrame(self.notebook)
        scroll_libs = ScrollableFrame(self.notebook)

        self.notebook.add(scroll_start, text="  1. Start & Einstellungen  ")
        self.notebook.add(scroll_users, text="  2. Benutzer (CSV / Manuell)  ")
        self.notebook.add(scroll_libs, text="  3. Bibliotheks-Zugriffe  ")

        tab_start = scroll_start.inner
        tab_users = scroll_users.inner
        tab_libs = scroll_libs.inner

        # --- TAB 1: START & EINSTELLUNGEN ---
        c_srv = self._make_card(tab_start, "Server & API-Konfiguration")
        r1 = tk.Frame(c_srv, bg=BG_CARD)
        r1.pack(fill="x", pady=3)
        tk.Label(r1, text="Jellyfin URL/IP:", width=15, anchor="w", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 10)).pack(side="left")
        self._make_entry(r1, self.server_url).pack(side="left", fill="x", expand=True, ipady=4)

        r2 = tk.Frame(c_srv, bg=BG_CARD)
        r2.pack(fill="x", pady=3)
        tk.Label(r2, text="API-Key:", width=15, anchor="w", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 10)).pack(side="left")
        self._make_entry(r2, self.api_key).pack(side="left", fill="x", expand=True, ipady=4)

        c_role = self._make_card(tab_start, "Rechte-Profil & Passwort")
        SquareCheckOption(c_role, "Kinder-Profil (Downloads & Live-TV gesperrt, SyncPlay nur Beitreten)", self.role_profile, "kind", self._on_role_change).pack(anchor="w")
        SquareCheckOption(c_role, "Erwachsenen-Profil (Nur Live-TV gesperrt, Downloads & SyncPlay erlaubt)", self.role_profile, "eltern", self._on_role_change).pack(anchor="w")

        r_pw = tk.Frame(c_role, bg=BG_CARD)
        r_pw.pack(fill="x", pady=(6, 0))
        tk.Label(r_pw, text="Standardpasswort:", width=17, anchor="w", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 10)).pack(side="left")
        self._make_entry(r_pw, self.default_pw, width=30).pack(side="left", ipady=4)

        c_act = self._make_card(tab_start, "Gewünschte Aktion wählen")
        SquareCheckOption(c_act, "Nutzer hinzufügen / Rechte aktualisieren (CSV oder Manuelle Eingabe)", self.action_mode, "import").pack(anchor="w")
        SquareCheckOption(c_act, "Löschprüfung (Dry-Run): Nicht in der CSV gelistete via abgleichsmethode oder manuell nur aufgelistete Nutzer", self.action_mode, "dry_run").pack(anchor="w")
        SquareCheckOption(c_act, "Achtung: Scharfes Löschen via CSV = Nicht gelistete Nutzer werden entfernt | Manuell = Nur eingetragene Nutzer werden gelöscht", self.action_mode, "delete").pack(anchor="w")
        # --- TAB 2: BENUTZER (CSV / MANUELL) ---
        c_src = self._make_card(tab_users, "Benutzer-Quelle wählen")
        SquareCheckOption(c_src, "CSV-Datei verwenden (Abgleich mit der Jellyfin db)", self.input_source, "csv", self._on_source_change).pack(anchor="w")
        SquareCheckOption(c_src, "Manuelle Eingabe verwenden (Gezielt: Nur die hier eingetragenen Nutzer bearbeiten/löschen)", self.input_source, "manual", self._on_source_change).pack(anchor="w")

        c_csv = self._make_card(tab_users, "Option A: CSV-Datei auswählen")
        tk.Label(
            c_csv,
            text="Die Zelle1a in der CSV muss username enthalten. Danach jede Zelle darunter den jeweiligen Benutzer1, Benutzer2, ... :",
            bg=BG_CARD, fg=TEXT_MUTED, justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(0, 6))
        r_csv = tk.Frame(c_csv, bg=BG_CARD)
        r_csv.pack(fill="x")
        self.entry_csv = self._make_entry(r_csv, self.csv_path, readonly=True)
        self.entry_csv.pack(side="left", fill="x", expand=True, ipady=4, padx=(0, 8))
        self.btn_csv = tk.Button(
            r_csv, text="CSV durchsuchen...", bg=ACCENT_PURPLE, fg="#fff",
            activebackground=ACCENT_HOVER, activeforeground="#fff", relief="flat",
            padx=14, pady=4, font=("Segoe UI", 10, "bold"), cursor="hand2", command=self.select_csv
        )
        self.btn_csv.pack(side="right")

        c_man = self._make_card(tab_users, "Option B: Benutzer manuell eingeben")
        tk.Label(
            c_man,
            text="Einen oder mehrere Benutzernamen eingeben (pro Zeile ein Name oder mit Komma/Semikolon getrennt):",
            bg=BG_CARD, fg=TEXT_MUTED, justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(0, 6))

        self.manual_users_box = tk.Text(
            c_man, height=7, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=TEXT_MAIN,
            relief="flat", font=("Segoe UI", 10), highlightbackground=BORDER_COLOR, highlightthickness=1, padx=8, pady=6
        )
        self.manual_users_box.pack(fill="x", expand=True)

        btn_row_man = tk.Frame(c_man, bg=BG_CARD)
        btn_row_man.pack(fill="x", pady=(6, 0))
        self.btn_clear_man = tk.Button(
            btn_row_man, text="Eingabefeld leeren", bg=BORDER_COLOR, fg=TEXT_MAIN,
            activebackground="#52525b", activeforeground="#fff", relief="flat",
            padx=10, pady=3, font=("Segoe UI", 9), cursor="hand2",
            command=lambda: self.manual_users_box.delete("1.0", tk.END)
        )
        self.btn_clear_man.pack(side="right")

        self._on_source_change()

        # --- TAB 3: BIBLIOTHEKEN ---
        c_lib = self._make_card(tab_libs, "Freigegebene Bibliotheken für diese Nutzer-Gruppe")
        tk.Label(
            c_lib,
            text="Standardmäßig erhalten Benutzer KEINE Freigaben.\n",
            bg=BG_CARD, fg=TEXT_MUTED, justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(0, 8))

        self.btn_fetch_libs = tk.Button(
            c_lib, text="Bibliotheken vom Server auslesen", bg=ACCENT_PURPLE, fg="#fff",
            activebackground=ACCENT_HOVER, activeforeground="#fff", relief="flat",
            padx=14, pady=5, font=("Segoe UI", 10, "bold"), cursor="hand2", command=self.fetch_libraries
        )
        self.btn_fetch_libs.pack(anchor="w", pady=(0, 8))

        self.lib_check_frame = tk.Frame(c_lib, bg=BG_CARD)
        self.lib_check_frame.pack(fill="both", expand=True)
        tk.Label(self.lib_check_frame, text="Keine Bibliotheken geladen (Aktuell: 0 Freigaben).", bg=BG_CARD, fg=TEXT_BLUE, font=("Segoe UI", 10)).pack(anchor="w")

        # --- UNTERER BEREICH: START & LOG ---
        run_row = tk.Frame(bottom_area, bg=BG_MAIN)
        run_row.pack(pady=(8, 6))

        self.btn_run = tk.Button(
            run_row, text="▶ Nutzeranpassung Starten", bg=ACCENT_PURPLE, fg="#ffffff",
            activebackground=ACCENT_HOVER, activeforeground="#ffffff", relief="flat",
            font=("Segoe UI", 10, "bold"), padx=24, pady=6, cursor="hand2", command=self.start_task
        )
        self.btn_run.pack(side="left")

        tk.Label(
            run_row, text="Bibliotheken/Freigaben korrekt ausgewählt?",
            bg=BG_MAIN, fg=TEXT_WARN, font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=(20, 0))

        frm_log = tk.Frame(bottom_area, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=10, pady=8)
        frm_log.pack(fill="both", expand=True, padx=2, pady=(0, 2))
        tk.Label(frm_log, text="Statusprotokoll (Danke für Ihre Geduld)", bg=BG_CARD, fg=TEXT_BLUE, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))

        self.log_box = scrolledtext.ScrolledText(
            frm_log, height=10, state="disabled", bg=BG_INPUT, fg=TEXT_BLUE,
            insertbackground=TEXT_MAIN, relief="flat", font=("Consolas", 10)
        )
        self.log_box.pack(fill="both", expand=True)
    def _on_source_change(self):
        is_csv = (self.input_source.get() == "csv")
        self.btn_csv.configure(state="normal" if is_csv else "disabled", bg=ACCENT_PURPLE if is_csv else BORDER_COLOR)
        self.manual_users_box.configure(
            state="disabled" if is_csv else "normal",
            bg="#1a1a1e" if is_csv else BG_INPUT,
            fg="#71717a" if is_csv else TEXT_MAIN
        )
        self.btn_clear_man.configure(state="disabled" if is_csv else "normal")

    def _on_role_change(self):
        if self.role_profile.get() == "eltern" and self.default_pw.get() == "1234":
            self.default_pw.set("NSFW")
        elif self.role_profile.get() == "kind" and self.default_pw.get() == "NSFW":
            self.default_pw.set("1234")

    def select_csv(self):
        path = filedialog.askopenfilename(title="CSV-Datei auswählen", filetypes=[("CSV-Dateien", "*.csv"), ("Alle Dateien", "*.*")])
        if path:
            self.csv_path.set(path)
            self.log(f"[DATEI] Ausgewählt: {path}")

    def log(self, message):
        def _append():
            self.log_box.configure(state="normal")
            self.log_box.insert(tk.END, message + "\n")
            self.log_box.see(tk.END)
            self.log_box.configure(state="disabled")
        self.root.after(0, _append)

    def clear_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.log_box.configure(state="disabled")

    def fetch_libraries(self):
        base_url = self.server_url.get().strip().rstrip("/")
        api_key = self.api_key.get().strip()
        if not base_url or not api_key:
            messagebox.showwarning("Fehlende Daten", "Bitte zuerst Server-URL und API-Key im ersten Tab eintragen.")
            return
        self.btn_fetch_libs.configure(state="disabled")
        self.log("[INFO] Lese Bibliotheken vom Jellyfin-Server aus...")
        threading.Thread(target=self._fetch_libs_worker, args=(base_url, api_key), daemon=True).start()

    def _fetch_libs_worker(self, base_url, api_key):
        headers = {"X-MediaBrowser-Token": api_key, "Content-Type": "application/json"}
        try:
            res = requests.get(f"{base_url}/Library/VirtualFolders", headers=headers, timeout=10)
            if res.status_code != 200:
                self.log(f"[FEHLER] Bibliotheken konnten nicht geladen werden (Status {res.status_code}).")
                return
            libs = [(item.get("ItemId"), item.get("Name", "Unbekannt")) for item in res.json() if item.get("ItemId")]
            self.root.after(0, lambda: self._render_library_checkboxes(libs))
            self.log(f"[OK] {len(libs)} Bibliothek(en) vom Server geladen.")
        except Exception as e:
            self.log(f"[FEHLER] Verbindungsfehler beim Laden der Bibliotheken: {e}")
        finally:
            self.root.after(0, lambda: self.btn_fetch_libs.configure(state="normal"))

    def _render_library_checkboxes(self, libs):
        for w in self.lib_check_frame.winfo_children():
            w.destroy()
        self.library_vars.clear()

        if not libs:
            tk.Label(self.lib_check_frame, text="Keine Bibliotheken auf dem Server gefunden.", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 10)).pack(anchor="w")
            return

        for item_id, name in libs:
            var = tk.BooleanVar(value=False)
            self.library_vars.append((item_id, name, var))
            SquareMultiCheck(self.lib_check_frame, f"{name}", var).pack(anchor="w")

    def _get_manual_usernames(self):
        raw = self.manual_users_box.get("1.0", tk.END)
        cleaned = raw.replace(";", "\n").replace(",", "\n")
        users = list()
        seen = set()
        for line in cleaned.splitlines():
            name = line.strip()
            if name and name.lower() not in seen:
                seen.add(name.lower())
                users.append(name)
        return users

    def start_task(self):
        if not self.server_url.get().strip() or not self.api_key.get().strip():
            messagebox.showwarning("Fehlende Daten", "Bitte Server-URL und API-Key angeben.")
            return

        source_mode = self.input_source.get()
        mode = self.action_mode.get()

        if source_mode == "manual":
            manual_users = self._get_manual_usernames()
            if not manual_users:
                messagebox.showwarning("Keine Benutzer", "Bitte gib im zweiten Tab mindestens einen Benutzernamen ein.")
                return
            if mode == "delete":
                if not messagebox.askyesno(
                    "Löschen bestätigen",
                    f"ACHTUNG: Die {len(manual_users)} manuell eingetragenen Nutzer werden (sofern kein Admin) vom Server gelöscht! \n Fortfahren?"
                ):
                    return
        else:
            manual_users = list()
            if not self.csv_path.get():
                messagebox.showwarning("Fehlende Datei", "Bitte wähle im zweiten Tab eine CSV-Datei aus.")
                return
            if mode == "delete":
                if not messagebox.askyesno(
                    "Löschen bestätigen",
                    "ACHTUNG: Alle Nicht-Admin-Konten, die NICHT in der CSV stehen, werden gelöscht! \n\n Fortfahren?"
                ):
                    return

        self.clear_log()
        self.btn_run.configure(state="disabled")
        threading.Thread(target=self._run_worker, args=(source_mode, manual_users), daemon=True).start()
    def _read_csv_usernames(self, filepath):
        users = list()
        possible = ['username', 'user', 'benutzer', 'benutzername', 'name']
        with open(filepath, mode='r', encoding='utf-8-sig') as f:
            delimiter = ';' if ';' in f.readline() else ','
            f.seek(0)
            reader = csv.DictReader(f, delimiter=delimiter)
            fieldnames = reader.fieldnames or list()
            col = next((c for c in fieldnames if c.lower().strip() in possible), None)
            if not col:
                raise ValueError(f"Keine gültige Benutzer-Spalte gefunden: {reader.fieldnames}")
            for row in reader:
                val = (row[col] or "").strip()
                if val:
                    users.append(val)
        return users

    def _get_selected_folder_ids(self):
        if not self.library_vars:
            return list()
        return [item_id for item_id, _, var in self.library_vars if var.get()]

    def _apply_permissions(self, base_url, headers, user_id, username, role, folder_ids):
        res = requests.get(f"{base_url}/Users/{user_id}", headers=headers, timeout=10)
        if res.status_code != 200:
            self.log(f"[FEHLER] Profil für {username} nicht lesbar (Status {res.status_code}).")
            return
        policy = res.json().get("Policy", {})
        policy["EnableLiveTvAccess"] = False
        policy["AllowLiveTvRecordingManagement"] = False
        policy["EnableMediaPlayback"] = True
        policy["AuthenticationProviderId"] = policy.get("AuthenticationProviderId", "Default")
        policy["PasswordResetProviderId"] = policy.get("PasswordResetProviderId", "Default")
        if role == "kind":
            policy["EnableContentDownloading"] = False
            policy["EnableSyncPlay"] = True
            policy["EnableSyncPlayGroupCreation"] = False
            policy["SyncPlayAccess"] = 1

        policy["EnableAllFolders"] = False
        policy["EnabledFolders"] = folder_ids

        r_post = requests.post(f"{base_url}/Users/{user_id}/Policy", json=policy, headers=headers, timeout=10)
        if r_post.status_code == 204:
            self.log(f"   -> Rechte ({role}) & {len(folder_ids)} Bibliothek(en) gesetzt für {username}")
        else:
            self.log(f"   -> [FEHLER] Rechte-Update für {username} fehlgeschlagen: {r_post.status_code}")

    def _run_worker(self, source_mode, manual_users):
        base_url = self.server_url.get().strip().rstrip("/")
        headers = {"X-MediaBrowser-Token": self.api_key.get().strip(), "Content-Type": "application/json"}
        mode, role, password = self.action_mode.get(), self.role_profile.get(), self.default_pw.get()

        try:
            if source_mode == "manual":
                target_users = manual_users
                self.log(f"[INFO] Manueller Modus: {len(target_users)} Benutzer aus Eingabefeld übernommen.")
            else:
                target_users = self._read_csv_usernames(self.csv_path.get())
                if not target_users:
                    self.log("[WARNUNG] Keine Benutzernamen in CSV gefunden.")
                    return
                self.log(f"[INFO] {len(target_users)} Benutzer aus CSV geladen.")

            res = requests.get(f"{base_url}/Users", headers=headers, timeout=10)
            if res.status_code != 200:
                self.log(f"[FEHLER] Server-Fehler: Status {res.status_code}")
                return
            server_users = res.json()

            if mode == "import":
                folder_ids = self._get_selected_folder_ids()
                self.log(f"[INFO] Aktive Bibliotheks-Freigaben: {len(folder_ids)} ausgewählt.")
                existing = {u["Name"].lower().strip(): u["Id"] for u in server_users}
                for uname in target_users:
                    if uname.lower() in existing:
                        self.log(f"[UPDATE] {uname} existiert -> Rechte werden aktualisiert...")
                        self._apply_permissions(base_url, headers, existing[uname.lower()], uname, role, folder_ids)
                    else:
                        r_new = requests.post(f"{base_url}/Users/New", json={"Name": uname, "Password": password}, headers=headers, timeout=10)
                        if r_new.status_code == 200:
                            self.log(f"[NEU] Benutzer erstellt: {uname}")
                            uid = r_new.json().get("Id")
                            if uid:
                                self._apply_permissions(base_url, headers, uid, uname, role, folder_ids)
                        else:
                            self.log(f"[FEHLER] Erstellen von {uname} fehlgeschlagen: {r_new.status_code}")
            else:
                target_set = {u.lower() for u in target_users}
                stats = {"ok": 0, "admin": 0, "del": 0, "err": 0}
                is_dry = (mode == "dry_run")
                self.log("=" * 55)
                self.log("[TESTMODUS] Keine echten Änderungen" if is_dry else "[WARNUNG] SCHARFER LÖSCHMODUS AKTIV")
                self.log("=" * 55)

                for u in server_users:
                    uid, uname = u.get("Id"), u.get("Name", "")
                    uname_clean = uname.strip().lower()
                    is_admin = (uname_clean == "admin" or u.get("Policy", {}).get("IsAdministrator", False))

                    if source_mode == "csv":
                        should_delete = (uname_clean not in target_set)
                    else:
                        should_delete = (uname_clean in target_set)

                    if is_admin:
                        if source_mode == "csv" or uname_clean in target_set:
                            self.log(f"[ADMIN-SCHUTZ] {uname}")
                            stats["admin"] += 1
                    elif not should_delete:
                        if source_mode == "csv":
                            self.log(f"[BEIBEHALTEN] {uname}")
                            stats["ok"] += 1
                    elif is_dry:
                        self.log(f"[SIMULATION] Würde gelöscht: {uname}")
                        stats["del"] += 1
                    else:
                        r_del = requests.delete(f"{base_url}/Users/{uid}", headers=headers, timeout=10)
                        if r_del.status_code in (200, 204):
                            self.log(f"[GELÖSCHT] {uname}")
                            stats["del"] += 1
                        else:
                            self.log(f"[FEHLER] Löschen von {uname}: {r_del.status_code}")
                            stats["err"] += 1

                if source_mode == "manual":
                    existing_lower = {u.get("Name", "").strip().lower() for u in server_users}
                    for m_user in target_users:
                        if m_user.lower() not in existing_lower:
                            self.log(f"[NICHT GEFUNDEN] {m_user} existiert nicht auf dem Server.")

                self.log(f"\n[ZUSAMMENFASSUNG] Admins: {stats['admin']} | Beibehalten: {stats['ok']} | {'Würden gelöscht' if is_dry else 'Gelöscht'}: {stats['del']} | Fehler: {stats['err']}")
        except Exception as e:
            self.log(f"[FEHLER] {e}")
        finally:
            self.root.after(0, lambda: self.btn_run.configure(state="normal"))


if __name__ == "__main__":
    root = tk.Tk()
    JellyfinUserManagerApp(root)
    root.mainloop()
