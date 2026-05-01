import csv
import os
import unicodedata


class RizikoCalculator:

    def odstran_diakritiku(self, text):
        return ''.join(
            c for c in unicodedata.normalize('NFD', text)
            if unicodedata.category(c) != 'Mn'
        )

    def nacitaj_hodnotu(self, nazov):
        while True:
            try:
                hodnota = int(input(f"Zadaj {nazov} (1-5): "))
                if 1 <= hodnota <= 5:
                    return hodnota
                else:
                    print("Hodnota musí byť v rozsahu 1 až 5.")
            except ValueError:
                print("Zadaj platné celé číslo.")

    def vypocitaj(self, pravdepodobnost, dosledok):
        R = pravdepodobnost * dosledok

        if R <= 4:
            return R, "Nízke"
        elif R <= 9:
            return R, "Stredné"
        elif R <= 16:
            return R, "Vysoké"
        else:
            return R, "Kritické"

    def uloz_do_suboru(self, nazov, pravdepodobnost, dosledok, R, kategoria):
        # === OPRAVA: súbor sa uloží vždy do priečinka, kde je logika.py ===
        script_dir = os.path.dirname(os.path.abspath(__file__))
        subor = os.path.join(script_dir, "historia_rizik.csv")
        # ==================================================================

        subor_existuje = os.path.isfile(subor)

        with open(subor, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter=";")

            # hlavička
            if not subor_existuje:
                writer.writerow(["Nazov", "Pravdepodobnost", "Dosledok", "Skore", "Kategoria"])

            # odstránenie diakritiky LEN pre uloženie
            nazov_bez = self.odstran_diakritiku(nazov)
            kategoria_bez = self.odstran_diakritiku(kategoria)

            writer.writerow([nazov_bez, pravdepodobnost, dosledok, R, kategoria_bez])

    def spusti(self):
        while True:
            nazov = input("\nZadaj názov hrozby: ")

            pravdepodobnost = self.nacitaj_hodnotu("pravdepodobnosť")
            dosledok = self.nacitaj_hodnotu("dôsledok")

            R, kategoria = self.vypocitaj(pravdepodobnost, dosledok)

            print(f"\nSkóre rizika: {R}")
            print(f"Kategória rizika: {kategoria}")

            self.uloz_do_suboru
    def nacitaj_historicke_data(self):
        """
        Načíta všetky historické záznamy z historia_rizik.csv
        Vracia zoznam slovníkov pre ľahké použitie v GUI aj v Matplote.
        """
        script_dir = os.path.dirname(os.path.abspath(__file__))
        subor = os.path.join(script_dir, "historia_rizik.csv")
        
        data = []
        
        if not os.path.isfile(subor):
            return data  # ak súbor ešte neexistuje, vráti prázdny zoznam
        
        with open(subor, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file, delimiter=";")
            for row in reader:
                try:
                    zaznam = {
                        "Nazov": row["Nazov"],
                        "Pravdepodobnost": int(row["Pravdepodobnost"]),
                        "Dosledok": int(row["Dosledok"]),
                        "Skore": int(row["Skore"]),
                        "Kategoria": row["Kategoria"]
                    }
                    data.append(zaznam)
                except (ValueError, KeyError):
                    continue  # preskočí poškodený riadok
        
        return data