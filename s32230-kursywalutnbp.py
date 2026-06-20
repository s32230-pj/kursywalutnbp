import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import os

base_url = "https://api.nbp.pl/api"
df = pd.DataFrame()

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\nNacisnij Enter, aby kontynuowac...")

def pobierz_kursy_waluty(kod, data_od, data_do):
    start = datetime.strptime(data_od, "%Y-%m-%d")
    koniec = datetime.strptime(data_do, "%Y-%m-%d")
    wszystkie_dane = []

    while start <= koniec:
        end_chunk = min(start + timedelta(days=92), koniec)

        url = f"{base_url}/exchangerates/rates/a/{kod}/{start.strftime('%Y-%m-%d')}/{end_chunk.strftime('%Y-%m-%d')}/?format=json"

        try:
            response = requests.get(url)
            response.raise_for_status()
            dane = response.json()

            for rate in dane["rates"]:
                wszystkie_dane.append({
                    "waluta": kod,
                    "data": rate["effectiveDate"],
                    "kurs_sredni": rate["mid"]
                })

        except:
            print(f"Nie udalo sie pobrac danych dla {kod} w zakresie {start.strftime('%Y-%m-%d')} - {end_chunk.strftime('%Y-%m-%d')}")

        start = end_chunk + timedelta(days=1)

    return pd.DataFrame(wszystkie_dane)

def pobierz_wszystkie_dane(kody_walut, data_od, data_do):
    lista_df = []

    for kod in kody_walut:
        df_waluta = pobierz_kursy_waluty(kod, data_od, data_do)
        if not df_waluta.empty:
            lista_df.append(df_waluta)

    if len(lista_df) > 0:
        wynik = pd.concat(lista_df, ignore_index=True)
        wynik["data"] = pd.to_datetime(wynik["data"])
        wynik["zmiana_dzienna"] = wynik.groupby("waluta")["kurs_sredni"].diff()
        wynik["zmiana_procentowa"] = wynik.groupby("waluta")["kurs_sredni"].pct_change() * 100
        return wynik
    else:
        return pd.DataFrame()

def pokaz_srednie_kursy(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
    else:
        srednie = df.groupby("waluta")["kurs_sredni"].mean().reset_index()
        srednie = srednie.rename(columns={"kurs_sredni": "sredni_kurs"})
        print("Srednie kursy z wybranego okresu:\n")
        print(srednie.to_string(index=False))

    pause()

def pokaz_statystyki(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
    else:
        statystyki = df.groupby("waluta")["kurs_sredni"].agg(["mean", "min", "max", "std"])
        statystyki = statystyki.rename(columns={
            "mean": "sredni_kurs",
            "min": "min_kurs",
            "max": "max_kurs",
            "std": "odchylenie_std"
        })
        print("Statystyki dla walut:\n")
        print(statystyki)

    pause()

def wykres_kursow(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
        pause()
    else:
        plt.figure(figsize=(12, 6))

        waluty = df["waluta"].unique()
        for kod in waluty:
            dane_waluty = df[df["waluta"] == kod]
            plt.plot(dane_waluty["data"], dane_waluty["kurs_sredni"], label=kod)

        plt.title("Kursy walut w czasie")
        plt.xlabel("Data")
        plt.ylabel("Kurs sredni")
        plt.legend()
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

def wykres_zmiennosci(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
        pause()
    else:
        statystyki = df.groupby("waluta")["kurs_sredni"].std()

        plt.figure(figsize=(10, 6))
        statystyki.plot(kind="bar")
        plt.title("Zmiennosc walut")
        plt.xlabel("Waluta")
        plt.ylabel("Odchylenie standardowe")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.show()

def wykres_normalizacji(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
        pause()
    else:
        pivot_df = df.pivot(index="data", columns="waluta", values="kurs_sredni")

        # Ustawiamy wartosc poczatkowa na 100, zeby latwiej porownac zmiany walut
        pivot_norm = pivot_df / pivot_df.iloc[0] * 100

        plt.figure(figsize=(12, 6))
        for kolumna in pivot_norm.columns:
            plt.plot(pivot_norm.index, pivot_norm[kolumna], label=kolumna)

        plt.title("Porownanie walut po normalizacji")
        plt.xlabel("Data")
        plt.ylabel("Wartosc startowa = 100")
        plt.legend()
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

def zapisz_do_csv(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
    else:
        nazwa_pliku = input("Podaj nazwe pliku bez .csv: ")
        df.to_csv(f"{nazwa_pliku}.csv", index=False)
        print(f"\nZapisano dane do pliku {nazwa_pliku}.csv")

    pause()

def pokaz_wnioski(df):
    clear_screen()

    if df.empty:
        print("Najpierw pobierz dane.")
    else:
        statystyki = df.groupby("waluta")["kurs_sredni"].agg(["mean", "std"])
        najwyzszy_sredni = statystyki["mean"].idxmax()
        najbardziej_zmienna = statystyki["std"].idxmax()

        print("Wnioski:\n")
        print("Waluta z najwyzszym srednim kursem:", najwyzszy_sredni)
        print("Najbardziej zmienna waluta:", najbardziej_zmienna)

    pause()

def zmien_ustawienia():
    clear_screen()

    waluty_input = input("Podaj kody walut oddzielone przecinkami, np. EUR,USD,CHF: ")
    kody_walut = [x.strip().upper() for x in waluty_input.split(",") if x.strip() != ""]

    data_od = input("Podaj date poczatkowa (YYYY-MM-DD): ")
    data_do = input("Podaj date koncowa (YYYY-MM-DD): ")

    return kody_walut, data_od, data_do

def menu_startowe():
    kody_walut = ["EUR", "USD", "CHF", "GBP"]
    data_od = "2025-01-01"
    data_do = "2025-05-31"

    while True:
        clear_screen()
        print("=" * 50)
        print("ANALIZA KURSOW WALUT Z API NBP")
        print("=" * 50)
        print("Aktualne ustawienia:\n")
        print("Waluty:", ", ".join(kody_walut))
        print("Data od:", data_od)
        print("Data do:", data_do)
        print("\nMENU STARTOWE:")
        print("1. Zatwierdz i pobierz dane z API NBP")
        print("2. Zmien waluty i zakres dat")
        print("0. Zakoncz program")

        wybor = input("\nWybierz opcje: ")

        if wybor == "1":
            clear_screen()
            print("Pobieranie danych z API NBP...\n")
            df = pobierz_wszystkie_dane(kody_walut, data_od, data_do)

            if df.empty:
                print("Nie pobrano zadnych danych.")
                pause()
            else:
                print("Pobrano dane poprawnie.")
                print("Liczba rekordow:", len(df))
                pause()
                wynik = menu_glowne(df, kody_walut, data_od, data_do)

                if wynik == "zakoncz":
                    break
                else:
                    kody_walut, data_od, data_do = wynik

        elif wybor == "2":
            kody_walut, data_od, data_do = zmien_ustawienia()

        elif wybor == "0":
            clear_screen()
            print("Koniec programu.")
            break

        else:
            print("\nNiepoprawny wybor.")
            pause()

def menu_glowne(df, kody_walut, data_od, data_do):
    while True:
        clear_screen()
        print("=" * 50)
        print("ANALIZA KURSOW WALUT Z API NBP")
        print("=" * 50)
        print("Aktualne ustawienia:\n")
        print("Waluty:", ", ".join(kody_walut))
        print("Data od:", data_od)
        print("Data do:", data_do)
        print("\nMENU GLOWNE:")
        print("1. Pokaz srednie kursy z tego okresu")
        print("2. Pokaz statystyki")
        print("3. Pokaz wykres kursow")
        print("4. Pokaz wykres zmiennosci")
        print("5. Pokaz wykres porownania po normalizacji")
        print("6. Zapisz dane do CSV")
        print("7. Pokaz proste wnioski")
        print("8. Zmien waluty i zakres dat")
        print("0. Zakoncz program")

        wybor = input("\nWybierz opcje: ")

        if wybor == "1":
            pokaz_srednie_kursy(df)

        elif wybor == "2":
            pokaz_statystyki(df)

        elif wybor == "3":
            wykres_kursow(df)

        elif wybor == "4":
            wykres_zmiennosci(df)

        elif wybor == "5":
            wykres_normalizacji(df)

        elif wybor == "6":
            zapisz_do_csv(df)

        elif wybor == "7":
            pokaz_wnioski(df)

        elif wybor == "8":
            nowe_kody_walut, nowe_data_od, nowe_data_do = zmien_ustawienia()
            return nowe_kody_walut, nowe_data_od, nowe_data_do

        elif wybor == "0":
            return "zakoncz"

        else:
            print("\nNiepoprawny wybor.")
            pause()

menu_startowe()