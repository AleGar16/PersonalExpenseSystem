create table if not exists categorie(
	id bigint generated always as identity primary key,
	nome varchar(100) not null unique check (length(btrim(nome)) > 0)
);

create table if not exists spese(
	id bigint generated always as identity primary key,
	dataSpesa date not null,
	importo numeric(10,2) not null check(importo > 0),
	categoriaID bigint not null,
	descrizione varchar(1000),
	constraint fkSpeseCategoria
		foreign key(categoriaID) references categorie(id)
		on delete restrict
		on update cascade
);


create table if not exists calcoloBudget(
	id bigint generated always as identity primary key,
	mese varchar(7) not null check (mese ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'),
	importoBudget numeric(10,2) not null check(importoBudget > 0),
	categoriaID bigint not null,
	constraint fkSpeseCategoria
		foreign key(categoriaID) references categorie(id)
		on delete restrict
		on update cascade,
	constraint budgetCategoriaMese
		unique(categoriaID, mese)
	
);

insert into categorie (nome) values ('Alimentari'), ('Trasporti'), ('Svago')
on conflict (nome) do nothing;

INSERT INTO spese (dataSpesa, importo, categoriaID, descrizione)
SELECT '2025-01-15', 25.00, id, 'Pranzo'
FROM categorie WHERE nome = 'Alimentari';

INSERT INTO spese (dataSpesa, importo, categoriaID, descrizione)
SELECT '2025-01-20', 295.50, id, 'Spesa mensile supermercato'
FROM categorie WHERE nome = 'Alimentari';

INSERT INTO spese (dataspesa , importo, categoriaID, descrizione)
SELECT '2025-01-10', 120.00, id, 'Abbonamento mezzi'
FROM categorie WHERE nome = 'Trasporti';

INSERT INTO calcolobudget  (mese, importobudget , categoriaID)
SELECT '2025-01', 300.00, id
FROM categorie WHERE nome = 'Alimentari'
ON CONFLICT(categoriaID, mese) DO UPDATE SET importobudget  = excluded.importobudget;

INSERT INTO calcolobudget  (mese, importobudget, categoriaID)
SELECT '2025-01', 150.00, id
FROM categorie WHERE nome = 'Trasporti'
ON CONFLICT(categoriaID, mese) DO UPDATE SET importobudget = excluded.importobudget;



select * from spese s

select * from categorie c 