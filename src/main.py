from datetime import datetime
from decimal import Decimal, InvalidOperation
import os
import psycopg

MENU_PRINCIPALE = """
-------------------------
SISTEMA SPESE PERSONALI
-------------------------
1. Gestione Categorie
2. Inserisci Spesa
3. Definisci Budget Mensile
4. Visualizza Report
5. Esci
-------------------------
"""

MENU_REPORT = """
-------------------------
MENU DEI REPORT
-------------------------
1. Totale spese per categoria
2. Spese mensili vs budget
3. Elenco completo delle spese ordinate per data
4. Ritorna al menu principale
-------------------------
"""


def inizializza_db() -> psycopg.Connection:
    return psycopg.connect(
        host=os.getenv("PGHOST", "localhost"),
        port=int(os.getenv("PGPORT", "5432")),
        dbname=os.getenv("PGDATABASE", "ElaboratoDB"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", "Rpga_121"),
        sslmode=os.getenv("PGSSLMODE", "disable"),
    )


def leggi_importo_positivo(prompt: str, nome_campo: str) -> Decimal | None:
    grezzo = input(prompt).strip().replace(",", ".")
    try:
        valore = Decimal(grezzo)
    except InvalidOperation:
        print(f"Errore: inserisci un numero valido per {nome_campo}.")
        return None

    if not valore.is_finite() or valore <= 0:
        print(f"Errore: {nome_campo} deve essere maggiore di zero.")
        return None

    return valore


def leggi_data_valida(prompt: str) -> str | None:
    valore = input(prompt).strip()
    try:
        datetime.strptime(valore, "%Y-%m-%d")
    except ValueError:
        print("Errore: inserisci una data valida nel formato YYYY-MM-DD.")
        return None
    return valore


def leggi_mese_valido(prompt: str) -> str | None:
    valore = input(prompt).strip()
    try:
        datetime.strptime(valore, "%Y-%m")
    except ValueError:
        print("Errore: inserisci un mese valido nel formato YYYY-MM.")
        return None
    return valore


def recupera_id_categoria(cur: psycopg.Cursor, nome_categoria: str) -> int | None:
    cur.execute("SELECT id FROM categorie WHERE nome = %s", (nome_categoria,))
    riga = cur.fetchone()
    return riga[0] if riga is not None else None

#Modulo 1 - Gestione delle categorie
def gestione_categorie(conn: psycopg.Connection) -> None:
    nome = input("Inserisci il nome della categoria: ").strip()
    if not nome:
        print("Errore: il nome della categoria non può essere vuoto.")
        return

    try:
        with conn.cursor() as cur:
            if recupera_id_categoria(cur, nome) is not None:
                print("La categoria esiste già.")
                return
            cur.execute("INSERT INTO categorie (nome) VALUES (%s)", (nome,))
        conn.commit()
        print("Categoria inserita correttamente.")
    except psycopg.Error as exc:
        conn.rollback()
        print(f"Errore database: {exc}")

#Modulo 2 - Inserimento di una spesa
def inserisci_spesa(conn: psycopg.Connection) -> None:
    data_spesa = leggi_data_valida("Data (YYYY-MM-DD): ")
    if data_spesa is None:
        return

    importo = leggi_importo_positivo("Importo: ", "l'importo")
    if importo is None:
        return

    nome_categoria = input("Nome della categoria: ").strip()
    if not nome_categoria:
        print("Errore: la categoria non esiste.")
        return

    descrizione = input("Descrizione (facoltativa): ").strip()

    try:
        with conn.cursor() as cur:
            categoria_id = recupera_id_categoria(cur, nome_categoria)
            if categoria_id is None:
                print("Errore: la categoria non esiste.")
                return

            cur.execute(
                """
                INSERT INTO spese (dataspesa, importo, categoriaid, descrizione)
                VALUES (%s, %s, %s, %s)
                """,
                (data_spesa, importo, categoria_id, descrizione or None),
            )
        conn.commit()
        print("Spesa inserita correttamente.")
    except psycopg.Error as exc:
        conn.rollback()
        print(f"Errore database: {exc}")

#Modulo 3 - Definizione del budget mensile
def definisci_budget_mensile(conn: psycopg.Connection) -> None:
    mese = leggi_mese_valido("Mese (YYYY-MM): ")
    if mese is None:
        return

    nome_categoria = input("Nome della categoria: ").strip()
    if not nome_categoria:
        print("Errore: la categoria non esiste.")
        return

    budget = leggi_importo_positivo("Importo del budget: ", "il budget")
    if budget is None:
        return

    try:
        with conn.cursor() as cur:
            categoria_id = recupera_id_categoria(cur, nome_categoria)
            if categoria_id is None:
                print("Errore: la categoria non esiste.")
                return

            cur.execute(
                """
                INSERT INTO calcoloBudget (mese, importobudget, categoriaid)
                VALUES (%s, %s, %s)
                ON CONFLICT (categoriaid, mese)
                DO UPDATE SET importobudget = EXCLUDED.importobudget
                """,
                (mese, budget, categoria_id),
            )
        conn.commit()
        print("Budget mensile salvato correttamente.")
    except psycopg.Error as exc:
        conn.rollback()
        print(f"Errore database: {exc}")

#Creazione dei report
        #Report 1 - Totale delle spese per categoria
def report_totale_per_categoria(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT c.nome, COALESCE(SUM(s.importo), 0) AS totale
            FROM categorie c
            LEFT JOIN spese s ON s.categoriaid = c.id
            GROUP BY c.id, c.nome
            ORDER BY c.nome ASC
            """
        )
        righe = cur.fetchall()

    print("\nCategoria........Totale Speso")
    for nome_cat, totale in righe:
        print(f"{nome_cat}........{Decimal(totale):.2f}")

    #Report 2 - Spese Mensili vs Budget
def report_spese_vs_budget(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            WITH spese_mese AS (
                SELECT
                    categoriaid,
                    TO_CHAR(dataspesa, 'YYYY-MM') AS mese,
                    SUM(importo) AS totale_speso
                FROM spese
                GROUP BY categoriaid, TO_CHAR(dataspesa, 'YYYY-MM')
            )
            SELECT
                COALESCE(b.mese, sm.mese) AS mese,
                c.nome AS categoria,
                b.importobudget AS budget,
                COALESCE(sm.totale_speso, 0) AS speso
            FROM calcoloBudget b
            FULL OUTER JOIN spese_mese sm
                ON sm.categoriaid = b.categoriaid AND sm.mese = b.mese
            JOIN categorie c
                ON c.id = COALESCE(b.categoriaid, sm.categoriaid)
            ORDER BY mese ASC, categoria ASC
            """
        )
        righe = cur.fetchall()

    print()
    for mese, cat_nome, budget, speso in righe:
        speso_val = Decimal(speso)
        if budget is None:
            stato = "BUDGET NON IMPOSTATO"
            budget_str = "N/D"
        else:
            budget_val = Decimal(budget)
            budget_str = f"{budget_val:.2f}"
            stato = "SUPERAMENTO BUDGET" if speso_val > budget_val else "NEI LIMITI"

        print(f"Mese: {mese}")
        print(f"Categoria: {cat_nome}")
        print(f"Budget: {budget_str}")
        print(f"Speso: {speso_val:.2f}")
        print(f"Stato: {stato}\n")

    #Report 3 - Elenco Completo delle spese
def report_elenco_spese(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT
                TO_CHAR(s.dataspesa, 'YYYY-MM-DD'),
                c.nome,
                s.importo,
                COALESCE(s.descrizione, '')
            FROM spese s
            JOIN categorie c ON c.id = s.categoriaid
            ORDER BY s.dataspesa ASC, s.id ASC
            """
        )
        righe = cur.fetchall()

    print("\nData            Categoria       Importo   Descrizione")
    print("--------------------------------------------------------------")
    for data_s, cat_nome, imp, desc in righe:
        print(f"{data_s:<15} {cat_nome:<15} {Decimal(imp):>7.2f}   {desc}")

#Modulo 4 - Visualizzazione dei Report
def visualizza_report(conn: psycopg.Connection) -> None:
    while True:
        print(MENU_REPORT, end="")
        scelta_report = input("Inserisci la tua scelta: ").strip()

        match scelta_report:
            case "1":
                report_totale_per_categoria(conn)
            case "2":
                report_spese_vs_budget(conn)
            case "3":
                report_elenco_spese(conn)
            case "4":
                return
            case _:
                print("Scelta non valida. Riprovare.")


def main() -> None:
    print("Ciao! Benvenuto nel programma.")
    conn = inizializza_db()

    try:
        while True:
            print(MENU_PRINCIPALE, end="")
            scelta = input("Inserisci la tua scelta: ").strip()

            match scelta:
                case "1":
                    gestione_categorie(conn)
                case "2":
                    inserisci_spesa(conn)
                case "3":
                    definisci_budget_mensile(conn)
                case "4":
                    visualizza_report(conn)
                case "5":
                    print("Uscita dal programma.")
                    break
                case _:
                    print("Scelta non valida. Riprovare.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
