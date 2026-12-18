# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Parts 1–3: commands, conditions, loops and first functions."""


def populate(c):
    section, series, add = c.section, c.series, c.add
    section(1, 1, "ohjelmoinnin-aloittaminen", "Ohjelmoinnin aloittaminen", '''Teksti, luvut ja komennot

Ohjelma on kuin tarkka ohje koneelle. Kone lukee ohjeet yleensä ylhäältä alaspäin. print tarkoittaa, että ohjelma näyttää jotakin ruudulla. Kirjoita print, avaa sulut (, kirjoita niiden sisään se mitä haluat näyttää ja sulje sulut ).

    print("Kissa")
    print("Koira")

Tämä näyttää Kissa ensimmäisellä rivillä ja Koira toisella. Lainausmerkit kertovat Pythonille, missä teksti alkaa ja päättyy. Ne eivät näy tulosteessa. Huomaa isot ja pienet kirjaimet sekä välilyönnit.

Luvut ja laskut

Luvun voi kirjoittaa sellaisenaan. + yhdistää määriä: jos sinulla on kaksi nappia ja saat kolme lisää, niitä on viisi.

    print(2 + 3)

Tuloksena on 5. Jos kirjoitat "2 + 3" lainausmerkeissä, ohjelma tulostaa laskun tekstinä. * tarkoittaa kertolaskua, jossa sama määrä toistetaan: 3 * 2 on 3 + 3 eli 6. Pythonissa # aloittaa kommentin, joka on muistiinpano ihmiselle.''')
    series(
        "Ensimmäinen tuloste",
        'Tulosta täsmälleen teksti: $word',
        'Kirjoita sana lainausmerkkien sisään.',
        'print("")',
        'print("$word")',
        'call:print',
        'word',
        [(w,w) for w in ('Hei!','Kissa','Hyvää päivää!',':-)','Python on hauskaa.')],
    )
    series(
        "Kaksi riviä",
        'Tulosta ensin $first ja seuraavalle riville $second. Käytä kahta print-komentoa.',
        'Kirjoita toinen print omalle rivilleen.',
        'print("")\nprint("")',
        'print("$first")\nprint("$second")',
        'call:print',
        'first second',
        [(x,y,f'{x}\n{y}') for x,y in [('Aamu','Ilta'),('Puna','Sini'),('Yksi','Kaksi'),('Kuu','Aurinko')]],
    )
    series(
        "Lasku ruudulle",
        'Laske $a + $b +-merkillä ja tulosta vastaus.',
        'Laita lasku sulkuihin ilman lainausmerkkejä.',
        'print()',
        'print($a + $b)',
        'call:print operator:Add',
        'a b',
        [(x,y,x+y) for x,y in [(2,4),(3,5),(6,2)]],
    )
    add(
        'Yhteenlasku',
        'Laske lukujen 7 ja 8 summa +-merkillä ja tulosta tulos print-komennolla.',
        'Kirjoita lasku print-funktion sulkujen sisään.',
        'print()',
        'print(7+8)',
        15,
        'call:print operator:Add',
        legacy_id=5,
    )
    series(
        "Luku tekstin sijaan",
        'Tulosta $a kertaa $b eli tulo käyttämällä *-merkkiä.',
        'Käytä print($a * ...).',
        'print()',
        'print($a * $b)',
        'call:print operator:Mult',
        'a b',
        [(x,y,x*y) for x,y in [(2,3),(4,2),(5,3)]],
    )

    section(1, 2, "tietoa-kayttajalta", "Tietoa käyttäjältä", '''Syöte ja muuttuja

Syöte tarkoittaa tietoa, jota ohjelma vastaanottaa. input() odottaa yhtä tekstiriviä. Koodipaja antaa tehtävässä kerrotun syötteen automaattisesti, joten voit toistaa saman kokeen. Kirjoita input() ilman kysymystekstiä, jos tehtävä pyytää vain vastauksen.

    nimi = input()
    print(nimi)

Jos syöte on Leevi, tuloste on Leevi. nimi on muuttuja eli nimetty paikka tiedolle. = tallentaa oikealla olevan arvon vasemmalla olevaan nimeen. Muuttujan nimeä ei laiteta lainausmerkkeihin, kun haluat käyttää sen arvoa.

Voit yhdistää tekstiä +-merkillä. Välilyönti on merkki muiden joukossa:

    nimi = input()
    print("Moi " + nimi)

Jos syöte on Aada, tulos on Moi Aada. Kaksi input()-kutsua lukee kaksi riviä samassa järjestyksessä kuin ne annettiin.''')
    series(
        'Lue ja näytä',
        'Lue yksi rivi input()-komennolla muuttujaan sana ja tulosta sen arvo. Harjoitussyöte: $word.',
        'Muuttujaan sijoittaminen alkaa sana = input().',
        'sana = \nprint()',
        'sana = input()\nprint(sana)',
        'call:input node:Assign call:print',
        'word',
        [(w,w) for w in ['Aada','Omena','Helsinki','Koiranpentu','Pallo']],
        input='$word\n',
    )
    series(
        'Tervehdys syötteestä',
        'Lue nimi input()-komennolla. Tulosta Moi ja nimi välilyönnillä, esimerkiksi syötteellä $word tulosta Moi $word. Yhdistä tekstit +-merkillä.',
        'Muista välilyönti tekstissä "Moi ".',
        'nimi = input()\nprint()',
        'nimi = input()\nprint("Moi " + nimi)',
        'call:input operator:Add call:print',
        'word',
        [(w,'Moi '+w) for w in ['Eeli','Sofia','Nalle','Miro','Lumi']],
        input='$word\n',
    )
    series(
        'Kaksi tietoa',
        'Lue kaksi riviä input()-komennoilla ja tulosta ne käänteisessä järjestyksessä omille riveilleen. Syötteet: $first, sitten $second.',
        'Tallenna molemmat eri muuttujiin.',
        'eka = input()\ntoka = input()\nprint()\nprint()',
        'eka = input()\ntoka = input()\nprint(toka)\nprint(eka)',
        'call:input node:Assign call:print',
        'first second',
        [(x,y,f'{y}\n{x}') for x,y in [('Kala','Lintu'),('A','B'),('Kuu','Tähti'),('Metsä','Järvi'),('Omena','Päärynä')]],
        input='$first\n$second\n',
    )

    section(1, 3, "lisaa-muuttujista", "Lisää muuttujista", '''Muuttuja ja sen arvo

Ajattele muuttujaa nimettynä laatikkona. Lause pisteet = 4 kertoo, että laatikossa pisteet on luku 4. print(pisteet) näyttää luvun 4, kun taas print("pisteet") näyttää sanan pisteet.

    pisteet = 4
    pisteet = pisteet + 2
    print(pisteet)

Toisella rivillä luetaan vanha arvo, lisätään 2 ja tallennetaan uusi arvo 6. = ei ole matematiikan yhtäsuuruusmerkki tässä merkityksessä. Se on tallennusohje. Muuttujan nimi voi sisältää kirjaimia, numeroita ja alaviivoja, mutta ei välilyöntejä. Käytä kuvaavia nimiä.

Luvut ja tekstit ovat eri tietotyyppejä. print voi näyttää monta arvoa pilkulla eroteltuina:

    nimi = "Oona"
    ika = 9
    print(nimi, ika)

Tuloste on Oona 9.''')
    series(
        'Nimetty arvo',
        'Tallenna luku $n muuttujaan pisteet ja tulosta muuttuja.',
        'Kirjoita pisteet = $n, sitten print(pisteet).',
        'pisteet = \nprint()',
        'pisteet = $n\nprint(pisteet)',
        'node:Assign call:print',
        'n',
        [(n,n) for n in [3,8,12,25]],
    )
    series(
        'Pisteitä lisää',
        'Tallenna $a muuttujaan pisteet, lisää siihen $b käyttäen +-merkkiä ja tulosta uusi arvo.',
        'pisteet = pisteet + ... käyttää vanhaa arvoa.',
        'pisteet = $a\npisteet = \nprint()',
        'pisteet = $a\npisteet = pisteet + $b\nprint(pisteet)',
        'node:Assign operator:Add call:print',
        'a b',
        [(x,y,x+y) for x,y in [(3,2),(10,4),(7,6),(15,5)]],
    )
    series(
        'Teksti ja luku',
        'Tallenna nimi $name ja ikä $age kahteen muuttujaan. Tulosta ne samalla rivillä pilkulla erotetussa print-kutsussa.',
        'print(nimi, ika) lisää väliin välilyönnin.',
        'nimi = ""\nika = \nprint()',
        'nimi = "$name"\nika = $age\nprint(nimi, ika)',
        'node:Assign call:print',
        'name age',
        [(x,y,f'{x} {y}') for x,y in [('Mila',8),('Olli',10),('Eero',9)]],
    )

    section(1, 4, "laskentaa-luvuilla", "Laskentaa luvuilla", '''Neljä laskutoimitusta ja muut laskut

Yhteenlasku + yhdistää määriä. Vähennyslasku - ottaa osan pois: 9 - 3 on 6. Kertolasku * on saman määrän toistoa: 4 * 3 tarkoittaa kolme neljän ryhmää eli 12. Jakolasku / jakaa määrän tasan: 12 / 3 on 4.0. Pisteellä erotettu desimaaliosa kertoo, että Python käyttää desimaalilukua (float).

    print(12 // 5)
    print(12 % 5)

// antaa kokonaisina mahtuvien ryhmien määrän (2). % antaa yli jäävän määrän (2). Jos 12 karkkia jaetaan viiden karkin pusseihin, tulee kaksi täyttä pussia ja kaksi irtokarkkia. ** on potenssi: 3 ** 2 tarkoittaa 3 * 3 eli 9.

Python laskee kertomisen ja jakamisen ennen yhteenlaskua. Sulut muuttavat järjestystä: (2 + 3) * 4 on 20. Ilman sulkuja 2 + 3 * 4 on 14.

input palauttaa tekstiä. int muuttaa kokonaisluvun tekstin luvuksi ja float muuttaa desimaaliluvun tekstin luvuksi.

    luku = int(input())
    print(luku + 2)

Syötteellä 5 tulos on 7. Muista käyttää desimaalissa pistettä, esimerkiksi 2.5. Nollalla ei voi jakaa.''')
    for symbol, op, label, pairs, calculate in [
        ('-','Sub','Vähennys',[(9,3),(15,7),(20,6),(11,4)],lambda x,y:x-y),
        ('*','Mult','Kertolasku',[(3,4),(5,6),(2,8),(7,3)],lambda x,y:x*y),
        ('/','Div','Tasajako',[(12,3),(15,2),(20,5),(7,2)],lambda x,y:x/y),
        ('//','FloorDiv','Täydet ryhmät',[(13,4),(20,6),(17,5),(9,2)],lambda x,y:x//y),
        ('%','Mod','Jakojäännös',[(13,4),(20,6),(17,5),(9,2)],lambda x,y:x%y),
        ('**','Pow','Potenssi',[(2,3),(5,2),(3,3),(4,2)],lambda x,y:x**y),
    ]:
        series(
            label,
            f'Laske $a {symbol} $b ja tulosta tulos käyttäen merkkiä {symbol}.',
            f'Kirjoita laskumerkki {symbol} lukujen väliin.',
            'print()',
            f'print($a {symbol} $b)',
            f'operator:{op} call:print',
            'a b',
            [(x,y,calculate(x,y)) for x,y in pairs],
        )
    series(
        'Laskujärjestys',
        'Laske ensin $a + $b ja kerro summa luvulla $n. Käytä sulkuja ja tulosta tulos.',
        'Sulkeiden sisällä oleva lasku tehdään ensin.',
        'print()',
        'print(($a + $b) * $n)',
        'operator:Add operator:Mult call:print',
        'a b n',
        [(x,y,n,(x+y)*n) for x,y,n in [(2,3,4),(3,5,2),(5,1,3)]],
    )
    series(
        'Luku syötteestä',
        'Lue kokonaisluku int(input())-komennoilla ja lisää siihen $b. Tulosta summa. Syöte: $a.',
        'int muuttaa syötteen luvuksi.',
        'luku = int(input())\nprint()',
        'luku = int(input())\nprint(luku + $b)',
        'call:input call:int operator:Add call:print',
        'a b',
        [(x,y,x+y) for x,y in [(7,3),(8,5),(20,4)]],
        input='$a\n',
    )
    series(
        'Desimaalit',
        'Lue desimaaliluku float(input())-komennoilla ja kerro se luvulla $b. Tulosta tulos. Syöte: $a.',
        'float tunnistaa pisteellä kirjoitetun desimaalin.',
        'luku = float(input())\nprint()',
        'luku = float(input())\nprint(luku * $b)',
        'call:float call:input operator:Mult call:print',
        'a b',
        [(x,y,x*y) for x,y in [(2.5,2),(1.5,4),(3.25,2)]],
        input='$a\n',
    )

    section(1, 5, "ehtorakenne", "Ehtorakenne", '''Vertailu ja if

Ehto on kysymys, johon vastaus on tosi (True) tai epätosi (False). > tarkoittaa suurempi kuin, < pienempi kuin. >= tarkoittaa suurempi tai yhtä suuri ja <= pienempi tai yhtä suuri. == kysyy ovatko arvot samat ja != kysyy ovatko ne erilaiset.

    pisteet = 8
    if pisteet > 5:
        print("Hyvä!")

if aloittaa ehdon. Kaksoispiste päättää ehtorivin. Seuraava yhdellä sarkaimella (Tab) sisennetty komento suoritetaan vain, jos ehto on tosi. Jos pisteitä on 3, print jää väliin. Sisennys kertoo Pythonille, mitkä rivit kuuluvat ehtoon. Koodipajassa yksi sarkain näkyy neljän merkin levyisenä. Käytä samaa sisennystapaa kaikilla riveillä.

    luku = int(input())
    if luku == 4:
        print("Neljä")
    print("Loppu")

Syötteellä 4 näkyy Neljä ja Loppu, muilla luvuilla vain Loppu. Yksi = tallentaa arvon, kaksi == vertailee.''')
    for symbol, op, title, cases, compare in [
        ('>','Gt','Suurempi kuin',[(8,5),(3,5),(5,5),(12,4),(1,3)],lambda x,y:x>y),
        ('<','Lt','Pienempi kuin',[(2,5),(7,3),(3,3),(0,9),(8,1)],lambda x,y:x<y),
        ('==','Eq','Sama luku',[(4,4),(3,4),(0,0),(7,2),(9,9)],lambda x,y:x==y),
        ('>=','GtE','Vähintään',[(10,10),(8,10),(12,10),(5,5),(1,2)],lambda x,y:x>=y),
        ('<=','LtE','Enintään',[(4,5),(6,5),(5,5),(2,1)],lambda x,y:x<=y),
        ('!=','NotEq','Eri luku',[(4,5),(4,4),(0,1),(3,3)],lambda x,y:x!=y),
    ]:
        series(
            title,
            f'Lue kokonaisluku (syöte $a). Jos luku {symbol} $b, tulosta Kyllä. Tulosta lopuksi aina Loppu. Käytä if-ehtoa ja merkkiä {symbol}.',
            'Sisennä vain Kyllä-tuloste. Viimeinen print on ilman sisennystä.',
            'luku = int(input())\nif :\n    pass\nprint("Loppu")',
            f'luku = int(input())\nif luku {symbol} $b:\n    print("Kyllä")\nprint("Loppu")',
            f'node:If operator:{op} call:input call:int call:print',
            'a b',
            [(x,y,'Kyllä\nLoppu' if compare(x,y) else 'Loppu') for x,y in cases],
            input='$a\n',
        )
    series(
        'Tekstivertailu',
        'Lue sana. Jos se on $match, tulosta Löytyi. Tulosta lopuksi Valmis. Syöte: $word.',
        'Vertaa muuttujaa lainausmerkeissä olevaan sanaan ==-merkillä.',
        'sana = input()\nif :\n    pass\nprint("Valmis")',
        'sana = input()\nif sana == "$match":\n    print("Löytyi")\nprint("Valmis")',
        'node:If operator:Eq call:input call:print',
        'word match',
        [(x,y,('Löytyi\n' if x==y else '')+'Valmis') for x,y in [('kissa','kissa'),('koira','kissa'),('punainen','punainen'),('sininen','vihreä')]],
        input='$word\n',
    )

    section(2, 1, "ohjelmoinnin-termeja", "Ohjelmoinnin termejä", '''Lause, lauseke ja tietotyyppi

Lause on ohjelman ohje, esimerkiksi nimi = "Aino". Lauseke on jotain, josta voidaan laskea arvo, esimerkiksi 4 + 2 tai 6 > 3. Tietotyyppi kertoo, millaista tietoa arvo on. int on kokonaisluku, float desimaaliluku, str teksti ja bool totuusarvo.

    print(type(8).__name__)
    print(type("8").__name__)

Ensimmäinen tulostaa int, toinen str. Tekstin "8" ja luvun 8 välillä on ero: tekstiä voi yhdistää muihin teksteihin, lukua voi käyttää laskussa. str(8) muuttaa luvun tekstiksi. type kertoo tyypin ja .__name__ antaa tyypin nimen.

Kommentti alkaa #-merkillä ja ohjelma ohittaa sen. Kommentti auttaa muistamaan, miksi koodi on kirjoitettu.''' )
    series(
        'Tunnista tyyppi',
        'Tulosta arvon $value tietotyypin nimi käyttäen type-arvoa ja .__name__-ominaisuutta.',
        'type(arvo).__name__ antaa tyypin lyhyen nimen.',
        'print()',
        'print(type($value).__name__)',
        'call:type attribute:__name__ call:print',
        'value',
        [('8','int'),('2.5','float'),('"8"','str'),('True','bool')],
    )
    series(
        'Luvusta teksti',
        'Muuta luku $n tekstiksi str-funktiolla ja tulosta teksti Pisteet: $n käyttämällä +-merkkiä.',
        'str(luku) muuttaa luvun merkkijonoksi.',
        'pisteet = $n\nprint()',
        'pisteet = $n\nprint("Pisteet: " + str(pisteet))',
        'call:str operator:Add call:print',
        'n',
        [(n,f'Pisteet: {n}') for n in [4,12,25,100]],
    )
    series(
        'Totuusarvo',
        'Tulosta totuusarvo lausekkeelle $a > $b käyttäen >-merkkiä.',
        'print voi tulostaa vertailun tuloksen.',
        'print()',
        'print($a > $b)',
        'operator:Gt call:print',
        'a b',
        [(x,y,x>y) for x,y in [(2,3),(5,2),(4,4)]],
    )

    section(2, 2, "else-elif", "Lisää ehtolauseita", '''Valitse useasta vaihtoehdosta

if suorittaa sisennetyn osan, jos ehto on tosi. else tarkoittaa muuten. Ohjelma valitsee näistä kaksihaaroisessa ehdossa yhden.

    ika = 9
    if ika >= 10:
        print("Iso")
    else:
        print("Pieni")

Tulos on Pieni. elif tarkoittaa muuten jos. Sen avulla vaihtoehtoja voi olla useampia. Kone kokeilee ehtoja ylhäältä alaspäin ja valitsee ensimmäisen toden.

    if luku > 0:
        print("Plus")
    elif luku < 0:
        print("Miinus")
    else:
        print("Nolla")

Muista, että else ei tarvitse ehtoa, mutta rivin lopussa on kaksoispiste. Sisennä jokainen siihen kuuluva komento.''')
    series(
        'Kaksi vaihtoehtoa',
        'Lue luku. Jos se on vähintään $limit, tulosta Suuri, muuten Pieni käyttäen if ja else. Syöte: $n.',
        'Käytä >= ja else: ilman ehtoa.',
        'luku = int(input())\nif :\n    pass\nelse:\n    pass',
        'luku = int(input())\nif luku >= $limit:\n    print("Suuri")\nelse:\n    print("Pieni")',
        'node:If else operator:GtE call:input call:print',
        'n limit',
        [(n,l,'Suuri' if n>=l else 'Pieni') for n,l in [(5,5),(3,5),(8,5),(10,10),(2,10),(12,10)]],
        input='$n\n',
    )
    series(
        'Luvun merkki',
        'Lue kokonaisluku ja tulosta Plus, Miinus tai Nolla sen merkin mukaan. Käytä if, elif ja else. Syöte: $n.',
        'Vertaa lukua nollaan kahdella ehdolla.',
        'luku = int(input())\nif :\n    pass\nelif :\n    pass\nelse:\n    pass',
        'luku = int(input())\nif luku > 0:\n    print("Plus")\nelif luku < 0:\n    print("Miinus")\nelse:\n    print("Nolla")',
        'node:If else operator:Gt operator:Lt call:input call:print',
        'n',
        [(n,'Plus' if n>0 else 'Miinus' if n<0 else 'Nolla') for n in [5,0,-3,12,-10]],
        input='$n\n',
    )
    series(
        'Parillinen vai pariton',
        'Lue luku. Käytä %-merkkiä ja if/else-rakennetta tulostaaksesi Parillinen, jos jakojäännös kahdella on 0, muuten Pariton. Syöte: $n.',
        'Parillisesta luvusta saa pareja ilman ylijäämää.',
        'luku = int(input())\nif :\n    pass\nelse:\n    pass',
        'luku = int(input())\nif luku % 2 == 0:\n    print("Parillinen")\nelse:\n    print("Pariton")',
        'node:If else operator:Mod operator:Eq call:input call:print',
        'n',
        [(n,'Parillinen' if n%2==0 else 'Pariton') for n in [6,7,0,13]],
        input='$n\n',
    )

    section(2, 3, "ehtojen-yhdistaminen", "Ehtojen yhdistäminen", '''Ja, tai ja ei

and tarkoittaa, että molempien ehtojen on oltava tosia. or hyväksyy tilanteen, jos ainakin toinen ehto on tosi. not kääntää totuusarvon päinvastaiseksi.

    ika = 9
    if ika >= 7 and ika <= 12:
        print("Sopii")

Jos ikä on 9, molemmat ehdot ovat tosia. Jos ikä on 13, toinen ehto on epätosi. Kuvittele ovella kaksi sääntöä: and vaatii molemmat, or vain yhden.

    vari = "sininen"
    if vari == "punainen" or vari == "sininen":
        print("Hyvä")

Sulut auttavat yhdistämään ehtoja. not (luku == 3) on tosi kaikille luvuille paitsi kolmelle. Pythonissa voi myös kirjoittaa ketjuvertailun 7 <= ika <= 12.''')
    series(
        'Välillä',
        'Lue luku. Jos se on väliltä $lo–$hi rajat mukaan lukien, tulosta Sisällä, muuten Ulkona. Käytä and-sanaa sekä >= ja <=. Syöte: $n.',
        'Molempien vertailujen on oltava tosia.',
        'luku = int(input())\nif :\n    pass\nelse:\n    pass',
        'luku = int(input())\nif luku >= $lo and luku <= $hi:\n    print("Sisällä")\nelse:\n    print("Ulkona")',
        'node:If else operator:And operator:GtE operator:LtE call:input call:print',
        'n lo hi',
        [(n,l,h,'Sisällä' if l<=n<=h else 'Ulkona') for n,l,h in [(5,3,7),(3,3,7),(8,3,7),(1,3,7),(10,10,20),(20,10,20),(21,10,20)]],
        input='$n\n',
    )
    series(
        'Jompikumpi sana',
        'Lue sana. Tulosta Sopii, jos sana on $a tai $b, muuten Ei sovi. Käytä or-sanaa. Syöte: $word.',
        'Kirjoita molemmat vertailut kokonaisina.',
        'sana = input()\nif :\n    pass\nelse:\n    pass',
        'sana = input()\nif sana == "$a" or sana == "$b":\n    print("Sopii")\nelse:\n    print("Ei sovi")',
        'node:If else operator:Or operator:Eq call:input call:print',
        'word a b',
        [(w,a,b,'Sopii' if w in [a,b] else 'Ei sovi') for w,a,b in [('kissa','kissa','koira'),('koira','kissa','koira'),('lintu','kissa','koira'),('sininen','sininen','punainen'),('vihreä','sininen','punainen'),('punainen','sininen','punainen')]],
        input='$word\n',
    )
    series(
        'Käänteinen ehto',
        'Lue sana. Jos se ei ole $word, tulosta Jatka, muuten Lopeta. Käytä not-sanaa ja ==-vertailua. Syöte: $n.',
        'not kääntää vertailun tuloksen.',
        'sana = input()\nif :\n    pass\nelse:\n    pass',
        'sana = input()\nif not (sana == "$word"):\n    print("Jatka")\nelse:\n    print("Lopeta")',
        'node:If else operator:Not operator:Eq call:input call:print',
        'n word',
        [(x,y,'Jatka' if x!=y else 'Lopeta') for x,y in [('kyllä','ei'),('ei','ei'),('stop','stop'),('mennään','stop'),('a','b'),('b','b')]],
        input='$n\n',
    )

    section(2, 4, "yksinkertainen-silmukka", "Yksinkertainen silmukka", '''Toista samaa ohjetta

Silmukka on kuin ohje toista, kunnes tulee aika lopettaa. while tarkoittaa niin kauan kuin. Ehto tarkistetaan ennen jokaista kierrosta. Silmukkaan kuuluva koodi sisennetään.

    luku = 1
    while luku <= 3:
        print(luku)
        luku = luku + 1

Tuloste on 1, 2 ja 3 omilla riveillään. luku kasvaa joka kierroksella, joten lopulta ehto ei enää toteudu. Jos unohdat kasvattaa lukua, silmukka voi jatkua loputtomasti.

while True tarkoittaa jatkuvaa silmukkaa. break lopettaa silmukan heti.

    while True:
        sana = input()
        if sana == "seis":
            break
        print(sana)

Syötteet hei ja seis tulostavat hei. Koodipaja lopettaa liian pitkään jatkuvan ohjelman automaattisesti.''')
    series(
        'Laske ylöspäin',
        'Tulosta luvut $a–$b omille riveilleen while-silmukalla. Kasvata laskuria yhdellä joka kierroksella.',
        'Aloita laskuri luvusta $a ja tarkista <= $b.',
        'luku = $a\nwhile :\n    pass',
        'luku = $a\nwhile luku <= $b:\n    print(luku)\n    luku = luku + 1',
        'node:While operator:LtE operator:Add call:print',
        'a b',
        [(x,y,'\n'.join(map(str,range(x,y+1)))) for x,y in [(1,3),(2,5),(4,7),(0,4),(5,8),(10,13)]],
    )
    series(
        'Laske alaspäin',
        'Tulosta luvut $a:sta $b:een vähenevässä järjestyksessä while-silmukalla.',
        'Vähennä laskuria yhdellä jokaisella kierroksella.',
        'luku = $a\nwhile :\n    pass',
        'luku = $a\nwhile luku >= $b:\n    print(luku)\n    luku = luku - 1',
        'node:While operator:GtE operator:Sub call:print',
        'a b',
        [(x,y,'\n'.join(map(str,range(x,y-1,-1)))) for x,y in [(5,1),(4,0),(7,4),(10,7),(3,1),(12,9)]],
    )
    series(
        'Toista sana',
        'Tulosta sana $word täsmälleen $n kertaa omille riveilleen while-silmukalla. Käytä laskuria.',
        'Laskuri voi alkaa nollasta ja kasvaa yhdellä, kunnes se on $n.',
        'kerta = 0\nwhile :\n    pass',
        'kerta = 0\nwhile kerta < $n:\n    print("$word")\n    kerta = kerta + 1',
        'node:While operator:Lt operator:Add call:print',
        'word n',
        [(w,n,'\n'.join([w]*n)) for w,n in [('Hei',3),('Pallo',4),('Moi',2),('Kissa',5),('Hip',3),('Jee',4)]],
    )
    series(
        'Lopetusmerkki',
        'Lue rivejä while True -silmukassa. Tulosta jokainen sana, kunnes sana on seis. Lopeta break-komennolla. Syötteet: $a, $b, seis.',
        'Tarkista lopetussana ennen tulostamista.',
        'while True:\n    sana = input()\n    if :\n        pass\n    print(sana)',
        'while True:\n    sana = input()\n    if sana == "seis":\n        break\n    print(sana)',
        'node:While node:If node:Break operator:Eq call:input call:print',
        'a b',
        [(x,y,f'{x}\n{y}') for x,y in [('A','B'),('kala','lintu'),('kuu','tähti'),('hei','moi'),('pallo','naru'),('yksi','kaksi')]],
        input='$a\n$b\nseis\n',
    )

    section(3, 1, "ehdot-silmukoissa", "Ehdot silmukoissa", '''Laskuri, summa ja ehdot

Silmukka voi kerätä tietoa kierros kerrallaan. Aloita summa nollasta ja lisää jokainen uusi luku siihen. Laskuri kertoo, kuinka monta kierrosta on tehty.

    luku = 1
    summa = 0
    while luku <= 3:
        summa = summa + luku
        luku = luku + 1
    print(summa)

Tulos on 6, koska 1 + 2 + 3 on 6. print on silmukan ulkopuolella, joten vastaus näytetään kerran. += on lyhyempi tapa lisätä muuttujaan: summa += luku tarkoittaa samaa kuin summa = summa + luku.

Jos silmukassa on if-ehto, sen sisennys on silmukan sisällä. Voit esimerkiksi tulostaa ainoastaan parilliset luvut tarkistamalla luku % 2 == 0. Jakojäännös kertoo, jääkö yhdeltä ilman paria.''')
    series(
        'Kerää summa',
        'Laske kokonaislukujen 1–$n summa while-silmukalla ja tulosta summa vasta lopuksi.',
        'Aloita summa nollasta ja laskuri yhdestä.',
        'luku = 1\nsumma = 0\nwhile :\n    pass\nprint(summa)',
        'luku = 1\nsumma = 0\nwhile luku <= $n:\n    summa = summa + luku\n    luku = luku + 1\nprint(summa)',
        'node:While operator:Add call:print',
        'n',
        [(n,sum(range(1,n+1))) for n in [3,4,5,6,7,8,10]],
    )
    series(
        'Vain parilliset',
        'Tulosta parilliset luvut 1–$n while-silmukalla ja if-ehdolla. Käytä jakojäännöstä %.',
        'Parillisella luvulla luku % 2 == 0.',
        'luku = 1\nwhile :\n    if :\n        pass\n    luku = luku + 1',
        'luku = 1\nwhile luku <= $n:\n    if luku % 2 == 0:\n        print(luku)\n    luku = luku + 1',
        'node:While node:If operator:Mod operator:Eq call:print',
        'n',
        [(n,'\n'.join(map(str,range(2,n+1,2)))) for n in [4,5,6,7,8,9,10]],
    )
    series(
        'Laske syötteet',
        'Lue lukuja while True -silmukassa, kunnes syöte on 0. Laske muiden lukujen summa ja tulosta se lopuksi. Syötteet: $a, $b, 0.',
        'Nolla on lopetusmerkki. Käytä break ennen lisäämistä.',
        'summa = 0\nwhile True:\n    luku = int(input())\n    if :\n        pass\n    summa = summa + luku\nprint(summa)',
        'summa = 0\nwhile True:\n    luku = int(input())\n    if luku == 0:\n        break\n    summa = summa + luku\nprint(summa)',
        'node:While node:If node:Break operator:Add call:input call:int call:print',
        'a b',
        [(x,y,x+y) for x,y in [(2,3),(5,7),(8,2),(3,-1),(10,4),(4,4),(9,1)]],
        input='$a\n$b\n0\n',
    )

    section(3, 2, "merkkijonojen-kasittely", "Merkkijonojen käsittely", '''Teksti koostuu merkeistä

Merkkijono on tekstiä. len(sana) laskee kirjaimet, välit ja muut merkit. Indeksi tarkoittaa merkin paikkaa. Pythonissa ensimmäinen paikka on 0, ei 1. sana[0] antaa ensimmäisen merkin, sana[1] toisen. -1 tarkoittaa viimeistä merkkiä.

    sana = "kala"
    print(len(sana))
    print(sana[0])
    print(sana[-1])

Tulokset ovat 4, k ja a. Viipale sana[1:3] ottaa merkit paikoista 1 ja 2. Loppuraja 3 ei kuulu mukaan. Sana[:2] antaa kaksi ensimmäistä ja sana[-2:] kaksi viimeistä. in tarkistaa, löytyykö osa tekstistä. Tekstiä voi toistaa kertomalla: "ha" * 3 tuottaa hahaha.

    sana = "pallo"
    i = 0
    while i < len(sana):
        print(sana[i])
        i = i + 1

Silmukka käy läpi kaikki kirjaimet. Kun i saavuttaa pituuden, lopetetaan ennen olematonta paikkaa.''')
    words=['kala','omena','pallo','koira','metsä','sade','lumi','aurinko']
    series(
        'Tekstin pituus',
        'Tallenna sana $word muuttujaan ja tulosta sen pituus len-funktiolla.',
        'len(sana) laskee merkit.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(len(sana))',
        'call:len call:print node:Assign',
        'word',
        [(w,len(w)) for w in words],
    )
    series(
        'Ensimmäinen merkki',
        'Tulosta sanan $word ensimmäinen merkki indeksin 0 avulla.',
        'Hakasulut [0] valitsevat ensimmäisen merkin.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(sana[0])',
        'node:Subscript call:print',
        'word',
        [(w,w[0]) for w in words[:7]],
    )
    series(
        'Viimeinen merkki',
        'Tulosta sanan $word viimeinen merkki indeksin -1 avulla.',
        'Negatiivinen indeksi laskee lopusta.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(sana[-1])',
        'node:Subscript operator:USub call:print',
        'word',
        [(w,w[-1]) for w in words[:7]],
    )
    series(
        'Palan leikkaaminen',
        'Tulosta sanan $word merkit paikoista $a alkaen ennen paikkaa $b. Käytä viipaletta [alku:loppu].',
        'Loppurajan merkkiä ei oteta mukaan.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(sana[$a:$b])',
        'node:Slice call:print',
        'word a b',
        [(w,a,b,w[a:b]) for w,a,b in [('omena',1,3),('pallo',0,2),('aurinko',2,5),('koira',1,4),('metsä',0,3),('sade',2,4),('kissa',1,5)]],
    )
    series(
        'Löytyykö kirjain?',
        'Tulosta True tai False sen mukaan, löytyykö kirjain $letter sanasta $word. Käytä in-sanaa.',
        'print("merkki" in sana) näyttää totuusarvon.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint("$letter" in sana)',
        'operator:In call:print',
        'word letter',
        [(w,l,l in w) for w,l in [('omena','m'),('omena','z'),('pallo','l'),('koira','e'),('sade','a'),('metsä','ä'),('lumi','k')]],
    )
    series(
        'Tekstin toisto',
        'Tulosta teksti $word kertaa $n samalla rivillä käyttäen *-merkkiä.',
        'Tekstin kertominen luvulla toistaa tekstin.',
        'print()',
        'print("$word" * $n)',
        'operator:Mult call:print',
        'word n',
        [(w,n,w*n) for w,n in [('ha',3),('*',5),('la',4),('xo',2),('-',6),('hei',2)]],
    )
    series(
        'Kirjain kerrallaan',
        'Tulosta sanan $word jokainen kirjain omalle rivilleen while-silmukalla, indeksillä ja len-funktiolla.',
        'Aloita indeksistä 0 ja kasvata sitä yhdellä.',
        'sana = "$word"\ni = 0\nwhile :\n    pass',
        'sana = "$word"\ni = 0\nwhile i < len(sana):\n    print(sana[i])\n    i = i + 1',
        'node:While node:Subscript call:len call:print',
        'word',
        [(w,'\n'.join(w)) for w in words[:6]],
    )

    section(3, 3, "lisaa-silmukoista", "Lisää silmukoista", '''Silmukka silmukan sisällä

while-silmukka voi tuottaa rivejä, kuvioita tai laskuja. Kertolaskutaulu syntyy, kun laskuri kasvaa ja jokaisella kierroksella lasketaan laskuri kertaa sama luku.

    i = 1
    while i <= 3:
        print(4 * i)
        i = i + 1

Tulos on 4, 8 ja 12. Sisäkkäiset silmukat ovat kuin ruudukko: ulompi käy rivit, sisempi sarakkeet.

    rivi = 0
    while rivi < 2:
        sarake = 0
        while sarake < 3:
            print(rivi, sarake)
            sarake = sarake + 1
        rivi = rivi + 1

Sisäinen laskuri nollataan jokaisen uuden rivin alussa. Rivit ja sarakkeet muodostavat kuusi paria. Jos haluat rakentaa kasvavaa kuviota, voit kertoa tekstiä laskurin arvolla.''')
    series(
        'Kertotaulu',
        'Tulosta luvun $a kertotaulun $n ensimmäistä tulosta omille riveilleen while-silmukalla ja kertomalla laskurilla.',
        'Laskuri alkaa yhdestä.',
        'i = 1\nwhile :\n    pass',
        'i = 1\nwhile i <= $n:\n    print($a * i)\n    i = i + 1',
        'node:While operator:Mult operator:Add call:print',
        'a n',
        [(a,n,'\n'.join(str(a*i) for i in range(1,n+1))) for a,n in [(2,4),(3,3),(4,5),(5,4),(6,3)]],
    )
    series(
        'Kasvava kuvio',
        'Tulosta $n riviä tähtiä. Ensimmäisellä yksi tähti, toisella kaksi ja niin edelleen. Käytä while-silmukkaa ja *-merkkiä.',
        'Kerro merkkijono "*" laskurilla.',
        'i = 1\nwhile :\n    pass',
        'i = 1\nwhile i <= $n:\n    print("*" * i)\n    i = i + 1',
        'node:While operator:Mult call:print',
        'n',
        [(n,'\n'.join('*'*i for i in range(1,n+1))) for n in [3,4,5,6]],
    )
    series(
        'Ruudukon paikat',
        'Tulosta ruudukon $r rivin ja $n sarakkeen kaikki paikat muodossa rivi sarake. Aloita molemmat nollasta ja käytä sisäkkäisiä while-silmukoita.',
        'Aseta sarake nollaksi ulomman silmukan alussa.',
        'rivi = 0\nwhile :\n    sarake = 0\n    while :\n        pass\n    rivi = rivi + 1',
        'rivi = 0\nwhile rivi < $r:\n    sarake = 0\n    while sarake < $n:\n        print(rivi, sarake)\n        sarake = sarake + 1\n    rivi = rivi + 1',
        'node:While call:print',
        'r n',
        [(r,n,'\n'.join(f'{i} {j}' for i in range(r) for j in range(n))) for r,n in [(2,2),(2,3),(3,2),(3,3),(1,4)]],
    )

    section(3, 4, "omat-funktiot", "Omat funktiot", '''Nimeä ohje ja käytä sitä uudelleen

Funktio on nimetty pala ohjelmaa. Määrittely alkaa def-sanalla, sitten tulee nimi ja sulut. Kaksoispisteen jälkeen kirjoitetaan yhdellä sarkaimella (Tab) sisennetty ohje. Funktio ei tee työtään ennen kuin sitä kutsutaan.

    def tervehdi():
        print("Hei!")

    tervehdi()

Tämä tulostaa Hei! kerran. Jos kutsut funktiota kahdesti, tuloste näkyy kahdesti. Parametri on funktion oma muuttuja, jolle kutsuja antaa arvon.

    def terve(nimi):
        print("Hei " + nimi)

    terve("Aino")

Tulos on Hei Aino. nimi saa arvon Aino kutsusta. Useat parametrit erotetaan pilkuilla. Funktio voi esimerkiksi tulostaa kahden saamansa luvun summan. Myöhemmin opit palauttamaan tuloksen return-sanalla.''')
    series(
        'Oma komento',
        'Määrittele funktio viesti, joka tulostaa $word. Kutsu funktiota kerran.',
        'Kirjoita def viesti(): ja sisennä print-rivi.',
        'def viesti():\n    pass\n\nviesti()',
        'def viesti():\n    print("$word")\n\nviesti()',
        'function:viesti call:viesti call:print',
        'word',
        [(w,w) for w in ['Hei!','Aloitetaan','Valmis','Hip hei','Hyvä!']],
    )
    series(
        'Kutsu uudelleen',
        'Määrittele funktio merkki, joka tulostaa $word. Kutsu funktiota kahdesti.',
        'Kutsu on ilman def-sanaa ja sen perässä on sulut.',
        'def merkki():\n    pass\n\n',
        'def merkki():\n    print("$word")\nmerkki()\nmerkki()',
        'function:merkki call:merkki call:print',
        'word',
        [(w,f'{w}\n{w}') for w in ['*','Moi','!','Jee','Pallo']],
    )
    series(
        'Parametri',
        'Kirjoita funktio terve, joka ottaa nimen ja tulostaa Moi sekä nimen. Kutsu funktiota nimellä $name.',
        'Nimi kirjoitetaan funktion parametriksi ja kutsussa lainausmerkkeihin.',
        'def terve(nimi):\n    pass\n\nterve("")',
        'def terve(nimi):\n    print("Moi " + nimi)\n\nterve("$name")',
        'function:terve call:terve operator:Add call:print',
        'name',
        [(n,'Moi '+n) for n in ['Aada','Eeli','Lumi','Miro','Sofia']],
    )
    series(
        'Kaksi parametria',
        'Määrittele funktio summa, joka ottaa kaksi lukua ja tulostaa niiden summan. Kutsu sitä luvuilla $a ja $b.',
        'def summa(a, b): ottaa kaksi arvoa.',
        'def summa(a, b):\n    pass\n\nsumma()',
        'def summa(a,b):\n    print(a+b)\nsumma($a,$b)',
        'function:summa call:summa operator:Add call:print',
        'a b',
        [(x,y,x+y) for x,y in [(2,5),(4,3),(7,1),(6,8),(9,10),(3,12)]],
    )
