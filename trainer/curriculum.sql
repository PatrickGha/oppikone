BEGIN;
CREATE TABLE exercises (
    id INTEGER PRIMARY KEY,
    language TEXT NOT NULL,
    title TEXT NOT NULL,
    task TEXT NOT NULL,
    hint TEXT NOT NULL,
    starter TEXT NOT NULL,
    expected TEXT NOT NULL
);
INSERT INTO exercises VALUES
(1,'python','Tervehdys','Tulosta sana Moi! huutomerkin kanssa.','Laita teksti lainausmerkkeihin sulkujen sisään.','print("")','Moi!'),
(2,'python','Yhteenlasku','Laske 1 + 2 ja tulosta tulos.','Voit kirjoittaa laskun suoraan print-funktion sulkuihin.','print()','3'),
(3,'python','Kaksinkertainen määrä','Korissa on neljä omenaa. Tulosta kahden samanlaisen korin omenoiden yhteismäärä.','Kertolaskun merkki on *.','omenat = 4
print()','8'),
(4,'python','Kolme askelta','Tulosta luvut 1, 2 ja 3 omille riveilleen silmukan avulla.','range(1, 4) antaa luvut yhdestä kolmeen. Sisennä print-rivi.','for luku in range(1, 4):
    pass','1
2
3');
COMMIT;
