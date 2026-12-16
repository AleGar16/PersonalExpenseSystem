# Sistema Spese Personali (Python + PostgreSQL)

Applicazione a riga di comando in Python collegata a un database **PostgreSQL** tramite **Psycopg 3 (`psycopg`)** per gestire categorie, registrare spese, impostare budget mensili e consultare report riepilogativi.

## Funzionalità principali
- **Gestione Categorie:** inserimento di nuove categorie con controllo di unicità e non-vuotezza.
- **Inserimento Spese:** registrazione di spese con data (`YYYY-MM-DD`), importo positivo (`Decimal` / `NUMERIC`), categoria esistente e descrizione facoltativa.
- **Budget Mensile:** definizione o aggiornamento del budget per categoria e mese (`YYYY-MM`).
- **Reportistica:**
  1. Totale spese per categoria.
  2. Spese mensili a confronto con il budget (`NEI LIMITI`, `SUPERAMENTO BUDGET`, `BUDGET NON IMPOSTATO`).
  3. Elenco completo delle spese ordinate per data.

## Requisiti
- **Python:** versione **3.12.6 o superiore** (utilizza `match / case`).
- **PostgreSQL:** istanza PostgreSQL attiva e accessibile.
- **Dipendenza esterna:** `psycopg[binary]` (`psycopg` v3).
- **Librerie standard Python utilizzate:** `os`, `datetime`, `decimal`.

## Struttura del repository
```text
PersonalExpenseSystem/
├── src/
│   └── main.py          # Codice sorgente Python del programma
├── sql/
│   └── database.sql     # Script DDL, dati di esempio e test dei vincoli
├── demo/
│   └── demo_video.mp4   # Video dimostrativo del funzionamento
└── README.md


#Preparazione del database e variabili d'ambiente
Avviare DBEaver e creare il database di tipo PostgreSQL col nome "ElaboratoDB", quindi eseguire lo script in sql/database.sql per creare le tabelle (categorie, spese, calcolobudget). Nello stesso file sql/database.sql sono presenti anche i dati di esempio e le query di inserimento.

Impostare le variabili d'ambiente per la connessione
    - $env:PGHOST="localhost"
    - $env:PGPORT="5432"
    - $env:PGDATABASE="ElaboratoDB"
    - $env:PGUSER="postgres"
    - $env:PGPASSWORD="Rpga_121"
    - $env:PGSSLMODE="disable"


#Installazione ed esecuzione

Per prima cosa installare **psycopg[binary]**:
    - py -m pip install "psycopg[binary]"