# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Parts 8–12: objects, advanced collections and functional tools."""


def populate(c):
    section, series = c.section, c.series
    section(8,1,'oliot-ja-metodit','Oliot ja metodit','''Tieto ja siihen liittyvät toiminnot

Olio on yksittäinen asia ohjelmassa. Esimerkiksi merkkijono "kissa" on str-olio ja [1, 2] on listaolio. Metodi on olioon liittyvä toiminto, jota kutsutaan pisteen kautta.

    sana = "kissa"
    print(sana.upper())
    print(sana)

Tulokset ovat KISSA ja kissa. Merkkijono ei muuttunut. Listan append taas muuttaa listaa. Olion tyyppi kertoo, mitä metodeja sillä on. attribuutti on olioon kuuluva tieto, metodi siihen liittyvä toiminto.''')
    series(
        'Merkkijonon metodi',
        'Muuta sana $word pieniksi kirjaimiksi lower-metodilla ja tulosta tulos.',
        'sana.lower() palauttaa uuden tekstin.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(sana.lower())',
        'method:lower call:print',
        'word',
        [(w,w.lower()) for w in ['KISSA','PYTHON','LUMI','METSÄ']],
    )
    series(
        'Listan metodi',
        'Luo lista $items. Lisää $n append-metodilla ja tulosta muuttunut lista.',
        'append liittyy listaolioon pisteen kautta.',
        'luvut = $items\n\nprint(luvut)',
        'luvut = $items\nluvut.append($n)\nprint(luvut)',
        'node:List method:append call:print',
        'items n',
        [(x,n,x+[n]) for x,n in [([1,3],5),([5,6],7),([8],9),([10,20],30)]],
    )
    section(8,2,'luokat-ja-oliot','Luokat ja oliot','''Luokka on ohje olioiden luomiseen

Luokka kuvaa, millaisia tietoja ja toimintoja sen oliolla on. Ajattele piparkakkumuottia: yhdellä muotilla voi tehdä monta eri piparia. Luokka on muotti ja olio sen avulla tehty yksittäinen asia. class aloittaa luokan määrittelyn. __init__ luo olion alkuarvot. self tarkoittaa juuri tätä oliota.

    class Kissa:
        def __init__(self, nimi):
            self.nimi = nimi

    kissa = Kissa("Misu")
    print(kissa.nimi)

Tuloste on Misu. Toinen Kissa("Nasu") luo erillisen olion omalla nimellään. Attribuuttia käytetään pisteellä, kuten kissa.nimi.''')
    series(
        'Oma olio',
        'Määrittele luokka Kissa, jonka __init__ tallentaa nimen attribuuttiin nimi. Luo kissa nimellä $name ja tulosta sen nimi.',
        'self.nimi = nimi tallentaa nimen juuri tähän olioon.',
        'class Kissa:\n    def __init__(self, nimi):\n        pass\n\nkissa = Kissa("$name")\nprint()',
        'class Kissa:\n    def __init__(self, nimi):\n        self.nimi = nimi\nkissa = Kissa("$name")\nprint(kissa.nimi)',
        'class:Kissa function:__init__ attribute:nimi call:Kissa call:print',
        'name',
        [(w,w) for w in ['Misu','Nasu','Lumi','Tähti']],
    )
    series(
        'Kaksi oliota',
        'Määrittele luokka Koira, jonka __init__ tallentaa nimen. Luo koirat $a ja $b ja tulosta niiden nimet omille riveilleen.',
        'Kaksi Koira-kutsua luo kaksi erillistä oliota.',
        'class Koira:\n    def __init__(self,nimi):\n        pass\n\na = Koira("$a")\nb = Koira("$b")\nprint()\nprint()',
        'class Koira:\n    def __init__(self,nimi):\n        self.nimi = nimi\na = Koira("$a")\nb = Koira("$b")\nprint(a.nimi)\nprint(b.nimi)',
        'class:Koira function:__init__ call:Koira attribute:nimi call:print',
        'a b',
        [(a,b,f'{a}\n{b}') for a,b in [('Roki','Rex'),('Luna','Nelli'),('Hilla','Tassu'),('Leo','Muru')]],
    )
    section(8,3,'omat-luokat','Omat luokat','''Useita attribuutteja

Luokka voi säilyttää useita saman asian tietoja yhdessä. __init__ saa self-parametrin lisäksi esimerkiksi nimen ja iän. Tallennamme ne olion attribuutteihin self.nimi ja self.ika.

    class Henkilo:
        def __init__(self, nimi, ika):
            self.nimi = nimi
            self.ika = ika

    lapsi = Henkilo("Aino", 9)
    print(lapsi.nimi, lapsi.ika)

Tulos on Aino 9. Attribuutin voi muuttaa myöhemmin: lapsi.ika = 10. Jos luokan __init__ tarvitsee kaksi arvoa, luomiskutsussa annetaan kaksi arvoa; Python antaa selfin itse.''')
    series(
        'Nimi ja ikä',
        'Määrittele luokka Henkilo, joka tallentaa nimen ja iän attribuutteihin nimi ja ika. Luo henkilö $name, $age ja tulosta tiedot samalla rivillä.',
        'Kaksi self-attribuuttia tallennetaan __init__-metodissa.',
        'class Henkilo:\n    def __init__(self,nimi,ika):\n        pass\n\nh = Henkilo("$name",$age)\nprint()',
        'class Henkilo:\n    def __init__(self,nimi,ika):\n        self.nimi = nimi\n        self.ika = ika\nh = Henkilo("$name",$age)\nprint(h.nimi,h.ika)',
        'class:Henkilo function:__init__ call:Henkilo attribute:nimi attribute:ika call:print',
        'name age',
        [(n,a,f'{n} {a}') for n,a in [('Aino',9),('Eeli',8),('Mila',10),('Lumi',7),('Olli',12)]],
    )
    series(
        'Pisteen paikka',
        'Määrittele luokka Piste, jonka __init__ tallentaa x- ja y-koordinaatit. Luo piste ($x, $y) ja tulosta koordinaattien summa.',
        'self.x ja self.y kuuluvat samaan olioon.',
        'class Piste:\n    def __init__(self,x,y):\n        pass\n\np = Piste($x,$y)\nprint()',
        'class Piste:\n    def __init__(self,x,y):\n        self.x = x\n        self.y = y\np = Piste($x,$y)\nprint(p.x + p.y)',
        'class:Piste function:__init__ attribute:x attribute:y call:Piste operator:Add call:print',
        'x y',
        [(x,y,x+y) for x,y in [(2,3),(4,7),(0,5),(8,1),(10,12)]],
    )
    series(
        'Muuta attribuuttia',
        'Määrittele luokka Pelaaja, joka tallentaa pisteet. Luo pelaaja pisteillä $a, muuta pisteiksi $b ja tulosta uusi arvo.',
        'p.pisteet = uusi arvo vaihtaa olion tiedon.',
        'class Pelaaja:\n    def __init__(self,pisteet):\n        pass\np = Pelaaja($a)\n\nprint()',
        'class Pelaaja:\n    def __init__(self,pisteet):\n        self.pisteet = pisteet\np = Pelaaja($a)\np.pisteet = $b\nprint(p.pisteet)',
        'class:Pelaaja call:Pelaaja attribute:pisteet call:print',
        'a b',
        [(x,y,y) for x,y in [(2,5),(10,15),(0,8),(4,12)]],
    )
    section(8,4,'metodit-omissa-luokissa','Metodit omissa luokissa','''Olion oma toiminto

Metodi kirjoitetaan luokan sisään def-sanalla. Sen ensimmäinen parametri on self, joten metodi pääsee käsiksi juuri sen olion tietoihin.

    class Laskuri:
        def __init__(self):
            self.arvo = 0
        def lisaa(self):
            self.arvo += 1
    laskuri = Laskuri()
    laskuri.lisaa()
    print(laskuri.arvo)

Tulos on 1. Kutsussa ei anneta selfiä itse. Metodi voi myös ottaa muita parametreja ja palauttaa laskun return-sanalla. Esimerkiksi suorakulmion pinta-ala on leveys * korkeus: se kertoo, kuinka monta yksikköruutua alueelle mahtuu.''')
    series(
        'Kasvata laskuria',
        'Tee luokka Laskuri. Sen arvo alkaa luvusta $a. Metodi lisaa kasvattaa arvoa luvulla $b. Kutsu metodia ja tulosta arvo.',
        'self.arvo += määrä päivittää olion omaa tietoa.',
        'class Laskuri:\n    def __init__(self):\n        self.arvo = $a\n    def lisaa(self):\n        pass\nl = Laskuri()\nl.lisaa()\nprint(l.arvo)',
        'class Laskuri:\n    def __init__(self):\n        self.arvo = $a\n    def lisaa(self):\n        self.arvo += $b\nl = Laskuri()\nl.lisaa()\nprint(l.arvo)',
        'class:Laskuri function:lisaa method:lisaa operator:Add attribute:arvo call:print',
        'a b',
        [(x,y,x+y) for x,y in [(0,1),(3,2),(5,4),(10,7),(2,8)]],
    )
    series(
        'Suorakulmion pinta-ala',
        'Tee luokka Suorakulmio, joka tallentaa leveyden ja korkeuden. Metodi ala palauttaa niiden tulon. Luo olio mitoilla $w ja $h ja tulosta pinta-ala.',
        'Pinta-ala = leveys kertaa korkeus. Metodi käyttää self-attribuutteja.',
        'class Suorakulmio:\n    def __init__(self,leveys,korkeus):\n        self.leveys = leveys\n        self.korkeus = korkeus\n    def ala(self):\n        pass\ns = Suorakulmio($w,$h)\nprint()',
        'class Suorakulmio:\n    def __init__(self,leveys,korkeus):\n        self.leveys = leveys\n        self.korkeus = korkeus\n    def ala(self):\n        return self.leveys * self.korkeus\ns = Suorakulmio($w,$h)\nprint(s.ala())',
        'class:Suorakulmio function:ala method:ala operator:Mult return call:print',
        'w h',
        [(w,h,w*h) for w,h in [(2,3),(4,5),(6,2),(3,7),(8,4)]],
    )
    section(8,5,'lisaa-esimerkkeja','Lisää olioesimerkkejä','''Mallinna tuttu asia

Luokkaan voi kerätä siihen liittyvät tiedot ja toiminnot. Pussi voi muistaa tavaroidensa määrän, pelaaja pisteensä ja kirja nimensä. __str__ palauttaa olion tekstiesityksen, jota print käyttää automaattisesti.

    class Kirja:
        def __init__(self,nimi):
            self.nimi = nimi
        def __str__(self):
            return self.nimi
    print(Kirja("Tarina"))

Tulos on Tarina. Tärkeintä on, että olion oma tieto muuttuu vain, kun sen tietoja käsitellään. Voit luoda useita olioita samasta luokasta ja kutsua niiden metodeja erikseen.''')
    series(
        'Olion tekstiesitys',
        'Tee luokka Kirja, joka tallentaa nimen. Määrittele __str__ palauttamaan nimi. Luo kirja $name ja tulosta olio printillä.',
        '__str__ palauttaa tekstin, print tulostaa sen.',
        'class Kirja:\n    def __init__(self,nimi):\n        self.nimi = nimi\n    def __str__(self):\n        pass\nprint(Kirja("$name"))',
        'class Kirja:\n    def __init__(self,nimi):\n        self.nimi = nimi\n    def __str__(self):\n        return self.nimi\nprint(Kirja("$name"))',
        'class:Kirja function:__str__ return call:Kirja call:print',
        'name',
        [(w,w) for w in ['Metsä','Seikkailu','Tähti','Aarre','Satu']],
    )
    series(
        'Olion määrä',
        'Tee luokka Pussi, jolla on maara-attribuutti. Metodi ota vähentää siitä yhden. Aloita määrästä $n, kutsu ota ja tulosta määrä.',
        'self.maara -= 1 vähentää yhden juuri tästä pussista.',
        'class Pussi:\n    def __init__(self,maara):\n        self.maara = maara\n    def ota(self):\n        pass\np = Pussi($n)\np.ota()\nprint(p.maara)',
        'class Pussi:\n    def __init__(self,maara):\n        self.maara = maara\n    def ota(self):\n        self.maara -= 1\np = Pussi($n)\np.ota()\nprint(p.maara)',
        'class:Pussi function:ota method:ota operator:Sub call:print',
        'n',
        [(n,n-1) for n in [3,5,8,12,1]],
    )

    section(9,1,'oliot-ja-viitteet','Oliot ja viittaukset','''Olion nimi ja viittaus

Kun sijoitat b = a ja a on olio, molemmat nimet viittaavat samaan olioon. Jos muutat olion tietoa b:n kautta, a näkee saman muutoksen. Erillinen luokan kutsu luo uuden olion.

    a = Piste(3, 5)
    b = a
    b.x = 9
    print(a.x)

Tulos olisi 9, jos Piste tallentaa x:n. is kertoo, ovatko kyseessä sama olio. Lista voi sisältää olioita aivan kuten lukuja. Listan läpi voi kulkea for-silmukalla ja tulostaa kunkin olion attribuutin.''')
    series(
        'Samaan olioon viitataan',
        'Tee luokka Piste, jolla on x-attribuutti. Luo a arvolla $a, aseta b = a, muuta b.x arvoksi $b ja tulosta a.x.',
        'b = a ei luo uutta oliota.',
        'class Piste:\n    def __init__(self,x):\n        self.x = x\na = Piste($a)\nb = \n\nprint(a.x)',
        'class Piste:\n    def __init__(self,x):\n        self.x = x\na = Piste($a)\nb = a\nb.x = $b\nprint(a.x)',
        'class:Piste call:Piste attribute:x node:Assign call:print',
        'a b',
        [(a,b,b) for a,b in [(2,8),(4,9),(6,1),(0,7),(10,15)]],
    )
    series(
        'Ovatko sama olio?',
        'Luo lista a = $items sekä b, joka viittaa samaan listaan. Tulosta a is b käyttäen is-vertailua.',
        'is vertaa viittauksia, ei vain sisältöä.',
        'a = $items\nb = \nprint()',
        'a = $items\nb = a\nprint(a is b)',
        'node:List operator:Is call:print',
        'items',
        [(x,True) for x in [[1,2],[5],[8,9],[3,4,5]]],
    )
    series(
        'Lista olioita',
        'Tee luokka Pelaaja, jolla on nimi. Luo listaan pelaajat $a ja $b. Tulosta molempien nimet for-silmukalla.',
        'Listan jokainen alkio on Pelaaja-olio.',
        'class Pelaaja:\n    def __init__(self,nimi):\n        self.nimi = nimi\npelaajat = [Pelaaja("$a"), Pelaaja("$b")]\nfor p in pelaajat:\n    pass',
        'class Pelaaja:\n    def __init__(self,nimi):\n        self.nimi = nimi\npelaajat = [Pelaaja("$a"), Pelaaja("$b")]\nfor p in pelaajat:\n    print(p.nimi)',
        'class:Pelaaja call:Pelaaja node:List for attribute:nimi call:print',
        'a b',
        [(x,y,f'{x}\n{y}') for x,y in [('Aino','Eeli'),('Mila','Olli'),('Lumi','Miro'),('A','B')]],
    )
    section(9,2,'oliot-attribuuttina','Oliot attribuuttina','''Asia toisen asian sisällä

Olion attribuutti voi olla toinen olio tai lista olioita. Esimerkiksi kirjan tekijä voi olla Henkilo-olio. Jos kirjalla on attribuutti tekija, ja tekijällä attribuutti nimi, kirja.tekija.nimi antaa tekijän nimen.

    class Henkilo:
        def __init__(self,nimi):
            self.nimi = nimi
    class Kirja:
        def __init__(self,tekija):
            self.tekija = tekija

Tämä malli mahdollistaa monen kirjan liittämisen samaan tekijään. Jokaiselle uudelle korioliolle on hyvä luoda oma tyhjä lista __init__-metodissa, jotta korien tavarat eivät sekoitu.''')
    series(
        'Olio olion sisällä',
        'Tee Henkilo-luokka, jossa on nimi, ja Kirja-luokka, jossa on tekija-olio. Luo kirja tekijällä $name ja tulosta kirja.tekija.nimi.',
        'Kirja saa Henkilo-olion parametrina.',
        'class Henkilo:\n    def __init__(self,nimi):\n        self.nimi = nimi\nclass Kirja:\n    def __init__(self,tekija):\n        pass\nk = Kirja(Henkilo("$name"))\nprint()',
        'class Henkilo:\n    def __init__(self,nimi):\n        self.nimi = nimi\nclass Kirja:\n    def __init__(self,tekija):\n        self.tekija = tekija\nk = Kirja(Henkilo("$name"))\nprint(k.tekija.nimi)',
        'class:Henkilo class:Kirja attribute:tekija attribute:nimi call:Kirja call:print',
        'name',
        [(w,w) for w in ['Aino','Eeli','Mila','Olli']],
    )
    series(
        'Oma tavaralista',
        'Tee Kori-luokka, jonka __init__ luo tyhjän tavarat-listan. Metodi lisaa lisää tavaran. Lisää tavarat $a ja $b ja tulosta lista.',
        'self.tavarat = [] luo uuden listan jokaiselle korille.',
        'class Kori:\n    def __init__(self):\n        pass\n    def lisaa(self,tavara):\n        pass\nk = Kori()\nk.lisaa("$a")\nk.lisaa("$b")\nprint(k.tavarat)',
        'class Kori:\n    def __init__(self):\n        self.tavarat = []\n    def lisaa(self,tavara):\n        self.tavarat.append(tavara)\nk = Kori()\nk.lisaa("$a")\nk.lisaa("$b")\nprint(k.tavarat)',
        'class:Kori node:List method:append method:lisaa call:print',
        'a b',
        [(a,b,[a,b]) for a,b in [('omena','luumu'),('pallo','naru'),('kirja','kynä'),('kivi','simpukka'),('a','b')]],
    )
    section(9,3,'kapselointi','Kapselointi','''Suojaa olion sisäiset tiedot

Kapselointi tarkoittaa sitä, että olion tietoja käsitellään sen omien metodien kautta. Kahdella alaviivalla alkava attribuutti, kuten self.__saldo, kertoo että tietoa käsitellään luokan sisällä. Metodi voi tarkistaa arvon ennen muuttamista.

    class Tilanne:
        def __init__(self):
            self.__pisteet = 0
        def pisteet(self):
            return self.__pisteet

Kutsu olio.pisteet() saadaksesi arvon. Luokan oma metodi voi esimerkiksi kieltäytyä negatiivisesta lisäyksestä. Tämä pitää tiedon järkevänä. Kahden alaviivan kirjoitustapa on Pythonin nimien käsittelyn sääntö, ei tietoturvalukko.''')
    series(
        'Suojattu pistemäärä',
        'Tee luokka Peli, joka tallentaa $n sisäiseen __pisteet-attribuuttiin. Metodi pisteet palauttaa arvon. Tulosta metodin tulos.',
        'self.__pisteet on luokan sisäinen attribuutti.',
        'class Peli:\n    def __init__(self):\n        pass\n    def pisteet(self):\n        pass\np = Peli()\nprint()',
        'class Peli:\n    def __init__(self):\n        self.__pisteet = $n\n    def pisteet(self):\n        return self.__pisteet\np = Peli()\nprint(p.pisteet())',
        'class:Peli attribute:__pisteet function:pisteet method:pisteet return call:print',
        'n',
        [(n,n) for n in [0,5,12,20]],
    )
    series(
        'Tarkista lisäys',
        'Tee luokka Peli, jossa __pisteet alkaa nollasta. Metodi lisaa lisää vain positiivisen määrän. Kutsu lisaa($n), tulosta pisteet-metodin avulla.',
        'if maara > 0 suojaa pistemäärää.',
        'class Peli:\n    def __init__(self):\n        self.__pisteet = 0\n    def lisaa(self,maara):\n        pass\n    def pisteet(self):\n        return self.__pisteet\np = Peli()\np.lisaa($n)\nprint(p.pisteet())',
        'class Peli:\n    def __init__(self):\n        self.__pisteet = 0\n    def lisaa(self,maara):\n        if maara > 0:\n            self.__pisteet += maara\n    def pisteet(self):\n        return self.__pisteet\np = Peli()\np.lisaa($n)\nprint(p.pisteet())',
        'class:Peli attribute:__pisteet node:If operator:Gt operator:Add method:lisaa method:pisteet call:print',
        'n',
        [(n,max(0,n)) for n in [5,-3,0,12,7]],
    )
    section(9,4,'metodien-nakyvyys','Metodien näkyvyys','''Sisäinen apumetodi

Kahdella alaviivalla alkava metodi on tarkoitettu luokan sisäiseen käyttöön. Sen avulla pitkä toiminto voidaan jakaa pienempiin osiin. Julkinen metodi voi kutsua sisäistä self.__apu()-metodia.

    class Kone:
        def __apu(self,luku):
            return luku * 2
        def tulos(self,luku):
            return self.__apu(luku)

Kutsuja käyttää Kone().tulos(3), joka palauttaa 6. Sisäinen apumetodi helpottaa luokan koodin lukemista.''')
    series(
        'Apumetodi',
        'Tee luokka Kone. Sisäinen metodi __apu palauttaa luvun kaksinkertaisena. Julkinen tulos kutsuu apumetodia ja palauttaa sen tuloksen. Tulosta tulos luvulla $n.',
        'Julkisessa metodissa käytä return self.__apu(luku).',
        'class Kone:\n    def __apu(self,luku):\n        pass\n    def tulos(self,luku):\n        pass\nprint(Kone().tulos($n))',
        'class Kone:\n    def __apu(self,luku):\n        return luku*2\n    def tulos(self,luku):\n        return self.__apu(luku)\nprint(Kone().tulos($n))',
        'class:Kone function:__apu function:tulos method:__apu method:tulos return call:print',
        'n',
        [(n,n*2) for n in [3,5,8]],
    )
    section(9,5,'staattiset-piirteet','Staattiset piirteet','''Luokkaan yhteinen tieto

Luokka-attribuutti kuuluu luokkaan ja on yhteinen sen olioille. Olion attribuutti self.nimi kuuluu vain yhdelle oliolle. @staticmethod on toiminto, joka kuuluu luokkaan mutta ei tarvitse self-parametria.

    class Laskut:
        @staticmethod
        def tuplaa(luku):
            return luku * 2
    print(Laskut.tuplaa(3))

Tulos on 6. Staattinen metodi sopii tehtävään, joka ei tarvitse olion omia tietoja.''')
    series(
        'Luokan yhteinen arvo',
        'Määrittele luokka Kello, jonka luokka-attribuutti tunnit on $n. Tulosta Kello.tunnit.',
        'Kirjoita attribuutti luokan sisään ilman selfiä.',
        'class Kello:\n    pass\nprint()',
        'class Kello:\n    tunnit = $n\nprint(Kello.tunnit)',
        'class:Kello attribute:tunnit call:print',
        'n',
        [(n,n) for n in [12,24,48]],
    )
    series(
        'Staattinen lasku',
        'Määrittele luokkaan Laskut @staticmethod-metodi tuplaa, joka palauttaa luvun kaksinkertaisena. Tulosta Laskut.tuplaa($n).',
        'Metodi ei tarvitse self-parametria.',
        'class Laskut:\n    @staticmethod\n    def tuplaa(luku):\n        pass\nprint()',
        'class Laskut:\n    @staticmethod\n    def tuplaa(luku):\n        return luku*2\nprint(Laskut.tuplaa($n))',
        'class:Laskut function:tuplaa method:tuplaa return operator:Mult call:print',
        'n',
        [(n,n*2) for n in [2,3,7,10]],
    )
    section(9,6,'lisaa-esimerkkeja','Lisää esimerkkejä','''Kokoelma olioista

Luokka voi hoitaa usean olion yhteistä tehtävää. Joukkue voi säilyttää pelaajien listan ja laskea pelaajien määrän len-funktiolla. Metodit antavat selkeät komennot: lisaa ja maara. Jos jokainen joukkue saa oman listan __init__-metodissa, tietoa ei sekoiteta joukkueiden välillä.''')
    series(
        'Joukkueen koko',
        'Tee Joukkue-luokka, jossa on oma pelaajat-lista. Metodi lisaa lisää nimen ja maara palauttaa listan pituuden. Lisää nimet $a ja $b ja tulosta määrä.',
        'len(self.pelaajat) palauttaa listan pituuden.',
        'class Joukkue:\n    def __init__(self):\n        self.pelaajat = []\n    def lisaa(self,nimi):\n        pass\n    def maara(self):\n        pass\nj = Joukkue()\nj.lisaa("$a")\nj.lisaa("$b")\nprint(j.maara())',
        'class Joukkue:\n    def __init__(self):\n        self.pelaajat = []\n    def lisaa(self,nimi):\n        self.pelaajat.append(nimi)\n    def maara(self):\n        return len(self.pelaajat)\nj = Joukkue()\nj.lisaa("$a")\nj.lisaa("$b")\nprint(j.maara())',
        'class:Joukkue method:append method:maara call:len return call:print',
        'a b',
        [(a,b,2) for a,b in [('Aino','Eeli'),('Mila','Lumi'),('Olli','Miro')]],
    )

    section(10,1,'luokkahierarkiat','Luokkahierarkiat','''Periytyminen

Aliluokka voi periä yläluokan ominaisuudet. class Koira(Elain): tarkoittaa, että Koira on Elain-luokan erikoistapaus. Aliluokka saa perityt metodit ja voi lisätä omia tai korvata metodin.

    class Elain:
        def aani(self):
            return "ääni"
    class Koira(Elain):
        def aani(self):
            return "hau"
    print(Koira().aani())

Tuloste on hau. super().__init__(...) kutsuu yläluokan alustusta, jos aliluokka lisää omia tietoja. Näin yhteinen koodi kirjoitetaan vain kerran.''')
    series(
        'Korvaa metodi',
        'Tee Elain-luokka, jossa aani palauttaa tekstin ääni. Tee Koira-aliluokka, joka korvaa aani-metodin palauttamaan $word. Tulosta Koira-olion aani.',
        'class Koira(Elain): määrittelee aliluokan.',
        'class Elain:\n    def aani(self):\n        return "ääni"\nclass Koira(Elain):\n    def aani(self):\n        pass\nprint(Koira().aani())',
        'class Elain:\n    def aani(self):\n        return "ääni"\nclass Koira(Elain):\n    def aani(self):\n        return "$word"\nprint(Koira().aani())',
        'class:Elain class:Koira function:aani method:aani return call:print',
        'word',
        [(w,w) for w in ['hau','vuh','hau hau','mur']],
    )
    series(
        'Peritty nimi',
        'Tee Henkilo-luokka, joka tallentaa nimen. Luo Oppilas-aliluokka, jonka __init__ käyttää super().__init__(nimi) ja tallentaa luokan. Tulosta oppilaan nimi ja luokka. Arvot: $name ja $n.',
        'super().__init__ käyttää yläluokan olemassa olevaa alustusta.',
        'class Henkilo:\n    def __init__(self,nimi):\n        self.nimi = nimi\nclass Oppilas(Henkilo):\n    def __init__(self,nimi,luokka):\n        pass\no = Oppilas("$name",$n)\nprint()',
        'class Henkilo:\n    def __init__(self,nimi):\n        self.nimi = nimi\nclass Oppilas(Henkilo):\n    def __init__(self,nimi,luokka):\n        super().__init__(nimi)\n        self.luokka = luokka\no = Oppilas("$name",$n)\nprint(o.nimi,o.luokka)',
        'class:Henkilo class:Oppilas call:super method:__init__ attribute:luokka call:print',
        'name n',
        [(a,n,f'{a} {n}') for a,n in [('Aino',3),('Eeli',2),('Mila',4),('Olli',5)]],
    )
    section(10,2,'nakyvyysmaareet','Näkyvyysmääreet','''Perityn tiedon käyttö

Yksi alaviiva nimen alussa (esimerkiksi _nimi) merkitsee sovittua sisäistä tietoa. Aliluokka voi käyttää sitä. Kaksi alaviivaa muuttaa nimen luokkakohtaiseksi, joten aliluokan kannattaa käyttää yläluokan tarjoamaa julkista metodia. Tämä auttaa pitämään luokat selkeinä.

    class Elain:
        def __init__(self,nimi):
            self._nimi = nimi
    class Koira(Elain):
        def nayta(self):
            return self._nimi

Koira-olio perii nimen ja voi palauttaa sen oman metodinsa kautta.''')
    series(
        'Peritty sisäinen tieto',
        'Tee Elain-luokka, jossa on _nimi-attribuutti. Tee Koira-aliluokka, jonka nayta-metodi palauttaa _nimi. Luo koira $name ja tulosta nayta-metodin tulos.',
        'Aliluokka voi käyttää self._nimi-attribuuttia.',
        'class Elain:\n    def __init__(self,nimi):\n        self._nimi = nimi\nclass Koira(Elain):\n    def nayta(self):\n        pass\nprint(Koira("$name").nayta())',
        'class Elain:\n    def __init__(self,nimi):\n        self._nimi = nimi\nclass Koira(Elain):\n    def nayta(self):\n        return self._nimi\nprint(Koira("$name").nayta())',
        'class:Elain class:Koira attribute:_nimi method:nayta return call:print',
        'name',
        [(w,w) for w in ['Rex','Luna','Roki','Nelli','Tassu']],
    )
    section(10,3,'olio-ohjelmoinnin-tekniikoita','Olio-ohjelmoinnin tekniikoita','''Sama toiminto eri olioille

Polymorfismi tarkoittaa, että eri oliot voivat vastata samaan metodikutsuun omalla tavallaan. Kissa.aani() voi palauttaa miau ja Koira.aani() hau. Silmukassa voidaan kutsua aani-metodia kaikille tuntematta tarkkaa luokkaa.

    for elain in elaimet:
        print(elain.aani())

isinstance(olio, Luokka) tarkistaa, kuuluuko olio luokkaan tai sen aliluokkaan. Voit myös vertailla olioiden tietoja, esimerkiksi etsiä suurimman pistemäärän. Hyvä metodi tekee yhden selkeän asian.''')
    series(
        'Eri äänet',
        'Määrittele Kissa ja Koira, joilla kummallakin on aani-metodi. Kissan ääni on $a ja koiran $b. Lisää yksi kumpaakin listaan ja tulosta äänet for-silmukalla.',
        'Sama .aani() toimii molemmille luokille.',
        'class Kissa:\n    def aani(self):\n        pass\nclass Koira:\n    def aani(self):\n        pass\nelaimet = [Kissa(), Koira()]\nfor elain in elaimet:\n    pass',
        'class Kissa:\n    def aani(self):\n        return "$a"\nclass Koira:\n    def aani(self):\n        return "$b"\nelaimet = [Kissa(), Koira()]\nfor elain in elaimet:\n    print(elain.aani())',
        'class:Kissa class:Koira for method:aani return call:print',
        'a b',
        [(x,y,f'{x}\n{y}') for x,y in [('miau','hau'),('miu','vuh'),('prr','mur'),('mau','hau hau')]],
    )
    series(
        'Tarkista oliotyyppi',
        'Määrittele luokka Elain ja sen aliluokka Koira. Luo olio $kind() ja tulosta isinstance(olio, Koira).',
        'isinstance kertoo, kuuluuko olio haluttuun luokkaan.',
        'class Elain:\n    pass\nclass Koira(Elain):\n    pass\nolio = $kind()\nprint()',
        'class Elain:\n    pass\nclass Koira(Elain):\n    pass\nolio = $kind()\nprint(isinstance(olio,Koira))',
        'class:Elain class:Koira call:isinstance call:print',
        'kind',
        [('Koira',True),('Elain',False)],
    )
    section(10,4,'laajempi-sovellus','Laajemman sovelluksen kehittäminen','''Pilko ohjelma osiin

Suurempi ohjelma helpottuu, kun jaat sen pieniin vastuisiin. Esimerkiksi tuote säilyttää oman hintansa, ostoskori säilyttää tuotteet ja korin summa-metodi laskee niiden hinnat yhteen. Testaa ensin yhden tuotteen luominen, sitten lisääminen ja vasta sen jälkeen summa.

    summa = 0
    for tuote in tuotteet:
        summa += tuote.hinta

Tämä lasku toimii, vaikka korissa on eri määrä tuotteita. Tuotteen hinta kertoo yhden tavaran hinnan ja yhteenlasku kertoo kaikkien hinnan. Kirjoita nimet niin, että koodin lukija ymmärtää niiden tehtävän.''')
    series(
        'Ostoskorin summa',
        'Tee Tuote-luokka, joka tallentaa hinnan. Tee Kori-luokka, joka tallentaa tuotelistan ja jonka summa-metodi laskee hinnat for-silmukalla. Luo kori tuotteilla $a ja $b euroa ja tulosta summa.',
        'Käy self.tuotteet läpi ja lisää jokaisen hinta summaan.',
        'class Tuote:\n    def __init__(self,hinta):\n        self.hinta = hinta\nclass Kori:\n    def __init__(self,tuotteet):\n        self.tuotteet = tuotteet\n    def summa(self):\n        pass\nk = Kori([Tuote($a),Tuote($b)])\nprint(k.summa())',
        'class Tuote:\n    def __init__(self,hinta):\n        self.hinta = hinta\nclass Kori:\n    def __init__(self,tuotteet):\n        self.tuotteet = tuotteet\n    def summa(self):\n        yhteensa = 0\n        for tuote in self.tuotteet:\n            yhteensa += tuote.hinta\n        return yhteensa\nk = Kori([Tuote($a),Tuote($b)])\nprint(k.summa())',
        'class:Tuote class:Kori for attribute:hinta operator:Add return method:summa call:print',
        'a b',
        [(a,b,a+b) for a,b in [(2,3),(4,5),(1,8),(10,12),(7,6),(15,20)]],
    )

    section(11,1,'koosteet','Koosteet','''Uusi lista yhdellä lausekkeella

Listakooste on lyhyt tapa luoda lista toisen kokoelman perusteella. Hakasulkujen sisällä kirjoitetaan haluttu tulos, for ja lähdekokoelma. Jokaiselle alkiolle lasketaan uusi arvo.

    luvut = [1, 2, 3]
    tuplat = [luku * 2 for luku in luvut]
    print(tuplat)

Tuloste on [2, 4, 6]. Koosteen loppuun voi lisätä if-ehdon, jolloin mukaan otetaan vain ehdon täyttävät alkiot. Neliö tarkoittaa lukua kerrottuna itsellään: 3 ** 2 = 9. Kooste ei muuta alkuperäistä listaa.''')
    series(
        'Kaksinkertaista lista',
        'Luo listasta $items uusi lista, jossa jokainen luku on kaksinkertainen, listakoosteella. Tulosta uusi lista.',
        '[luku * 2 for luku in luvut] muodostaa uuden listan.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint([luku*2 for luku in luvut])',
        'node:ListComp operator:Mult call:print',
        'items',
        [(x,[n*2 for n in x]) for x in [[1,2,3],[2,4,7],[0,9,2],[10,3,4],[5,7,9],[2,3]]],
    )
    series(
        'Lukujen neliöt',
        'Luo listakoosteella listan $items lukujen neliöt käyttäen **-merkkiä. Tulosta lista.',
        'luku ** 2 tarkoittaa luku kertaa luku.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint([luku**2 for luku in luvut])',
        'node:ListComp operator:Pow call:print',
        'items',
        [(x,[n*n for n in x]) for x in [[1,2,3],[3,4,5],[2,6,7],[0,8,9],[4,10,12]]],
    )
    series(
        'Suodata lista',
        'Luo listakoosteella listasta $items uusi lista, jossa on vain lukua $n suuremmat luvut. Tulosta lista.',
        'Koosteen loppuun tulee if luku > raja.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint([luku for luku in luvut if luku>$n])',
        'node:ListComp operator:Gt call:print',
        'items n',
        [(x,n,[i for i in x if i>n]) for x,n in [([1,4,7,9],4),([10,2,8,4],5),([5,6,7,8],6),([3,5,1,9],2),([12,6,2,10],8)]],
    )
    series(
        'Sanakirjakooste',
        'Luo listasta $items sanakirja, jossa avain on luku ja arvo sen neliö. Käytä sanakirjakoostetta ja tulosta sanakirja.',
        '{luku: luku**2 for luku in luvut} muodostaa avain-arvoparit.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint({luku:luku**2 for luku in luvut})',
        'node:DictComp operator:Pow call:print',
        'items',
        [(x,{n:n*n for n in x}) for x in [[1,2,3],[2,4,6],[3,5,7],[4,6,8]]],
    )
    section(11,2,'lisaa-koosteesta','Lisää koosteesta','''Monipuoliset koosteet

Kooste voi valita ja muuntaa alkioita samalla kertaa. Esimerkiksi [luku * 2 for luku in luvut if luku > 0] ottaa vain positiiviset luvut ja kertoo ne kahdella. Sisäkkäinen kooste voi litistää rivejä yhdeksi listaksi.

    ruudukko = [[1,2],[3,4]]
    print([x for rivi in ruudukko for x in rivi])

Tuloste on [1, 2, 3, 4]. Joukkokooste käyttää aaltosulkuja ja poistaa automaattisesti toistuvat arvot. Joukolla ei ole luotettavaa tulostusjärjestystä, joten sorted(joukko) antaa järjestetyn listan.''')
    series(
        'Muuta ja suodata',
        'Valitse listasta $items vain positiiviset luvut ja kerro ne kahdella yhdessä listakoosteessa. Tulosta lista.',
        'Kirjoita kertolasku alkuun ja if-ehto loppuun.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint([luku*2 for luku in luvut if luku>0])',
        'node:ListComp operator:Mult operator:Gt call:print',
        'items',
        [(x,[n*2 for n in x if n>0]) for x in [[-2,3,0,4],[-5,1,7],[0,2,4,-1],[5,-3,2],[0,7,8,-2]]],
    )
    series(
        'Litistä ruudukko',
        'Muuta sisäkkäinen lista $items yhdeksi listaksi listakoosteella, jossa on kaksi for-osaa. Tulosta lista.',
        'Ulompi for käy rivit, toinen käy rivin alkiot.',
        'ruudukko = $items\nprint()',
        'ruudukko = $items\nprint([x for rivi in ruudukko for x in rivi])',
        'node:ListComp call:print',
        'items',
        [(x,[n for row in x for n in row]) for x in [[[1,2],[3,4]],[[5,6],[7]],[[2,4],[6,8]],[[1],[2],[3]],[[10,20],[30,40]]]],
    )
    series(
        'Poista toistot',
        'Luo listasta $items joukko set-funktiolla, jotta samat luvut jäävät vain kerran. Tulosta järjestetty lista sorted-funktiolla.',
        'sorted(set(luvut)) antaa järjestetyt eri arvot.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint(sorted(set(luvut)))',
        'call:set call:sorted call:print',
        'items',
        [(x,sorted(set(x))) for x in [[1,2,1,3],[5,2,5,4],[7,7,7],[3,2,3,1],[9,0,9,8]]],
    )
    section(11,3,'rekursio','Rekursio','''Funktio kutsuu itseään

Rekursiivinen funktio ratkaisee ongelman pienemmän samanlaisen ongelman avulla. Se tarvitsee lopetusehdon, muuten kutsut jatkuvat loputtomasti.

    def summa(n):
        if n == 0:
            return 0
        return n + summa(n-1)

    print(summa(3))

summa(3) tarvitsee summa(2):n, joka tarvitsee summa(1):n ja lopulta summa(0):n. Sitten tulokset palaavat takaisin: 0, 1, 3 ja 6. Kertoma on luku kerrottuna sitä pienemmillä positiivisilla luvuilla: 4! = 4 * 3 * 2 * 1. Nollan kertoma on 1.''')
    series(
        'Rekursiivinen summa',
        'Määrittele rekursiivinen funktio summa(n), joka palauttaa lukujen 1–n summan. Nollasta palautetaan 0. Tulosta summa($n).',
        'Palauta n + summa(n-1), kun n ei ole nolla.',
        'def summa(n):\n    if n == 0:\n        return 0\n    pass\nprint(summa($n))',
        'def summa(n):\n    if n == 0:\n        return 0\n    return n + summa(n-1)\nprint(summa($n))',
        'function:summa call:summa node:If return operator:Add operator:Sub call:print',
        'n',
        [(n,sum(range(1,n+1))) for n in [3,4,5,6,8]],
    )
    import math
    series(
        'Rekursiivinen kertoma',
        'Kirjoita rekursiivinen funktio kertoma(n), joka palauttaa n:n kertoman. Nollasta palautetaan 1. Tulosta kertoma($n).',
        'Palauta n * kertoma(n-1), kun n ei ole nolla.',
        'def kertoma(n):\n    if n == 0:\n        return 1\n    pass\nprint(kertoma($n))',
        'def kertoma(n):\n    if n == 0:\n        return 1\n    return n * kertoma(n-1)\nprint(kertoma($n))',
        'function:kertoma call:kertoma node:If return operator:Mult operator:Sub call:print',
        'n',
        [(n,math.factorial(n)) for n in [2,3,4,5,6]],
    )
    section(11,4,'lisaa-esimerkkeja','Lisää esimerkkejä','''Koosteet ja olioiden tiedot

Kooste voi hyödyntää myös olioiden attribuutteja tai metodeja. [p.nimi for p in pelaajat] muodostaa listan nimistä. Suodata samalla ehdolla, jos tarvitset vain tietyn pistemäärän ylittäneet pelaajat. Kun teet pitkää ohjelmaa, erota laskeminen ja tulostaminen omiin toimintoihinsa.''')
    series(
        'Nimet olioista',
        'Tee Pelaaja-luokka, joka tallentaa nimen. Luo pelaajat $a, $b ja $d listaan. Muodosta nimilista listakoosteella ja tulosta se.',
        '[p.nimi for p in pelaajat] kerää nimet.',
        'class Pelaaja:\n    def __init__(self,nimi):\n        self.nimi = nimi\npelaajat = [Pelaaja("$a"),Pelaaja("$b"),Pelaaja("$d")]\nprint()',
        'class Pelaaja:\n    def __init__(self,nimi):\n        self.nimi = nimi\npelaajat = [Pelaaja("$a"),Pelaaja("$b"),Pelaaja("$d")]\nprint([p.nimi for p in pelaajat])',
        'class:Pelaaja node:ListComp attribute:nimi call:print',
        'a b d',
        [(a,b,d,[a,b,d]) for a,b,d in [('Aino','Eeli','Mila'),('Olli','Lumi','Miro'),('A','B','C'),('Nalle','Rex','Luna'),('Kuu','Tähti','Aurinko')]],
    )
    series(
        'Vain suuret pisteet',
        'Tee Pelaaja-luokka, joka tallentaa pisteet. Luo pelaajat pistemäärillä $a, $b ja $d. Tulosta listakoosteella pisteet, jotka ovat suurempia kuin $n.',
        'Koosteen ehto käyttää p.pisteet-attribuuttia.',
        'class Pelaaja:\n    def __init__(self,pisteet):\n        self.pisteet = pisteet\npelaajat = [Pelaaja($a),Pelaaja($b),Pelaaja($d)]\nprint()',
        'class Pelaaja:\n    def __init__(self,pisteet):\n        self.pisteet = pisteet\npelaajat = [Pelaaja($a),Pelaaja($b),Pelaaja($d)]\nprint([p.pisteet for p in pelaajat if p.pisteet>$n])',
        'class:Pelaaja node:ListComp attribute:pisteet operator:Gt call:print',
        'a b d n',
        [(a,b,d,n,[x for x in [a,b,d] if x>n]) for a,b,d,n in [(3,5,8,4),(1,7,9,5),(2,4,6,3),(4,8,12,7),(10,3,6,5)]],
    )

    section(12,1,'funktio-parametrina','Funktio parametrina','''Funktiot ovat arvoja

Funktion voi antaa toiselle funktiolle parametrina. Silloin kirjoitetaan funktion nimi ilman sulkuja. Vastaanottava funktio voi kutsua sitä. lambda tekee pienen funktion yhdestä lausekkeesta.

    def tuplaa(n):
        return n * 2
    def sovella(toiminto, arvo):
        return toiminto(arvo)
    print(sovella(tuplaa, 3))

Tuloste on 6. sorted voi saada key-parametriksi funktion, joka kertoo järjestysavaimen. sorted(sanat, key=len) järjestää sanat pituuden mukaan. lambda x: x * 2 toimii kuten pieni kaksinkertaistava funktio.''')
    series(
        'Funktio arvona',
        'Määrittele tuplaa(n) palauttamaan kaksinkertainen luku ja sovella(toiminto, arvo) kutsumaan annettua funktiota. Tulosta sovella(tuplaa, $n).',
        'Kirjoita funktion nimi tuplaa ilman sulkuja parametriksi.',
        'def tuplaa(n):\n    return n*2\ndef sovella(toiminto,arvo):\n    pass\nprint()',
        'def tuplaa(n):\n    return n*2\ndef sovella(toiminto,arvo):\n    return toiminto(arvo)\nprint(sovella(tuplaa,$n))',
        'function:tuplaa function:sovella call:sovella call:toiminto return call:print',
        'n',
        [(n,n*2) for n in [2,4,6,8,10,12]],
    )
    series(
        'Järjestä pituuden mukaan',
        'Järjestä lista $items sorted-funktiolla sanan pituuden mukaan, käyttäen key=len. Tulosta uusi lista.',
        'Välitä len funktiona, ilman sulkuja.',
        'sanat = $items\nprint()',
        'sanat = $items\nprint(sorted(sanat,key=len))',
        'call:sorted call:print',
        'items',
        [(x,sorted(x,key=len)) for x in [['pallo','a','kuu'],['aurinko','sade','yö'],['omena','luumu','a'],['kolme','yksi','kaksi'],['naru','kissa','ei']]],
    )
    series(
        'Pieni lambda',
        'Määrittele lambda-funktio tuplaa, joka kertoo saamansa luvun kahdella. Tulosta kutsun tulos luvulla $n.',
        'tuplaa = lambda x: x * 2 luo funktion.',
        'tuplaa = \nprint()',
        'tuplaa = lambda x: x*2\nprint(tuplaa($n))',
        'node:Lambda call:tuplaa operator:Mult call:print',
        'n',
        [(n,n*2) for n in [1,3,5,7,9]],
    )
    section(12,2,'generaattorit','Generaattorit','''Arvoja yksi kerrallaan

Generaattori tuottaa arvoja tarvittaessa. yield antaa yhden arvon ja jää odottamaan seuraavaa pyytämistä. Seuraava kierros jatkuu siitä mihin jäätiin. Tämä säästää muistia, kun arvoja on paljon.

    def luvut():
        yield 1
        yield 2
    for luku in luvut():
        print(luku)

Tuloste on 1 ja 2. Generaattorilauseke käyttää tavallisia sulkuja: (x*2 for x in range(3)). list voi kerätä kaikki generaattorin arvot listaksi, ja next voi pyytää yhden arvon.''')
    series(
        'Oma generaattori',
        'Määrittele generaattori luvut, joka antaa yield-sanalla luvut $a ja $b. Tulosta kaikki arvot list-funktiolla.',
        'yield palauttaa yhden arvon ja säilyttää funktion tilan.',
        'def luvut():\n    pass\nprint()',
        'def luvut():\n    yield $a\n    yield $b\nprint(list(luvut()))',
        'function:luvut node:Yield call:luvut call:list call:print',
        'a b',
        [(a,b,[a,b]) for a,b in [(1,2),(3,5),(6,8),(10,20),(0,1)]],
    )
    series(
        'Generaattorilauseke',
        'Luo generaattorilauseke, joka kaksinkertaistaa range($n):n luvut, ja tulosta sen arvot listana.',
        '(x*2 for x in range(n)) luo generaattorin.',
        'g = \nprint()',
        'g = (x*2 for x in range($n))\nprint(list(g))',
        'node:GeneratorExp call:range call:list operator:Mult call:print',
        'n',
        [(n,[i*2 for i in range(n)]) for n in [3,4,5,6,7]],
    )
    section(12,3,'funktionaalista-ohjelmointia','Funktionaalista ohjelmointia','''Muunna ja suodata funktioilla

map soveltaa funktiota jokaiseen alkiota, filter säilyttää ne, joille funktio palauttaa toden. Tuloksen voi muuttaa listaksi list-funktiolla. Näillä voidaan kirjoittaa toiminto ilman käsin muuttuvaa laskuria.

    print(list(map(lambda x: x*2, [1,2,3])))

Tulos on [2, 4, 6]. filter(lambda x: x>2, luvut) valitsee suuremmat luvut. Funktio kannattaa kirjoittaa niin, että se palauttaa uuden arvon aiheuttamatta ylimääräisiä muutoksia. Näin sitä on helpompi käyttää uudelleen.''')
    series(
        'Map muuntaa luvut',
        'Muuta listan $items luvut kaksinkertaisiksi map- ja lambda-funktioilla. Tulosta tulos listana.',
        'list(map(lambda x: x*2, luvut)) muodostaa listan.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint(list(map(lambda x:x*2,luvut)))',
        'call:map node:Lambda call:list operator:Mult call:print',
        'items',
        [(x,[n*2 for n in x]) for x in [[1,2,3],[3,5,7],[2,4,6],[0,5,9],[8,2,4]]],
    )
    series(
        'Filter valitsee luvut',
        'Valitse listasta $items luvut, jotka ovat suurempia kuin $n, filter- ja lambda-funktioilla. Tulosta lista.',
        'filter(lambda x: x > raja, luvut) valitsee sopivat.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint(list(filter(lambda x:x>$n,luvut)))',
        'call:filter node:Lambda call:list operator:Gt call:print',
        'items n',
        [(x,n,[i for i in x if i>n]) for x,n in [([1,3,5],2),([4,8,2],4),([9,7,1],5),([0,5,10],3),([2,4,6,8],5)]],
    )
    section(12,4,'saannolliset-lausekkeet','Säännölliset lausekkeet','''Tekstin etsiminen kuviolla

Säännöllinen lauseke kuvaa tekstin muotoa. re-moduuli osaa etsiä osumat. Kuvio \\d tarkoittaa yhtä numeroa. Plusmerkki kuvion perässä tarkoittaa yksi tai useampi. r lainausmerkkien edessä auttaa kirjoittamaan kenoviivat muuttumattomina.

    import re
    print(re.findall(r"\\d+", "koodi 25 ja 7"))

Tuloste on ['25', '7']. re.fullmatch tarkistaa, vastaako koko teksti kuviota. [a-z] tarkoittaa yhtä pientä englannin aakkosten kirjainta; [0-9] yhtä numeroa. re.sub korvaa osumat valitulla tekstillä.''')
    series(
        'Etsi numerot',
        'Tuo re-moduuli ja etsi tekstistä "$word" kaikki numeroryhmät re.findall-funktiolla ja kuviolla r"\\d+". Tulosta lista.',
        '\\d+ etsii yhden tai useamman numeron peräkkäin.',
        'import re\nteksti = "$word"\nprint()',
        'import re\nteksti = "$word"\nprint(re.findall(r"\\d+",teksti))',
        'import:re method:findall call:print',
        'word',
        [(w,__import__('re').findall(r'\d+',w)) for w in ['5 omenaa 12 luumua','a7 b9','talossa 3 ja 25','ei numeroa','koodi 42']],
    )
    series(
        'Korvaa numerot',
        'Tuo re-moduuli. Korvaa tekstin "$word" kaikki numerot tähdellä re.sub-funktiolla ja kuviolla r"\\d". Tulosta tulos.',
        're.sub(kuvio, korvaus, teksti) palauttaa uuden tekstin.',
        'import re\nteksti = "$word"\nprint()',
        'import re\nteksti = "$word"\nprint(re.sub(r"\\d","*",teksti))',
        'import:re method:sub call:print',
        'word',
        [(w,__import__('re').sub(r'\d','*',w)) for w in ['a12b','koodi 42','pisteet 5','7 ja 9','hei']],
    )
