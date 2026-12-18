# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Parts 4–7: functions, collections, files and the standard library."""


def populate(c):
    section, series, add = c.section, c.series, c.add
    section(4, 1, 'vscode', 'Editorin ja Python-tulkin käyttö', '''Ohjelman kirjoittaminen ja suorittaminen

Editorissa kirjoitetaan koodia, tulkki suorittaa sen. Koodipajassa Suorita näyttää tuloksen ja virheet. Tarkista arvioi tehtävän. Virheilmoitus kertoo usein rivin, jolla ongelma havaittiin. Esimerkiksi SyntaxError viittaa kirjoitusvirheeseen; NameError tarkoittaa, ettei käytettyä nimeä tunneta.

    luku = 5
    print(luku)

Tämä toimii, koska muuttujan nimi on sama molemmilla riveillä. Jos print-rivillä lukee luk, Python ei tunne nimeä. Kokeile lukea koodi ylhäältä alas ja tarkista sulut, lainausmerkit ja sisennys.''')
    series(
        'Korjaa nimi',
        'Ohjelman pitäisi tallentaa $n muuttujaan luku ja tulostaa se. Korjaa koodi niin, että muuttujan nimi on sama molemmilla riveillä.',
        'Muuttujan nimi kirjoitetaan täsmälleen samoin.',
        'luku = $n\nprint(luk)',
        'luku = $n\nprint(luku)',
        'node:Assign call:print',
        'n',
        [(n,n) for n in [5,12,23]],
    )

    section(4, 2, 'lisaa-funktioista', 'Lisää funktioista', '''Arvon palauttaminen

Funktio voi tehdä laskun ja antaa tuloksen takaisin kutsujalle. return palauttaa arvon ja lopettaa funktion. Tulostaminen näyttää tekstin ruudulla, palauttaminen antaa arvon muulle ohjelmalle.

    def summa(a, b):
        return a + b

    tulos = summa(3, 4)
    print(tulos)

Kutsu antaa a:lle arvon 3 ja b:lle 4. return palauttaa 7, joka tallennetaan muuttujaan tulos. Voit myös kirjoittaa print(summa(3, 4)). Sama funktio toimii muunlaisilla luvuilla.

Kertolaskussa * tarkoittaa saman määrän toistoa; kaksinkertainen tarkoittaa määrä kertaa kaksi. Jakolasku jakaa määrän tasan. Keskiarvo saadaan summasta jaettuna lukujen määrällä. return voi palauttaa myös tekstin tai totuusarvon, kuten luku > 0.''')
    for name,symbol,op,pairs,calc in [('summa','+','Add',[(2,3),(4,7),(8,5),(12,4),(1,9)],lambda x,y:x+y),('erotus','-','Sub',[(8,3),(10,4),(7,6),(15,5),(20,8)],lambda x,y:x-y),('tulo','*','Mult',[(3,4),(2,8),(5,5),(7,3),(4,9)],lambda x,y:x*y),('osamaara','/','Div',[(8,2),(15,3),(9,2),(20,4)],lambda x,y:x/y)]:
        series(
            f'Palauttava funktio: {name}',
            f'Määrittele funktio {name}, joka ottaa kaksi lukua ja palauttaa laskun a {symbol} b tuloksen return-sanalla. Tulosta kutsun tulos luvuilla $a ja $b.',
            'Palauta lasku funktion sisällä ja käytä printiä kutsun ympärillä.',
            f'def {name}(a, b):\n    pass\n\nprint()',
            f'def {name}(a, b):\n    return a {symbol} b\n\nprint({name}($a, $b))',
            f'function:{name} return call:{name} operator:{op} call:print',
            'a b',
            [(x,y,calc(x,y)) for x,y in pairs],
        )
    add(
        'Kertolaskufunktio',
        'Kirjoita funktio kertolasku, joka ottaa kaksi lukua, laskee niiden tulon ja palauttaa sen return-sanalla. Käytä funktiota lukujen 5 ja 10 kertomiseen ja tulosta tulos print-komennolla.',
        'Määrittele funktio def-sanalla. Käytä kertolaskussa *-merkkiä ja palauta tulos return-sanalla.',
        'def kertolasku(a, b):\n    pass\n\nprint()',
        'def kertolasku(a,b):\n    return a*b\nprint(kertolasku(5,10))',
        50,
        'function:kertolasku call:kertolasku operator:Mult return call:print',
        legacy_id=6,
    )
    series(
        'Keskiarvo',
        'Kirjoita funktio keskiarvo, joka palauttaa kahden luvun summan jaettuna kahdella. Tulosta tulos luvuilla $a ja $b.',
        'Laske summa sulkeissa ennen jakamista.',
        'def keskiarvo(a, b):\n    pass\n\nprint()',
        'def keskiarvo(a,b):\n    return (a+b)/2\nprint(keskiarvo($a,$b))',
        'function:keskiarvo return operator:Add operator:Div call:keskiarvo call:print',
        'a b',
        [(x,y,(x+y)/2) for x,y in [(2,8),(4,7),(10,12),(3,4),(6,2)]],
    )
    series(
        'Tulos on totuusarvo',
        'Kirjoita funktio positiivinen, joka palauttaa True, jos sen saama luku on suurempi kuin 0. Tulosta funktion tulos luvulla $n.',
        'return luku > 0 palauttaa ehdon arvon.',
        'def positiivinen(luku):\n    pass\nprint()',
        'def positiivinen(luku):\n    return luku > 0\nprint(positiivinen($n))',
        'function:positiivinen call:positiivinen return operator:Gt call:print',
        'n',
        [(n,n>0) for n in [-2,0,7,10,-10]],
    )

    section(4, 3, 'listat', 'Listat', '''Monta arvoa yhdessä laatikossa

Lista on järjestetty kokoelma. Hakasulut [ ] ympäröivät listaa, ja arvot erotetaan pilkuilla. Listan ensimmäisen alkion indeksi on 0, viimeisen -1.

    hedelmat = ["omena", "banaani", "luumu"]
    print(hedelmat[0])
    print(len(hedelmat))

Tulokset ovat omena ja 3. len kertoo alkioiden määrän, ei sanan kirjainten määrää. Voit vaihtaa alkion asettamalla siihen uuden arvon: hedelmat[1] = "päärynä". append lisää alkion listan loppuun. pop poistaa alkion ja palauttaa sen. Lista itse muuttuu.

    luvut = [2, 4]
    luvut.append(6)
    print(luvut)

Tuloste on [2, 4, 6]. sum laskee lukulistan summan, min pienimmän ja max suurimman.''')
    series(
        'Listan alkio',
        'Luo lista [$a, $b, $d] ja tulosta alkio indeksistä $i.',
        'Indeksi 0 on ensimmäinen paikka.',
        'luvut = []\nprint()',
        'luvut = [$a, $b, $d]\nprint(luvut[$i])',
        'node:List node:Subscript call:print',
        'a b d i',
        [(x,y,z,i,[x,y,z][i]) for x,y,z,i in [(2,4,6,0),(7,8,9,1),(3,5,8,2),(1,9,4,-1),(10,20,30,1)]],
    )
    series(
        'Lisää listaan',
        'Luo lista [$a, $b], lisää $d append-metodilla ja tulosta lista.',
        'append lisää loppuun: luvut.append(...).',
        'luvut = [$a, $b]\n\nprint(luvut)',
        'luvut = [$a, $b]\nluvut.append($d)\nprint(luvut)',
        'node:List method:append call:print',
        'a b d',
        [(x,y,z,[x,y,z]) for x,y,z in [(1,2,3),(4,5,6),(7,2,8),(10,20,30),(3,3,9)]],
    )
    series(
        'Vaihda alkio',
        'Luo lista [$a, $b, $d]. Vaihda indeksin 1 arvoksi $n ja tulosta lista.',
        'Kirjoita luvut[1] = uusi arvo.',
        'luvut = [$a, $b, $d]\n\nprint(luvut)',
        'luvut = [$a, $b, $d]\nluvut[1] = $n\nprint(luvut)',
        'node:List node:Subscript node:Assign call:print',
        'a b d n',
        [(x,y,z,n,[x,n,z]) for x,y,z,n in [(1,2,3,9),(3,4,5,8),(6,7,8,0),(10,20,30,5)]],
    )
    series(
        'Poista viimeinen',
        'Luo lista [$a, $b, $d]. Poista viimeinen alkio pop-metodilla ja tulosta jäljelle jäävä lista.',
        'pop() poistaa viimeisen alkion.',
        'luvut = [$a, $b, $d]\n\nprint(luvut)',
        'luvut = [$a, $b, $d]\nluvut.pop()\nprint(luvut)',
        'node:List method:pop call:print',
        'a b d',
        [(x,y,z,[x,y]) for x,y,z in [(1,2,3),(3,5,7),(10,20,30),(8,9,10)]],
    )
    for name,verb,fn in [('len','alkioiden lukumäärä',len),('sum','summa',sum),('min','pienin arvo',min),('max','suurin arvo',max)]:
        series(
            f'Listan {verb}',
            f'Luo lista $items ja tulosta sen {verb} käyttämällä {name}-funktiota.',
            f'{name}(luvut) antaa pyydetyn arvon.',
            'luvut = $items\nprint()',
            f'luvut = $items\nprint({name}(luvut))',
            f'node:List call:{name} call:print',
            'items',
            [(items,fn(items)) for items in [[3,7,2],[5,1,8,3],[6,9,4]]],
        )

    section(4, 4, 'silmukat-ja-iterointi', 'Silmukat ja iterointi', '''For ja range

for-silmukka käy läpi kokoelman alkioita yksitellen. range(1, 4) antaa luvut 1, 2 ja 3; loppuraja 4 ei kuulu mukaan. range(5) alkaa nollasta ja päättyy neljään. range(alku, loppu, askel) voi hypätä useamman luvun kerrallaan.

    for luku in range(1, 4):
        print(luku)

Luvut tulostuvat eri riveille. Listaa voi käydä läpi samalla tavalla, ilman indeksiä:

    for nimi in ["Aino", "Eeli"]:
        print(nimi)

Jos haluat summan, luo summa = 0 ennen silmukkaa ja lisää jokainen alkio siihen. Jos haluat laskea vain tietyt alkiot, käytä if-ehtoa silmukan sisällä. enumerate antaa sekä indeksin että alkion.''')
    add(
        'Toistaminen silmukalla',
        'Tulosta luvut 1, 2 ja 3 omille riveilleen käyttäen for-silmukkaa, range-funktiota ja print-komentoa.',
        'range(1, 4) tuottaa luvut yhdestä kolmeen. Sisennä print-rivi.',
        'for luku in range(1, 4):\n    pass',
        'for luku in range(1,4):\n    print(luku)',
        '1\n2\n3',
        'for call:range call:print',
        legacy_id=7,
    )
    series(
        'For-laskuri',
        'Tulosta luvut $a–$b for-silmukalla ja range-funktiolla omille riveilleen.',
        'range-loppurajan pitää olla yksi suurempi kuin viimeinen luku.',
        'for luku in range():\n    pass',
        'for luku in range($a, $stop):\n    print(luku)',
        'for call:range call:print',
        'a b stop',
        [(x,y,y+1,'\n'.join(map(str,range(x,y+1)))) for x,y in [(0,3),(2,5),(4,7),(5,9),(10,13)]],
    )
    series(
        'Askel kerrallaan',
        'Tulosta luvut alkaen $a, ennen lukua $b, askel $step. Käytä for-silmukkaa ja range(alku, loppu, askel).',
        'Kolmas range-arvo on askel.',
        'for luku in range():\n    pass',
        'for luku in range($a,$b,$step):\n    print(luku)',
        'for call:range call:print',
        'a b step',
        [(x,y,z,'\n'.join(map(str,range(x,y,z)))) for x,y,z in [(0,10,2),(1,10,3),(2,12,2),(10,0,-2),(5,20,5)]],
    )
    series(
        'Listan kaikki alkiot',
        'Tulosta listan $items jokainen alkio omalle rivilleen for-silmukalla.',
        'for luku in luvut käy läpi kaikki alkiot.',
        'luvut = $items\nfor luku in luvut:\n    pass',
        'luvut = $items\nfor luku in luvut:\n    print(luku)',
        'node:List for call:print',
        'items',
        [(items,'\n'.join(map(str,items))) for items in [[1,5,7],[3,2,8,4],[10,20,30],[2,4,6,8],[9,1,3]]],
    )
    series(
        'Summa for-silmukalla',
        'Laske listan $items summa itse for-silmukalla ja +-merkillä. Tulosta summa lopuksi.',
        'Aloita summa nollasta silmukan ulkopuolella.',
        'luvut = $items\nsumma = 0\nfor luku in luvut:\n    pass\nprint(summa)',
        'luvut = $items\nsumma = 0\nfor luku in luvut:\n    summa += luku\nprint(summa)',
        'node:List for operator:Add call:print',
        'items',
        [(items,sum(items)) for items in [[1,2,3],[4,7,2],[10,5,8],[2,2,2,2],[8,1,6],[3,7,9]]],
    )
    series(
        'Ehto listan sisällä',
        'Tulosta listasta $items vain luvut, jotka ovat suurempia kuin $n, for-silmukalla ja if-ehdolla.',
        'Vertaa alkiota rajaan >-merkillä.',
        'luvut = $items\nfor luku in luvut:\n    if :\n        pass',
        'luvut = $items\nfor luku in luvut:\n    if luku > $n:\n        print(luku)',
        'for node:If operator:Gt call:print',
        'items n',
        [(items,n,'\n'.join(str(x) for x in items if x>n)) for items,n in [([1,4,7,9],4),([10,2,8,4],5),([5,6,7,8],6),([3,5,1,9],2),([12,6,2,10],8)]],
    )
    series(
        'Sijainti ja arvo',
        'Käy lista $items läpi enumerate-funktion avulla ja tulosta indeksi ja alkio samalla rivillä.',
        'for i, luku in enumerate(luvut): antaa kaksi arvoa.',
        'luvut = $items\nfor i, luku in enumerate(luvut):\n    pass',
        'luvut = $items\nfor i, luku in enumerate(luvut):\n    print(i, luku)',
        'for call:enumerate call:print',
        'items',
        [(items,'\n'.join(f'{i} {x}' for i,x in enumerate(items))) for items in [[4,7,8],[9,2,1],[10,20,30],[3,5,2,6]]],
    )
    series(
        'Kaksinkertaiset luvut',
        'Luo lista $items ja tulosta jokaisen alkion kaksinkertainen arvo for-silmukalla ja kertolaskulla.',
        'Kerro alkio kahdella silmukan sisällä.',
        'luvut = $items\nfor luku in luvut:\n    pass',
        'luvut = $items\nfor luku in luvut:\n    print(luku * 2)',
        'for operator:Mult call:print',
        'items',
        [(items,'\n'.join(str(x*2) for x in items)) for items in [[1,3,5],[2,4,7],[0,9,2],[10,3,4],[5,7,9]]],
    )

    section(4,5,'tulostuksen-muotoilu','Tulostuksen muotoilu', '''F-merkkijono

Kun tekstin edessä on f, aaltosulkujen { } sisään kirjoitettu lauseke lasketaan ja sen arvo lisätään tekstiin.

    nimi = "Aino"
    print(f"Hei {nimi}!")

Tuloste on Hei Aino! Voit myös määrätä desimaalien määrän. :.2f näyttää kaksi numeroa desimaalipisteen jälkeen. Esimerkiksi 2.5 näyttää 2.50. Tämä auttaa rahasummien ja mittausten esittämisessä.

    hinta = 2.5
    print(f"Hinta {hinta:.2f} euroa")''')
    series(
        'Nimi lauseessa',
        'Tallenna nimi $name ja tulosta f-merkkijonolla teksti Hei $name!',
        'Kirjoita f ennen lainausmerkkiä ja muuttuja aaltosulkuihin.',
        'nimi = "$name"\nprint()',
        'nimi = "$name"\nprint(f"Hei {nimi}!")',
        'node:JoinedStr call:print',
        'name',
        [(n,f'Hei {n}!') for n in ['Aino','Eeli','Mila']],
    )
    series(
        'Kaksi desimaalia',
        'Tallenna hinta $n ja tulosta se kahdella desimaalilla f-merkkijonon :.2f-muotoilulla.',
        'f"{hinta:.2f}" lisää tarvittaessa loppunollan.',
        'hinta = $n\nprint()',
        'hinta = $n\nprint(f"{hinta:.2f}")',
        'node:JoinedStr call:print',
        'n',
        [(n,f'{n:.2f}') for n in [2.5,4,3.126,0.2]],
    )

    section(4,6,'lisaa-rakenteista','Lisää merkkijonoista ja listoista','''Tekstin ja listan työkalut

Merkkijonon split() jakaa tekstin osiin. Oletusarvoisesti jako tehdään välilyönneistä. Jos erotin on pilkku, käytä split(","). join yhdistää tekstilistan: "-".join(["a", "b"]) tuottaa a-b. upper muuttaa kirjaimet isoiksi ja lower pieniksi. strip poistaa ylimääräiset välit ja rivinvaihdot alusta ja lopusta.

    sanat = "kissa koira".split()
    print(sanat)

Tuloste on ['kissa', 'koira']. Listan [1:3]-viipale antaa alkiot paikoista 1 ja 2. Tekstiä ei voi muuttaa paikallaan, mutta listan alkioita voi. replace tekee tekstistä uuden version vaihtamalla osan toiseksi.''')
    series(
        'Jaa teksti',
        'Jaa teksti "$text" välilyönneistä split-metodilla ja tulosta lista.',
        'split() palauttaa listan sanoista.',
        'teksti = "$text"\nprint()',
        'teksti = "$text"\nprint(teksti.split())',
        'method:split call:print',
        'text',
        [(t,t.split()) for t in ['kissa koira','yksi kaksi kolme','aamu ilta','punainen sininen vihreä','kuu tähti']],
    )
    series(
        'Yhdistä sanat',
        'Yhdistä lista $items yhdeksi tekstiksi yhdysviivoilla join-metodilla ja tulosta teksti.',
        '"-".join(sanat) laittaa viivan väleihin.',
        'sanat = $items\nprint()',
        'sanat = $items\nprint("-".join(sanat))',
        'node:List method:join call:print',
        'items',
        [(x,'-'.join(x)) for x in [['a','b','c'],['kuu','tähti'],['1','2','3'],['punainen','sini'],['x','y']]],
    )
    series(
        'Isot kirjaimet',
        'Muuta sana $word isoiksi kirjaimiksi upper-metodilla ja tulosta tulos.',
        'sana.upper() palauttaa uuden tekstin.',
        'sana = "$word"\nprint()',
        'sana = "$word"\nprint(sana.upper())',
        'method:upper call:print',
        'word',
        [(w,w.upper()) for w in ['kissa','sade','metsä','pallo']],
    )
    series(
        'Vaihda osa tekstistä',
        'Korvaa tekstissä "$text" sana $old sanalla $new replace-metodilla ja tulosta tulos.',
        'replace(vanha, uusi) palauttaa muutetun tekstin.',
        'teksti = "$text"\nprint()',
        'teksti = "$text"\nprint(teksti.replace("$old", "$new"))',
        'method:replace call:print',
        'text old new',
        [(t,o,n,t.replace(o,n)) for t,o,n in [('punainen pallo','punainen','sininen'),('kissa nukkuu','kissa','koira'),('a b a','a','c'),('hei Aino','Aino','Eeli')]],
    )
    series(
        'Listan viipale',
        'Tulosta listasta $items alkiot indeksistä $a ennen indeksiä $b viipaleella.',
        'Viipale [a:b] ottaa alkiot ennen loppurajaa.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint(luvut[$a:$b])',
        'node:List node:Slice call:print',
        'items a b',
        [(items,a,b,items[a:b]) for items,a,b in [([1,2,3,4],1,3),([5,6,7,8],0,2),([2,4,6,8,10],2,5),([9,8,7,6],1,4)]],
    )

    section(5,1,'lisaa-listoista','Lisää listoista','''Järjestäminen ja listat listassa

sort järjestää listan paikallaan pienimmästä suurimpaan. sorted palauttaa uuden järjestetyn listan. reverse kääntää järjestyksen. count kertoo montako kertaa arvo esiintyy ja index ensimmäisen sijainnin. remove poistaa ensimmäisen valitun arvon.

    luvut = [7, 2, 4]
    luvut.sort()
    print(luvut)

Tulos on [2, 4, 7]. Sisäkkäinen lista voi kuvata ruudukkoa. ruudukko[1][0] tarkoittaa toisen rivin ensimmäistä alkiota: ensimmäiset hakasulut valitsevat rivin, toiset sarakkeen.''')
    for name,verb,fn in [('sort','Järjestä',lambda x:sorted(x)),('reverse','Käännä',lambda x:list(reversed(x)))]:
        series(
            verb+' lista',
            f'{verb} lista $items käyttäen {name}-metodia ja tulosta lista.',
            f'luvut.{name}() muuttaa listaa.',
            'luvut = $items\n\nprint(luvut)',
            f'luvut = $items\nluvut.{name}()\nprint(luvut)',
            f'node:List method:{name} call:print',
            'items',
            [(items,fn(items)) for items in [[7,2,4],[9,1,6],[3,5,2,8],[8,2,4,1]]],
        )
    series(
        'Laske esiintymät',
        'Laske, montako kertaa $n esiintyy listassa $items count-metodilla ja tulosta lukumäärä.',
        'luvut.count(arvo) palauttaa määrän.',
        'luvut = $items\nprint()',
        'luvut = $items\nprint(luvut.count($n))',
        'node:List method:count call:print',
        'items n',
        [(items,n,items.count(n)) for items,n in [([1,2,1],1),([2,3,2,2],2),([4,5,6],7),([8,8,1,8],8),([2,4,4,6],4)]],
    )
    series(
        'Poista arvo',
        'Poista listasta $items ensimmäinen arvo $n remove-metodilla ja tulosta lista.',
        'remove(arvo) poistaa arvon, ei indeksiä.',
        'luvut = $items\n\nprint(luvut)',
        'luvut = $items\nluvut.remove($n)\nprint(luvut)',
        'node:List method:remove call:print',
        'items n',
        [(items,n,items[:items.index(n)]+items[items.index(n)+1:]) for items,n in [([1,2,1],1),([4,3,2],3),([7,5,7],7),([8,9,0],0)]],
    )
    series(
        'Ruudukon alkio',
        'Luo ruudukko $items. Tulosta rivin $r sarakkeen $n arvo kahdella indeksoinnilla. Indeksit alkavat nollasta.',
        'ruudukko[rivi][sarake] valitsee yhden solun.',
        'ruudukko = $items\nprint()',
        'ruudukko = $items\nprint(ruudukko[$r][$n])',
        'node:List node:Subscript call:print',
        'items r n',
        [(items,r,n,items[r][n]) for items,r,n in [([[1,2],[3,4]],1,0),([[5,6],[7,8]],0,1),([[1,3,5],[2,4,6]],1,2),([[9,8],[7,6]],0,0)]],
    )

    section(5,2,'viittaukset','Viittaukset','''Kaksi nimeä, sama lista

Kun kirjoitat b = a ja a on lista, b viittaa samaan listaan. Jos muutat listaa b:n kautta, muutos näkyy myös a:n kautta. Se on kuin kaksi nimilappua samassa laatikossa.

    a = [1, 2]
    b = a
    b.append(3)
    print(a)

Tuloste on [1, 2, 3]. Jos haluat oman erillisen listan, käytä a.copy() tai a[:]. Kopion muuttaminen ei muuta alkuperäistä tavallisen, yksitasoisen listan tapauksessa. is vertaa, ovatko kyseessä sama olio, kun == vertaa sisältöä. Funktio voi muuttaa lista-parametria, koska se saa viittauksen samaan listaan.''')
    series(
        'Sama lista',
        'Luo lista a = $items, aseta b viittaamaan a:han, lisää b:hen $n append-metodilla ja tulosta a.',
        'b = a tekee toisen nimen samalle listalle.',
        'a = $items\nb = \n\nprint(a)',
        'a = $items\nb = a\nb.append($n)\nprint(a)',
        'node:List node:Assign method:append call:print',
        'items n',
        [(x,n,x+[n]) for x,n in [([1,2],3),([4,6],8),([7],9),([0,5],2),([10,20],30),([2,4],6)]],
    )
    series(
        'Erillinen kopio',
        'Luo lista a = $items. Tee b:stä erillinen kopio copy-metodilla. Lisää b:hen $n ja tulosta a ja b omille riveilleen.',
        'b = a.copy() tekee uuden listan.',
        'a = $items\nb = \n\nprint(a)\nprint(b)',
        'a = $items\nb = a.copy()\nb.append($n)\nprint(a)\nprint(b)',
        'node:List method:copy method:append call:print',
        'items n',
        [(x,n,f'{x}\n{x+[n]}') for x,n in [([1,2],3),([5],7),([4,9],0),([8,6],2),([10,20],30),([3,3],4)]],
    )
    series(
        'Muutos funktion kautta',
        'Määrittele funktio lisaa, joka ottaa listan ja lisää siihen luvun $n append-metodilla. Kutsu listalla $items ja tulosta sama lista.',
        'Funktion lista-parametri viittaa kutsussa annettuun listaan.',
        'def lisaa(lista):\n    pass\nluvut = $items\nlisaa(luvut)\nprint(luvut)',
        'def lisaa(lista):\n    lista.append($n)\nluvut = $items\nlisaa(luvut)\nprint(luvut)',
        'function:lisaa call:lisaa method:append call:print',
        'items n',
        [(x,n,x+[n]) for x,n in [([1],2),([10,20],30),([5,6],7),([2,4],8),([0,1],3),([9,8],7)]],
    )

    section(5,3,'dictionary','Sanakirja','''Avain ja arvo

Sanakirja eli dict yhdistää avaimen ja arvon, kuin nimilappu yhdistyy tietoon. Aaltosulkujen sisällä avain ja arvo erotetaan kaksoispisteellä. Parit erotetaan pilkuilla.

    pisteet = {"Aino": 5, "Eeli": 8}
    print(pisteet["Aino"])

Tuloste on 5. Voit lisätä tai muuttaa arvon kirjoittamalla pisteet["Aino"] = 7. get hakee arvon turvallisesti: pisteet.get("Mila", 0) antaa 0, jos nimeä ei ole. in tarkistaa avaimen olemassaolon. items() antaa avain-arvoparit ja values() pelkät arvot. Sanakirjasta voi laskea kaikkien arvojen summan sum-funktiolla.''')
    series(
        'Hae avaimella',
        'Luo sanakirja $data ja tulosta avaimen $key arvo hakasuluilla.',
        'Kirjoita sanakirja["avain"].',
        'tiedot = $data\nprint()',
        'tiedot = $data\nprint(tiedot["$key"])',
        'node:Dict node:Subscript call:print',
        'data key',
        [(d,k,d[k]) for d,k in [({'Aino':5,'Eeli':8},'Aino'),({'kissa':2,'koira':4},'koira'),({'omena':3,'banaani':6},'omena'),({'a':1,'b':2},'b'),({'punainen':9,'sininen':7},'sininen')]],
    )
    series(
        'Lisää tietoa',
        'Luo sanakirja $data. Lisää avain $key ja arvo $n, tulosta sanakirja.',
        'tiedot["avain"] = arvo lisää parin.',
        'tiedot = $data\n\nprint(tiedot)',
        'tiedot = $data\ntiedot["$key"] = $n\nprint(tiedot)',
        'node:Dict node:Subscript node:Assign call:print',
        'data key n',
        [(d,k,n,{**d,k:n}) for d,k,n in [({'a':1},'b',2),({'Aino':4},'Eeli',6),({'kissa':2},'koira',3),({'omena':5},'luumu',2),({'pisteet':1},'pisteet',8)]],
    )
    series(
        'Turvallinen haku',
        'Luo sanakirja $data. Hae avaimen $key arvo get-metodilla, oletusarvoksi 0. Tulosta tulos.',
        'tiedot.get("avain", 0) palauttaa arvon tai nollan.',
        'tiedot = $data\nprint()',
        'tiedot = $data\nprint(tiedot.get("$key", 0))',
        'node:Dict method:get call:print',
        'data key',
        [(d,k,d.get(k,0)) for d,k in [({'a':3},'a'),({'a':3},'b'),({'Aino':5},'Eeli'),({'omena':4},'omena'),({'kissa':2},'koira')]],
    )
    series(
        'Avain olemassa',
        'Tulosta True tai False sen mukaan, löytyykö avain $key sanakirjasta $data. Käytä in-sanaa.',
        '"avain" in tiedot tarkistaa avaimet.',
        'tiedot = $data\nprint()',
        'tiedot = $data\nprint("$key" in tiedot)',
        'node:Dict operator:In call:print',
        'data key',
        [(d,k,k in d) for d,k in [({'a':1},'a'),({'a':1},'b'),({'koira':3},'kissa'),({'omena':2},'omena'),({'pallo':4},'naru')]],
    )
    series(
        'Tulosta parit',
        'Käy sanakirja $data läpi for-silmukalla ja items-metodilla. Tulosta avain ja arvo samalla rivillä.',
        'for avain, arvo in tiedot.items(): antaa molemmat.',
        'tiedot = $data\nfor avain, arvo in tiedot.items():\n    pass',
        'tiedot = $data\nfor avain, arvo in tiedot.items():\n    print(avain, arvo)',
        'node:Dict for method:items call:print',
        'data',
        [(d,'\n'.join(f'{k} {x}' for k,x in d.items())) for d in [{'a':1,'b':2},{'Aino':5,'Mila':7},{'kissa':2,'koira':3},{'x':4,'y':8}]],
    )
    series(
        'Arvojen summa',
        'Laske sanakirjan $data kaikkien arvojen summa values-metodilla ja sum-funktiolla. Tulosta tulos.',
        'sum(tiedot.values()) laskee arvot yhteen.',
        'tiedot = $data\nprint()',
        'tiedot = $data\nprint(sum(tiedot.values()))',
        'node:Dict method:values call:sum call:print',
        'data',
        [(d,sum(d.values())) for d in [{'a':1,'b':4},{'puna':3,'sini':5},{'Aino':8,'Eeli':6},{'x':2,'y':3,'z':4}]],
    )

    section(5,4,'tuple','Tuple','''Muuttumaton kokoelma

Tuple on listan kaltainen järjestetty kokoelma, jonka alkiot eivät muutu. Se kirjoitetaan usein tavallisiin sulkuihin pilkuilla eroteltuna. Sopii esimerkiksi pisteen koordinaateiksi (x, y). x kertoo vaakasijainnin ja y pystysijainnin.

    piste = (3, 5)
    x, y = piste
    print(x, y)

Alkioiden purkaminen sijoittaa arvot eri muuttujiin. Indeksointi toimii kuin listassa. Funktio voi palauttaa kaksi tietoa tuplena: return summa, erotus. Yhden alkion tuple vaatii pilkun: (5,).''')
    series(
        'Koordinaatin osa',
        'Luo tuple ($x, $y) ja tulosta alkio indeksistä $i.',
        'Ensimmäinen alkio on piste[0].',
        'piste = ($x, $y)\nprint()',
        'piste = ($x, $y)\nprint(piste[$i])',
        'node:Tuple node:Subscript call:print',
        'x y i',
        [(x,y,i,(x,y)[i]) for x,y,i in [(2,4,0),(5,8,1),(7,2,0),(9,10,1),(3,6,-1)]],
    )
    series(
        'Pura tuple',
        'Luo tuple ($x, $y), pura arvot muuttujiin x ja y ja tulosta niiden summa.',
        'x, y = piste antaa alkioille nimet.',
        'piste = ($x, $y)\nx, y = \nprint()',
        'piste = ($x,$y)\nx,y = piste\nprint(x+y)',
        'node:Tuple node:Assign operator:Add call:print',
        'x y',
        [(x,y,x+y) for x,y in [(2,3),(4,6),(5,9),(7,2),(10,12)]],
    )
    series(
        'Kaksi paluuarvoa',
        'Määrittele funktio laskut, joka palauttaa kahden luvun summan ja erotuksen tuplena. Tulosta kutsun tulos luvuilla $a ja $b.',
        'return a + b, a - b palauttaa tuplen.',
        'def laskut(a,b):\n    pass\nprint()',
        'def laskut(a,b):\n    return a+b, a-b\nprint(laskut($a,$b))',
        'function:laskut call:laskut return node:Tuple operator:Add operator:Sub call:print',
        'a b',
        [(x,y,(x+y,x-y)) for x,y in [(5,2),(8,3),(10,6),(4,7),(20,11)]],
    )

    section(6,1,'tiedostojen-lukeminen','Tiedostojen lukeminen','''Luetaan tekstitiedostoa

Tiedosto on nimetty pala tietoa, joka säilyy levyssä. open("nimi.txt") avaa tiedoston. with-rakenne sulkee sen automaattisesti osan lopussa. Koodipaja luo harjoituksen tiedostot joka kerralla omaan harjoituskansioon.

    with open("tieto.txt", encoding="utf-8") as tiedosto:
        teksti = tiedosto.read()
        print(teksti.strip())

read lukee kaiken sisällön. strip poistaa alusta ja lopusta tyhjiä merkkejä, kuten rivinvaihdon. for rivi in tiedosto käy tiedoston läpi rivi kerrallaan. Jos rivillä on luku, int(rivi.strip()) muuttaa sen kokonaisluvuksi. split(",") erottaa pilkuilla jaetut tiedot.''')
    series(
        'Lue koko tiedosto',
        'Harjoitustiedostossa tieto.txt on teksti $word. Avaa se with open -rakenteella, lue read-metodilla ja tulosta teksti ilman loppurivinvaihtoa.',
        'read().strip() poistaa loppurivinvaihdon.',
        'with open("tieto.txt", encoding="utf-8") as tiedosto:\n    pass',
        'with open("tieto.txt", encoding="utf-8") as tiedosto:\n    print(tiedosto.read().strip())',
        'node:With call:open method:read method:strip call:print',
        'word',
        [(w,w) for w in ['Hei','Omena','Kissa','Metsä','Lumi','Python']],
        files={'tieto.txt':'$word\n'},
    )
    series(
        'Rivit yksitellen',
        'Tiedostossa sanat.txt on rivit $a ja $b. Lue tiedosto with-rakenteella ja tulosta rivit for-silmukalla ilman ylimääräisiä tyhjiä rivejä.',
        'rivi.strip() poistaa rivinvaihdon.',
        'with open("sanat.txt", encoding="utf-8") as tiedosto:\n    for rivi in tiedosto:\n        pass',
        'with open("sanat.txt", encoding="utf-8") as tiedosto:\n    for rivi in tiedosto:\n        print(rivi.strip())',
        'node:With call:open for method:strip call:print',
        'a b',
        [(a,b,f'{a}\n{b}') for a,b in [('kissa','koira'),('aamu','ilta'),('pallo','naru'),('A','B'),('omena','luumu')]],
        files={'sanat.txt':'$a\n$b\n'},
    )
    series(
        'Lukujen summa tiedostosta',
        'Tiedoston luvut.txt kolmella rivillä on luvut $a, $b ja $d. Lue jokainen luku int-funktiolla ja laske summa for-silmukassa. Tulosta summa.',
        'Aloita summa nollasta ennen with-rakennetta.',
        'summa = 0\nwith open("luvut.txt") as tiedosto:\n    for rivi in tiedosto:\n        pass\nprint(summa)',
        'summa = 0\nwith open("luvut.txt") as tiedosto:\n    for rivi in tiedosto:\n        summa += int(rivi.strip())\nprint(summa)',
        'node:With call:open for call:int operator:Add call:print',
        'a b d',
        [(x,y,z,x+y+z) for x,y,z in [(1,2,3),(5,6,7),(3,8,1),(10,20,30),(9,1,5),(2,4,8)]],
        files={'luvut.txt':'$a\n$b\n$d\n'},
    )
    series(
        'Pilkuilla erotetut tiedot',
        'Tiedostossa tiedot.txt on rivi $name,$n. Lue se, jaa pilkusta split-metodilla ja tulosta nimi ja luku omille riveilleen.',
        'read().strip().split(",") tekee listan.',
        'with open("tiedot.txt", encoding="utf-8") as tiedosto:\n    osat = \nprint()\nprint()',
        'with open("tiedot.txt", encoding="utf-8") as tiedosto:\n    osat = tiedosto.read().strip().split(",")\nprint(osat[0])\nprint(osat[1])',
        'node:With call:open method:split node:Subscript call:print',
        'name n',
        [(x,n,f'{x}\n{n}') for x,n in [('Aino',8),('Mila',10),('Eeli',7),('Olli',12),('Lumi',9)]],
        files={'tiedot.txt':'$name,$n\n'},
    )
    series(
        'Laske tiedoston rivit',
        'Tiedoston sanat.txt riveillä on $a, $b ja $d. Laske rivien määrä for-silmukalla, kasvata laskuria ja tulosta määrä.',
        'Aloita laskuri nollasta, lisää yksi jokaisesta rivistä.',
        'maara = 0\nwith open("sanat.txt", encoding="utf-8") as tiedosto:\n    for rivi in tiedosto:\n        pass\nprint(maara)',
        'maara = 0\nwith open("sanat.txt", encoding="utf-8") as tiedosto:\n    for rivi in tiedosto:\n        maara += 1\nprint(maara)',
        'node:With call:open for operator:Add call:print',
        'a b d',
        [(x,y,z,3) for x,y,z in [('a','b','c'),('kissa','koira','lintu'),('kuu','tähti','aurinko'),('1','2','3')]],
        files={'sanat.txt':'$a\n$b\n$d\n'},
    )

    section(6,2,'tiedostojen-kirjoittaminen','Tiedostojen kirjoittaminen','''Kirjoita tietoa levylle

open("tulos.txt", "w") avaa tiedoston kirjoittamista varten. w tarkoittaa uutta sisältöä: vanha sisältö korvataan. a tarkoittaa lisää tiedoston loppuun. write kirjoittaa tekstin tiedostoon. Se ei lisää rivinvaihtoa automaattisesti; merkit \\n tarkoittavat rivinvaihtoa.

    with open("tulos.txt", "w", encoding="utf-8") as tiedosto:
        tiedosto.write("Hei\\n")

Tiedostoon tallentuu Hei ja rivinvaihto. Tuloste ruudulla ja tiedoston sisältö ovat eri asioita. Koodipaja tarkistaa näissä tehtävissä myös tiedoston sisällön. Kun with-osa päättyy, tiedosto suljetaan ja tieto tallentuu. str muuttaa luvun tekstiksi ennen kirjoittamista.''')
    series(
        'Kirjoita sana',
        'Kirjoita teksti $word ja rivinvaihto tiedostoon tulos.txt with open -rakenteella, w-tilassa ja write-metodilla. Tulosta Valmis.',
        'write("teksti\\n") kirjoittaa tekstin ja rivinvaihdon.',
        'with open("tulos.txt", "w", encoding="utf-8") as tiedosto:\n    pass\nprint("Valmis")',
        'with open("tulos.txt", "w", encoding="utf-8") as tiedosto:\n    tiedosto.write("$word\\n")\nprint("Valmis")',
        'node:With call:open method:write call:print',
        'word',
        [(w,'Valmis') for w in ['Hei','Omena','Kissa','Lumi','Aurinko','Valmis','Metsä']],
        expected_files={'tulos.txt':'$word\n'},
    )
    series(
        'Lisää loppuun',
        'Tiedostossa loki.txt on valmiina rivi $a. Lisää loppuun rivi $b (ja rivinvaihto) a-tilassa with-rakenteella ja write-metodilla. Tulosta Valmis.',
        'a-tila säilyttää vanhan sisällön.',
        'with open("loki.txt", "a", encoding="utf-8") as tiedosto:\n    pass\nprint("Valmis")',
        'with open("loki.txt", "a", encoding="utf-8") as tiedosto:\n    tiedosto.write("$b\\n")\nprint("Valmis")',
        'node:With call:open method:write call:print',
        'a b',
        [(a,b,'Valmis') for a,b in [('aamu','ilta'),('yksi','kaksi'),('kissa','koira'),('puna','sini'),('A','B'),('1','2')]],
        files={'loki.txt':'$a\n'},
        expected_files={'loki.txt':'$a\n$b\n'},
    )
    series(
        'Kirjoita luvut',
        'Kirjoita listan $items luvut tiedostoon luvut.txt kukin omalle rivilleen for-silmukalla, str-funktiolla ja write-metodilla. Tulosta Valmis.',
        'write(str(luku) + "\\n") kirjoittaa yhden rivin.',
        'luvut = $items\nwith open("luvut.txt", "w") as tiedosto:\n    for luku in luvut:\n        pass\nprint("Valmis")',
        'luvut = $items\nwith open("luvut.txt", "w") as tiedosto:\n    for luku in luvut:\n        tiedosto.write(str(luku) + "\\n")\nprint("Valmis")',
        'node:With for call:open method:write call:str call:print',
        'items contents',
        [(items,'\n'.join(map(str,items))+'\n','Valmis') for items in [[1,2,3],[4,6,8],[10,20],[3,2,1],[8,9,10],[0,5,9]]],
        expected_files={'luvut.txt':'$contents'},
    )

    section(6,3,'virheet','Virhetilanteisiin varautuminen','''Virheestä takaisin ohjelmaan

Virhe voi sattua, jos käyttäjä antaa tekstin luvun sijasta tai tiedostoa ei löydy. try-osassa kokeillaan ohjetta. except-osassa kerrotaan, mitä tehdään tietyn virheen sattuessa.

    try:
        luku = int(input())
        print(luku)
    except ValueError:
        print("Tarvitsen luvun")

Jos syöte on 5, näkyy 5. Jos syöte on kissa, int ei pysty muuttamaan sitä luvuksi ja except ValueError suoritetaan. ZeroDivisionError syntyy nollalla jaettaessa. FileNotFoundError syntyy, jos tiedostoa ei ole. Tarkka virheen nimi auttaa käsittelemään juuri oikeaa ongelmaa.''')
    series(
        'Turvallinen luku',
        'Lue syöte $word. Käytä try/except ValueError -rakennetta. Tulosta kokonaisluku tai virhetilanteessa Ei luku.',
        'int voi aiheuttaa ValueError-virheen.',
        'try:\n    luku = int(input())\n    print(luku)\nexcept ValueError:\n    pass',
        'try:\n    luku = int(input())\n    print(luku)\nexcept ValueError:\n    print("Ei luku")',
        'node:Try node:ExceptHandler call:input call:int call:print',
        'word',
        [(w,w if w.isdigit() else 'Ei luku') for w in ['7','kissa','12','2.5','0','koira']],
        input='$word\n',
    )
    series(
        'Jako turvallisesti',
        'Jaa luku $a luvulla $b try-rakenteessa. Tulosta tulos tai ZeroDivisionError-virhetilanteessa Ei voi jakaa.',
        'Nollalla jakaminen aiheuttaa ZeroDivisionError-virheen.',
        'try:\n    print()\nexcept ZeroDivisionError:\n    pass',
        'try:\n    print($a / $b)\nexcept ZeroDivisionError:\n    print("Ei voi jakaa")',
        'node:Try node:ExceptHandler operator:Div call:print',
        'a b',
        [(x,y,x/y if y else 'Ei voi jakaa') for x,y in [(12,3),(6,0),(10,2),(5,0),(9,3)]],
    )

    section(6,4,'muuttujien-nakyvyys','Paikalliset ja globaalit muuttujat','''Muuttujan oma alue

Funktion sisällä luotu muuttuja on paikallinen. Se kuuluu vain kyseiseen funktioon. Funktion ulkopuolella luotu muuttuja on globaali. Kaksi samannimistä paikallista ja globaalia muuttujaa voivat sisältää eri arvot.

    luku = 2
    def nayta():
        luku = 5
        print(luku)
    nayta()
    print(luku)

Tulokset 5 ja 2. Funktion sisäinen luku ei muuttanut ulkoista. Parametritkin ovat paikallisia. Usein on selkeintä palauttaa uusi arvo return-sanalla ja tallentaa se funktion ulkopuolella.''')
    series(
        'Paikallinen arvo',
        'Aseta ulkopuolinen luku arvoksi $a. Luo funktio nayta, joka asettaa oman luku-muuttujan arvoksi $b ja tulostaa sen. Kutsu funktiota ja tulosta ulkopuolinen luku.',
        'Funktion sisennys rajaa paikallisen muuttujan.',
        'luku = $a\ndef nayta():\n    pass\nnayta()\nprint(luku)',
        'luku = $a\ndef nayta():\n    luku = $b\n    print(luku)\nnayta()\nprint(luku)',
        'function:nayta call:nayta node:Assign call:print',
        'a b',
        [(x,y,f'{y}\n{x}') for x,y in [(2,5),(7,1),(10,20),(4,8)]],
    )

    section(7,1,'moduulit','Moduulit','''Valmiit työkalut

Moduuli on kokoelma valmiita Python-ohjeita. import ottaa moduulin käyttöön. math sisältää matematiikan apuvälineitä. math.sqrt laskee neliöjuuren: neliöjuuri on luku, joka itse itsellään kerrottuna antaa alkuperäisen luvun. 4 * 4 = 16, joten neliöjuuri 16:sta on 4.

    import math
    print(math.sqrt(16))

Tulos on 4.0. math.ceil pyöristää ylöspäin seuraavaan kokonaislukuun ja math.floor alaspäin. Esimerkiksi 3.2 → 4 (ceil) tai 3 (floor). Moduulin nimi ja sen funktion nimi erotetaan pisteellä.''')
    series(
        'Neliöjuuri',
        'Tuo math-moduuli ja tulosta luvun $n neliöjuuri sqrt-funktiolla.',
        'import math ja math.sqrt(luku).',
        'import math\nprint()',
        'import math\nprint(math.sqrt($n))',
        'import:math method:sqrt call:print',
        'n',
        [(n,n**0.5) for n in [4,9,16,25,36]],
    )
    import math
    for method,verb,fn in [('ceil','ylöspäin',math.ceil),('floor','alaspäin',math.floor)]:
        series(
            'Pyöristys '+verb,
            f'Tuo math-moduuli ja pyöristä luku $n {verb} kokonaisluvuksi {method}-funktiolla. Tulosta tulos.',
            f'math.{method}(luku) palauttaa kokonaisluvun.',
            'import math\nprint()',
            f'import math\nprint(math.{method}($n))',
            f'import:math method:{method} call:print',
            'n',
            [(n,fn(n)) for n in [2.3,5.7,8.0]],
        )

    section(7,2,'satunnaisuus','Satunnaisuus','''Satunnaiset valinnat

random-moduuli tekee satunnaisia valintoja. randint(a, b) arpoo kokonaisluvun a:n ja b:n väliltä, molemmat rajat mukaan lukien. choice valitsee yhden alkion listasta. seed määrää aloitustilan, jotta harjoituksessa saadaan sama tulos joka kerralla. Ajattele sitä yhteisenä arpajan lähtöasetuksena; tavallisessa pelissä seed-komentoa ei yleensä käytetä ennen jokaista arpaa.

    import random
    random.seed(1)
    print(random.randint(1, 6))

Tuloksena on 2. Ilman samaa seed-arvoa tulos voi olla mikä tahansa 1–6. Satunnaisesti ei tarkoita, että kaikki tulokset näkyisivät vuorotellen.''')
    import random
    series(
        'Arvo noppa',
        'Tuo random, aseta seed($seed), arvo randint-funktiolla luku 1–$n ja tulosta se.',
        'seed asetetaan ennen randint-kutsua.',
        'import random\nrandom.seed($seed)\nprint()',
        'import random\nrandom.seed($seed)\nprint(random.randint(1,$n))',
        'import:random method:seed method:randint call:print',
        'seed n',
        [(x,n,random.Random(x).randint(1,n)) for x,n in [(1,6),(2,6),(3,10),(4,6),(5,20),(6,10)]],
    )
    series(
        'Arvo listalta',
        'Aseta random.seed($seed). Valitse choice-funktiolla yksi alkio listasta $items ja tulosta se.',
        'random.choice(lista) valitsee yhden alkion.',
        'import random\nrandom.seed($seed)\nlista = $items\nprint()',
        'import random\nrandom.seed($seed)\nlista = $items\nprint(random.choice(lista))',
        'import:random method:seed method:choice call:print',
        'seed items',
        [(seed,items,random.Random(seed).choice(items)) for seed,items in [(1,['kissa','koira','lintu']),(2,['puna','sini','vihreä']),(3,[1,2,3]),(4,['a','b','c']),(5,[10,20,30])]],
    )
    series(
        'Kaksi arpaa',
        'Aseta random.seed($seed). Arvo kaksi lukua väliltä 1–$n randint-funktiolla ja tulosta niiden summa.',
        'Kutsu randint kahdesti seedin jälkeen.',
        'import random\nrandom.seed($seed)\na = random.randint(1,$n)\nb = random.randint(1,$n)\nprint()',
        'import random\nrandom.seed($seed)\na = random.randint(1,$n)\nb = random.randint(1,$n)\nprint(a+b)',
        'import:random method:seed method:randint operator:Add call:print',
        'seed n',
        [(seed,n,sum(r.randint(1,n) for _ in range(2))) for seed,n in [(7,6),(8,6),(9,10),(10,6)] for r in [random.Random(seed)]],
    )

    section(7,3,'ajanhetket','Aikojen käsittely','''Päivämäärät ja päivien määrä

datetime-moduuli auttaa käsittelemään päivämääriä. date(vuosi, kuukausi, päivä) muodostaa päivämäärän. timedelta(days=3) tarkoittaa kolmen päivän pituista aikaa. Voit lisätä sen päivämäärään, tai vähentää kaksi päivämäärää ja tutkia tuloksen days-ominaisuutta.

    from datetime import date, timedelta
    alku = date(2026, 1, 10)
    print(alku + timedelta(days=3))

Tulos on 2026-01-13. Python huolehtii kuukausien pituuksista. Päivämäärän tulostusmuoto on vuosi-kuukausi-päivä. date-olion year, month ja day ovat sen eri osat.''')
    from datetime import date, timedelta
    series(
        'Päiviä eteenpäin',
        'Luo päivämäärä 2026-$month-$day date-funktiolla. Lisää $n päivää timedelta-funktiolla ja tulosta uusi päivämäärä.',
        'timedelta(days=...) kuvaa päivien määrää.',
        'from datetime import date, timedelta\nalku = date(2026,$month,$day)\nprint()',
        'from datetime import date, timedelta\nalku = date(2026,$month,$day)\nprint(alku + timedelta(days=$n))',
        'import:datetime call:date call:timedelta operator:Add call:print',
        'month day n',
        [(m,d,n,date(2026,m,d)+timedelta(days=n)) for m,d,n in [(1,10,3),(1,30,3),(2,27,2),(6,15,7),(12,30,3)]],
    )
    series(
        'Päivien erotus',
        'Laske päivien määrä 2026-01-$a ja 2026-01-$b välillä vähentämällä date-oliot ja tulosta .days.',
        '(loppu - alku).days antaa päivien lukumäärän.',
        'from datetime import date\nalku = date(2026,1,$a)\nloppu = date(2026,1,$b)\nprint()',
        'from datetime import date\nalku = date(2026,1,$a)\nloppu = date(2026,1,$b)\nprint((loppu-alku).days)',
        'import:datetime call:date operator:Sub attribute:days call:print',
        'a b',
        [(a,b,b-a) for a,b in [(1,5),(3,10),(12,15),(10,20),(7,7)]],
    )

    section(7,4,'datan-kasittely','Datan käsittely','''Tietojen tallennusmuodot

CSV-tiedostossa tiedot erotetaan yleensä pilkuilla. Ensimmäinen rivi voi olla otsikko. csv.reader tekee tekstitiedoston riveistä kenttälistoja. JSON on muoto, jossa voi tallentaa esimerkiksi listoja ja sanakirjoja. json.loads muuttaa JSON-tekstin Python-tiedoksi, json.dumps tekee päinvastoin.

    import json
    tiedot = json.loads('{"nimi": "Aino", "pisteet": 5}')
    print(tiedot["pisteet"])

Tuloste on 5. JSON käyttää teksteissä kaksinkertaisia lainausmerkkejä. Pythonin sanakirja ja JSON-teksti ovat eri asioita, joten käytä muunnosfunktiota. CSV:n lukijan alkioita käsitellään listan tavoin: rivi[0] on ensimmäinen sarake.''')
    import json
    series(
        'JSON-haku',
        'Muunna JSON-teksti $json sanakirjaksi json.loads-funktiolla ja tulosta avaimen $key arvo.',
        'json.loads(teksti) palauttaa sanakirjan.',
        'import json\nteksti = \'$json\'\nprint()',
        'import json\nteksti = \'$json\'\ntiedot = json.loads(teksti)\nprint(tiedot["$key"])',
        'import:json method:loads node:Subscript call:print',
        'json key',
        [(json.dumps(d,ensure_ascii=False),k,d[k]) for d,k in [({'nimi':'Aino','pisteet':5},'pisteet'),({'nimi':'Eeli','ika':9},'nimi'),({'puna':3,'sini':4},'sini'),({'x':7,'y':9},'x'),({'kissa':2,'koira':3},'koira')]],
    )
    series(
        'JSON-lista',
        'Muunna JSON-teksti $text listaksi json.loads-funktiolla. Laske listan summa sum-funktiolla ja tulosta se.',
        'JSON-lista muuttuu tavalliseksi Python-listaksi.',
        'import json\nteksti = "$text"\nprint()',
        'import json\nteksti = "$text"\nluvut = json.loads(teksti)\nprint(sum(luvut))',
        'import:json method:loads call:sum call:print',
        'text',
        [(json.dumps(items),sum(items)) for items in [[1,2,3],[4,7,9],[10,20,30],[3,5,7],[2,4,6]]],
    )
    series(
        'CSV-rivi',
        'Tiedostossa tiedot.csv on rivi $name,$n. Lue se csv.reader-funktiolla ja for-silmukalla. Tulosta kentät erikseen omille riveilleen.',
        'Lukija antaa yhden listan kutakin riviä kohti.',
        'import csv\nwith open("tiedot.csv", encoding="utf-8") as tiedosto:\n    for rivi in csv.reader(tiedosto):\n        pass',
        'import csv\nwith open("tiedot.csv", encoding="utf-8") as tiedosto:\n    for rivi in csv.reader(tiedosto):\n        print(rivi[0])\n        print(rivi[1])',
        'import:csv method:reader node:With for node:Subscript call:print',
        'name n',
        [(name,n,f'{name}\n{n}') for name,n in [('Aino',5),('Eeli',8),('Mila',7),('Olli',6),('Lumi',9)]],
        files={'tiedot.csv':'$name,$n\n'},
    )

    section(7,5,'omat-moduulit','Oman moduulin tekeminen','''Oma työkalupakki

Moduuli on tavallinen .py-tiedosto, jossa voi olla funktioita. Jos tiedoston nimi on laskut.py, sen voi tuoda komennolla import laskut. Koodipajan tehtävä antaa valmiin tiedoston harjoituskansioon. Python etsii paikallisia moduuleja ohjelman kansiosta.

    # laskut.py sisältää funktion tuplaa(luku)
    import laskut
    print(laskut.tuplaa(3))

Jos tuplaa palauttaa luku * 2, tulos on 6. from laskut import tuplaa tuo vain nimetyn funktion. __name__ == "__main__" -ehto auttaa erottamaan suoraan käynnistetyn ohjelman koodin moduulin tuonnista.''')
    series(
        'Kutsu oman moduulin funktiota',
        'Koodipajan laskut.py sisältää funktion tuplaa(luku), joka palauttaa kaksinkertaisen luvun. Tuo laskut-moduuli ja tulosta laskut.tuplaa($n).',
        'import laskut ja laskut.tuplaa(luku).',
        'import laskut\nprint()',
        'import laskut\nprint(laskut.tuplaa($n))',
        'import:laskut method:tuplaa call:print',
        'n',
        [(n,n*2) for n in [3,5,8,12]],
        files={'laskut.py':'def tuplaa(luku):\n    return luku * 2\n'},
    )

    section(7,6,'lisaa-pythonista','Lisää Pythonista','''Tutki Pythonin työkaluja

Pythonissa on paljon valmiita toimintoja. help näyttää ohjeita ja dir listaa olion nimiä. bool muuttaa arvon totuusarvoksi: tyhjä lista, tyhjä teksti ja nolla ovat epätosia. Muut tavalliset luvut ja ei-tyhjät kokoelmat ovat tosia. isinstance(arvo, tyyppi) kertoo, kuuluuko arvo tiettyyn tyyppiin.

    print(isinstance(3, int))
    print(bool([]))

Tulos on True ja False. Kun opit uuden työkalun, kokeile sitä pienellä ohjelmalla ennen isompaa tehtävää.''')
    series(
        'Tyyppitarkistus',
        'Tulosta, onko arvo $value kokonaisluku käyttämällä isinstance-funktiota ja int-tyyppiä.',
        'isinstance(arvo, int) palauttaa totuusarvon.',
        'print()',
        'print(isinstance($value, int))',
        'call:isinstance call:print',
        'value',
        [('3',True),('"3"',False),('2.5',False),('0',True)],
    )
    series(
        'Totuusarvoksi',
        'Tulosta arvon $value totuusarvo bool-funktiolla.',
        'Tyhjä kokoelma ja nolla ovat epätosia.',
        'print()',
        'print(bool($value))',
        'call:bool call:print',
        'value',
        [('[]',False),('[1]',True),('0',False),('"hei"',True)],
    )
