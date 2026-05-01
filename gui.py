import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import matplotlib.pyplot as plt
from logika import RizikoCalculator


class RizikoGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Kalkulačka rizika")
        self.root.geometry("500x680")          # trochu väčšie kvôli novému tlačidlu

        self.kalkulator = RizikoCalculator()

        # ===== FARBY =====
        self.bg_main = "#F7FFF7"
        self.title_color = "#1A535C"
        self.label_color = "#1A535C"
        self.entry_bg = "#ffffff"
        self.entry_fg = "#000000"
        self.btn1_bg = "#FFE66D"
        self.btn1_fg = "#1A535C"
        self.result_color = "#FF6B6B"

        self.root.configure(bg=self.bg_main)

        # ===== NADPIS =====
        self.title = tk.Label(
            root,
            text="KALKULAČKA RIZIKA",
            font=("Arial", 20, "bold"),
            bg=self.bg_main,
            fg=self.title_color
        )
        self.title.pack(pady=20)

        # ===== NÁZOV =====
        self.label_nazov = tk.Label(root, text="Názov hrozby:", bg=self.bg_main, fg=self.label_color)
        self.label_nazov.pack()
        self.nazov_entry = tk.Entry(root, bg=self.entry_bg, fg=self.entry_fg, width=30)
        self.nazov_entry.pack(pady=5)

        # ===== PRAVDEPODOBNOSŤ =====
        self.label_prav = tk.Label(root, text="Pravdepodobnosť:", bg=self.bg_main, fg=self.label_color)
        self.label_prav.pack()
        self.pravdepodobnost = ttk.Combobox(root, values=[1, 2, 3, 4, 5], state="readonly")
        self.pravdepodobnost.pack(pady=5)

        # ===== DÔSLEDOK =====
        self.label_dos = tk.Label(root, text="Dopad:", bg=self.bg_main, fg=self.label_color)
        self.label_dos.pack()
        self.dosledok = ttk.Combobox(root, values=[1, 2, 3, 4, 5], state="readonly")
        self.dosledok.pack(pady=5)

        # ===== TLAČIDLÁ =====
        self.btn_vypocet = tk.Button(
            root,
            text="VYPOČÍTAŤ RIZIKO",
            command=self.vypocitaj,
            bg=self.btn1_bg,
            fg=self.btn1_fg,
            width=20,
            height=2
        )
        self.btn_vypocet.pack(pady=10)

        self.btn_analiza = tk.Button(
            root,
            text="📊 ANALÝZA RIZÍK",
            command=self.analyzuj_rizika,
            bg="#00ff7f",
            fg="#000000",
            width=20,
            height=2,
            font=("Arial", 10, "bold")
        )
        self.btn_analiza.pack(pady=10)

        # ===== VÝSLEDOK =====
        self.vysledok = tk.Label(
            root,
            text="",
            bg=self.bg_main,
            fg=self.result_color,
            font=("Arial", 12)
        )
        self.vysledok.pack(pady=15)

        # ===== LOGO =====
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            logo_path = os.path.join(script_dir, "logo.png")
            self.original_logo = Image.open(logo_path)
            resized = self.original_logo.resize((200, 200), Image.LANCZOS)
            self.logo = ImageTk.PhotoImage(resized)
            self.logo_label = tk.Label(root, image=self.logo, bg=self.bg_main)
            self.logo_label.pack(side="bottom", pady=20)
        except Exception as e:
            print(f"Chyba pri načítaní loga: {e}")
            self.logo_label = tk.Label(root, text="Logo sa nenašlo", bg=self.bg_main, fg="white")
            self.logo_label.pack(side="bottom", pady=20)

    def vypocitaj(self):
        nazov = self.nazov_entry.get().strip()
        if not nazov:
            self.vysledok.config(text="Zadaj názov hrozby!", fg="red")
            return

        try:
            p = int(self.pravdepodobnost.get())
            d = int(self.dosledok.get())
        except:
            self.vysledok.config(text="Vyber pravdepodobnosť aj dopad!", fg="red")
            return

        R, kategoria = self.kalkulator.vypocitaj(p, d)
        vysledok_text = f"Skóre: {R} | {kategoria}"

        try:
            self.kalkulator.uloz_do_suboru(nazov, p, d, R, kategoria)
            vysledok_text += "\n✅ Úspešne uložené"
            self.vysledok.config(fg="lime")
        except Exception as e:
            vysledok_text += f"\n❌ Chyba pri ukladaní: {e}"
            self.vysledok.config(fg="red")

        self.vysledok.config(text=vysledok_text)

    def analyzuj_rizika(self):
        """Načíta dáta a zobrazí bodový graf (Pravdepodobnosť × Dôsledok)"""
        data = self.kalkulator.nacitaj_historicke_data()

        if not data:
            messagebox.showinfo("Analýza rizík", "Zatiaľ nie sú žiadne uložené riziká.")
            return

        # Príprava grafu
        plt.figure(figsize=(10, 7))
        colors = {"Nízke": "green", "Stredné": "yellow", "Vysoké": "orange", "Kritické": "red"}

        for zaznam in data:
            color = colors.get(zaznam["Kategoria"], "blue")
            plt.scatter(zaznam["Pravdepodobnost"], zaznam["Dosledok"],
                        color=color, s=120, edgecolors='black', alpha=0.85)

            # Popis bodu (názov hrozby)
            plt.annotate(zaznam["Nazov"][:15], 
                         (zaznam["Pravdepodobnost"], zaznam["Dosledok"]),
                         xytext=(5, 5), textcoords='offset points',
                         fontsize=9, ha='left')

        plt.xlabel("Pravdepodobnosť")
        plt.ylabel("Dôsledok (Dopad)")
        plt.title("Analýza rizík – Pravdepodobnosť vs. Dôsledok")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.xticks([1, 2, 3, 4, 5])
        plt.yticks([1, 2, 3, 4, 5])

        # Legend
        from matplotlib.patches import Patch
        legend_elements = [Patch(facecolor=col, label=cat) for cat, col in colors.items()]
        plt.legend(handles=legend_elements, title="Kategória rizika", loc="upper left")

        plt.tight_layout()
        plt.show()


def spusti_gui():
    root = tk.Tk()
    app = RizikoGUI(root)
    root.mainloop()


if __name__ == "__main__":
    spusti_gui()