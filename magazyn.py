%%writefile magazyn.py
# -*- coding: utf-8 -*-
import pandas as pd
import random

def generuj_towary(seed=42):
    """
    Generuje początkowy stan magazynu z użyciem określonego ziarna generatora.
    Zwraca DataFrame z kolumnami 'nazwa' (string) i 'liczba' (int).
    """
    # Ustalamy ziarno dla powtarzalności wyników
    rng = random.Random(seed)
    
    # Przykładowe towary dla wariantu elektroniki
    produkty = [
        "Smartfon Pro", 
        "Laptop Biurowy", 
        "Tablet Graficzny", 
        "Ładowarka USB-C", 
        "Słuchawki Bezprzewodowe", 
        "Monitor IPS 24",
        "Klawiatura Mechaniczna"
    ]
    
    dane = []
    for prod in produkty:
        # Losowa liczba sztuk od 5 do 30
        liczba = rng.randint(5, 30)
        dane.append({"nazwa": prod, "liczba": liczba})
        
    return pd.DataFrame(dane)

def przyjecie(df, nazwa, n):
    """
    Przyjmuje towar do magazynu. Zwiększa liczbę istniejącego towaru
    lub dodaje nowy towar, jeśli nie istniał. Zwraca nową kopię DataFrame.
    """
    # Zawsze pracujemy na kopii
    nowy_df = df.copy()
    nazwa_strip = nazwa.strip()
    
    # Sprawdzamy czy towar już istnieje w tabeli
    maska = nowy_df["nazwa"] == nazwa_strip
    if maska.any():
        # Zwiększamy ilość (bezpieczna modyfikacja na kopii bez warningów)
        idx = nowy_df.index[maska][0]
        nowy_df.loc[idx, "liczba"] += n
    else:
        # Tworzymy nowy wiersz jako mały DataFrame
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa_strip, "liczba": n}])
        # Łączymy za pomocą pd.concat (nie używamy .loc[len(df)])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)
        
    return nowy_df

def wydanie(df, nazwa, n):
    """
    Wydaje towar z magazynu. Zwraca nową kopię DataFrame.
    Zgłasza ValueError, jeśli towaru nie ma lub jego ilość jest niewystarczająca.
    """
    nowy_df = df.copy()
    nazwa_strip = nazwa.strip()
    
    maska = nowy_df["nazwa"] == nazwa_strip
    if not maska.any():
        raise ValueError(f"Błąd: Towar '{nazwa_strip}' nie istnieje w magazynie!")
        
    idx = nowy_df.index[maska][0]
    obecny_stan = nowy_df.loc[idx, "liczba"]
    
    if obecny_stan < n:
        raise ValueError(f"Błąd: Brak wystarczającej ilości towaru '{nazwa_strip}'. Dostępne: {obecny_stan}, żądano: {n}.")
        
    # Pomniejszamy stan (stan może spaść do 0, ale nie może być ujemny)
    nowy_df.loc[idx, "liczba"] -= n
    return nowy_df

def podsumowanie_magazynu(df):
    """
    [Funkcja dodatkowa] Oblicza łączną liczbę wszystkich sztuk towarów
    oraz liczbę różnych pozycji (unikalnych produktów) w magazynie.
    """
    suma_sztuk = int(df["liczba"].sum())
    liczba_pozycji = len(df)
    return suma_sztuk, liczba_pozycji
