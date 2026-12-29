import csv
import re
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests

APP_TITLE = "Steam Dark · Account Checker"
API = "https://api.steampowered.com"


def parse_input_line(line):
    value = line.strip()
    if not value:
        return None
    # A bare SteamID64
    if value.isdigit() and len(value) == 17:
        return ("id", value, value)
    # Accept Steam profile URLs
    if value.startswith("steamcommunity.com/"):
        value = "https://" + value
    if value.startswith(("http://", "https://")):
        parsed = urlparse(value)
        if "steamcommunity.com" not in (parsed.netloc or "").lower():
            return ("error", value, "URL não é da Steam Community")
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0].lower() == "profiles" and parts[1].isdigit() and len(parts[1]) == 17:
            return ("id", parts[1], value)
        if len(parts) >= 2 and parts[0].lower() == "id":
            return ("vanity", parts[1], value)
        return ("error", value, "Formato de perfil não reconhecido")
    # Allow vanity names as well as IDs
    if re.fullmatch(r"[A-Za-z0-9_-]{2,64}", value):
        return ("vanity", value, value)
    return ("error", value, "SteamID ou link inválido")


class SteamChecker(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1040x700")
        self.minsize(850, 580)
        self.configure(bg="#171a21")
        self.results = []
        self.running = False
        self._style()
        self._ui()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#171a21")
        style.configure("TLabel", background="#171a21", foreground="#c7d5e0", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), foreground="#ffffff")
        style.configure("Sub.TLabel", foreground="#8f98a0")
        style.configure("TButton", background="#2a475e", foreground="#ffffff", borderwidth=0, padding=(13, 8), font=("Segoe UI", 10, "bold"))
        style.map("TButton", background=[("active", "#356487"), ("disabled", "#303840")])
        style.configure("Treeview", background="#1b2838", fieldbackground="#1b2838", foreground="#d6d7d8", rowheight=29, borderwidth=0, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#2a475e", foreground="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#316282")])
        style.configure("Horizontal.TProgressbar", troughcolor="#10151c", background="#66c0f4", bordercolor="#10151c", lightcolor="#66c0f4", darkcolor="#66c0f4")

    def _ui(self):
        root = ttk.Frame(self, padding=22)
        root.pack(fill="both", expand=True)
        top = ttk.Frame(root)
        top.pack(fill="x")
        ttk.Label(top, text="STEAM DARK", style="Header.TLabel").pack(anchor="w")
        ttk.Label(top, text="VERIFICADOR DE ATIVIDADE DE PERFIS PÚBLICOS", style="Sub.TLabel").pack(anchor="w", pady=(2, 16))

        keyrow = ttk.Frame(root)
        keyrow.pack(fill="x", pady=(0, 12))
        ttk.Label(keyrow, text="Steam Web API Key").pack(side="left")
        self.key_var = tk.StringVar()
        self.key_entry = ttk.Entry(keyrow, textvariable=self.key_var, show="•", width=48)
        self.key_entry.pack(side="left", padx=12)
        ttk.Label(keyrow, text="A chave é usada somente durante esta execução.", style="Sub.TLabel").pack(side="left")

        ttk.Label(root, text="SteamIDs64, links /profiles/ ou links /id/ (um por linha)").pack(anchor="w")
        mid = ttk.Frame(root)
        mid.pack(fill="x", pady=(6, 12))
        self.input = tk.Text(mid, height=6, bg="#0e141b", fg="#d6d7d8", insertbackground="white", relief="flat", padx=10, pady=8, font=("Consolas", 10), wrap="word")
        self.input.pack(side="left", fill="both", expand=True)
        self.input.insert("1.0", "7656119XXXXXXXXXX\nhttps://steamcommunity.com/profiles/7656119XXXXXXXXXX/")

        controls = ttk.Frame(root)
        controls.pack(fill="x", pady=(0, 12))
        self.start_btn = ttk.Button(controls, text="▶  INICIAR VERIFICAÇÃO", command=self.start)
        self.start_btn.pack(side="left")
        self.export_btn = ttk.Button(controls, text="⇩  EXPORTAR CSV", command=self.export_csv, state="disabled")
        self.export_btn.pack(side="left", padx=8)
        self.clear_btn = ttk.Button(controls, text="LIMPAR", command=self.clear)
        self.clear_btn.pack(side="left")
        self.status = tk.StringVar(value="Aguardando lista de perfis.")
        ttk.Label(controls, textvariable=self.status, style="Sub.TLabel").pack(side="right")

        stats = ttk.Frame(root)
        stats.pack(fill="x", pady=(0, 12))
        self.stat_vars = {k: tk.StringVar(value="0") for k in ("total", "old", "recent", "unknown")}
        for label, key in (("PERFIS", "total"), ("> 365 DIAS", "old"), ("MENOS DE 365 DIAS", "recent"), ("SEM DADOS", "unknown")):
            card = tk.Frame(stats, bg="#1b2838", padx=14, pady=10)
            card.pack(side="left", fill="x", expand=True, padx=(0, 8))
            tk.Label(card, text=label, bg="#1b2838", fg="#8f98a0", font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, textvariable=self.stat_vars[key], bg="#1b2838", fg="#ffffff", font=("Segoe UI", 18, "bold")).pack(anchor="w")

        columns = ("steamid", "name", "last_seen", "days", "status")
        self.table = ttk.Treeview(root, columns=columns, show="headings")
        for col, title, width in (("steamid", "STEAMID64", 190), ("name", "NOME DO PERFIL", 230), ("last_seen", "ÚLTIMA ATIVIDADE INFORMADA", 220), ("days", "DIAS", 80), ("status", "CLASSIFICAÇÃO", 170)):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="w")
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("old", foreground="#ffcc6a")
        self.table.tag_configure("recent", foreground="#a5d6a7")
        self.table.tag_configure("unknown", foreground="#aeb8c2")
        self.progress = ttk.Progressbar(root, mode="determinate")
        self.progress.pack(fill="x", pady=(12, 6))
        ttk.Label(root, text="Nota: a Steam não fornece um histórico universal de login. O campo lastlogoff é um último encerramento de sessão informado pela API; não prova a data exata do último login.", style="Sub.TLabel", wraplength=960).pack(anchor="w")

    def start(self):
        if self.running:
            return
        key = self.key_var.get().strip()
        lines = [x for x in self.input.get("1.0", "end").splitlines() if x.strip()]
        if not key:
            messagebox.showwarning("Chave necessária", "Informe uma Steam Web API Key. Você pode criar uma em steamcommunity.com/dev/apikey.")
            return
        if not lines:
            messagebox.showwarning("Lista vazia", "Cole pelo menos um SteamID ou link de perfil.")
            return
        parsed = [parse_input_line(x) for x in lines]
        self.results = []
        for item in self.table.get_children():
            self.table.delete(item)
        self.running = True
        self.start_btn.configure(state="disabled")
        self.export_btn.configure(state="disabled")
        self.progress.configure(maximum=len(parsed), value=0)
        self.status.set("Consultando a Steam...")
        threading.Thread(target=self._worker, args=(key, parsed), daemon=True).start()

    def _worker(self, key, parsed):
        session = requests.Session()
        resolved = []
        for item in parsed:
            if item[0] == "error":
                resolved.append({"steamid": "", "input": item[1], "error": item[2]})
            elif item[0] == "id":
                resolved.append({"steamid": item[1], "input": item[2]})
            else:
                try:
                    r = session.get(API + "/ISteamUser/ResolveVanityURL/v1/", params={"key": key, "vanityurl": item[1]}, timeout=20)
                    r.raise_for_status()
                    data = r.json().get("response", {})
                    if data.get("success") == 1:
                        resolved.append({"steamid": data.get("steamid", ""), "input": item[2]})
                    else:
                        resolved.append({"steamid": "", "input": item[2], "error": "Perfil personalizado não encontrado ou não resolvido"})
                except Exception as e:
                    resolved.append({"steamid": "", "input": item[2], "error": f"Falha na resolução: {e}"})
                time.sleep(0.15)

        ids = list(dict.fromkeys(x["steamid"] for x in resolved if x.get("steamid")))
        summaries = {}
        for i in range(0, len(ids), 100):
            chunk = ids[i:i+100]
            try:
                r = session.get(API + "/ISteamUser/GetPlayerSummaries/v2/", params={"key": key, "steamids": ",".join(chunk)}, timeout=25)
                r.raise_for_status()
                for p in r.json().get("response", {}).get("players", []):
                    summaries[p.get("steamid")] = p
            except Exception as e:
                for sid in chunk:
                    summaries[sid] = {"_error": str(e)}
            time.sleep(0.25)

        now = datetime.now(timezone.utc)
        output = []
        for index, item in enumerate(resolved, 1):
            sid = item.get("steamid", "")
            if item.get("error"):
                row = self._make_row(sid, item.get("input", ""), "", "", "", "Não verificável", "unknown", item["error"])
            else:
                p = summaries.get(sid, {})
                if p.get("_error"):
                    row = self._make_row(sid, item.get("input", ""), "", "", "", "Erro na consulta", "unknown", p["_error"])
                elif not p:
                    row = self._make_row(sid, item.get("input", ""), "", "", "", "Sem dados públicos", "unknown", "A API não retornou dados para este perfil")
                else:
                    name = p.get("personaname", "")
                    stamp = p.get("lastlogoff")
                    if stamp:
                        dt = datetime.fromtimestamp(int(stamp), timezone.utc)
                        days = max(0, (now - dt).days)
                        last_seen = dt.strftime("%d/%m/%Y %H:%M UTC")
                        if days > 365:
                            status, tag = "Possivelmente inativa", "old"
                        else:
                            status, tag = "Atividade < 365 dias", "recent"
                        row = self._make_row(sid, item.get("input", ""), name, last_seen, str(days), status, tag, "")
                    else:
                        row = self._make_row(sid, item.get("input", ""), name, "Indisponível", "", "Não verificável", "unknown", "A Steam não retornou lastlogoff")
            output.append(row)
            self.after(0, self._add_row, row, index, len(resolved))
        self.after(0, self._finish, output)

    @staticmethod
    def _make_row(sid, source, name, last_seen, days, status, tag, note):
        return {"steamid64": sid, "entrada": source, "nome": name, "ultima_atividade_informada": last_seen, "dias": days, "classificacao": status, "observacao": note, "tag": tag}

    def _add_row(self, row, index, total):
        self.table.insert("", "end", values=(row["steamid64"] or "—", row["nome"] or row["entrada"], row["ultima_atividade_informada"] or "—", row["dias"] or "—", row["classificacao"]), tags=(row["tag"],))
        self.progress.configure(value=index)
        self.status.set(f"Processando {index}/{total}...")

    def _finish(self, output):
        self.results = output
        old = sum(1 for x in output if x["tag"] == "old")
        recent = sum(1 for x in output if x["tag"] == "recent")
        unknown = len(output) - old - recent
        for k, v in (("total", len(output)), ("old", old), ("recent", recent), ("unknown", unknown)):
            self.stat_vars[k].set(str(v))
        self.running = False
        self.start_btn.configure(state="normal")
        self.export_btn.configure(state="normal" if output else "disabled")
        self.status.set("Verificação concluída.")

    def export_csv(self):
        if not self.results:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")], initialfile="steam_activity_results.csv")
        if not path:
            return
        fields = ["steamid64", "entrada", "nome", "ultima_atividade_informada", "dias", "classificacao", "observacao"]
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for row in self.results:
                    writer.writerow({k: row.get(k, "") for k in fields})
            messagebox.showinfo("Exportação concluída", f"Arquivo salvo em:\n{path}")
        except OSError as e:
            messagebox.showerror("Erro ao salvar", str(e))

    def clear(self):
        if self.running:
            return
        self.input.delete("1.0", "end")
        self.results = []
        for item in self.table.get_children():
            self.table.delete(item)
        for v in self.stat_vars.values():
            v.set("0")
        self.progress.configure(value=0)
        self.status.set("Aguardando lista de perfis.")
        self.export_btn.configure(state="disabled")


if __name__ == "__main__":
    SteamChecker().mainloop()
