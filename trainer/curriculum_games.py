# SPDX-License-Identifier: CC-BY-NC-SA-4.0
"""Parts 13–14: small, testable Pygame and game-project steps."""


def populate(c):
    section, series = c.section, c.series
    section(13,1,'pygame-kayttoon','Pygame käyttöön','''Peliohjelman piirtoalue

Pygame on Pythonin pelikirjasto. import pygame ottaa sen käyttöön. Surface on piirtoalue eli pikseleistä koostuva kuva. Pikseli on pieni värillinen piste. Pygame käyttää koordinaatteja (x, y): x kasvaa oikealle, y alaspäin. Piirtoalueen koko on (leveys, korkeus). Ensimmäinen pikseli on (0, 0), viimeinen on esimerkiksi 20 × 10 -alueella (19, 9).

    import pygame
    kuva = pygame.Surface((20, 10))
    kuva.fill((255, 0, 0))
    print(kuva.get_size())
    print(kuva.get_at((0, 0))[:3])

Tulokset ovat (20, 10) ja (255, 0, 0). RGB-värin kolme lukua ovat punainen, vihreä ja sininen; 0 tarkoittaa ettei kyseistä väriä ole, 255 täyttä voimakkuutta. get_at lukee pikselin värin. [:3] jättää mahdollisen läpinäkyvyystiedon pois. Harjoituksissa piirretään pienille pinnoille ja tarkistetaan tulos tulostamalla mitat tai pikselin väri.''')
    series(
        'Luo piirtoalue',
        'Tuo pygame. Luo Surface-olio kooltaan $w × $h ja tulosta sen koko get_size-metodilla.',
        'pygame.Surface((leveys, korkeus)) saa koon tuplena.',
        'import pygame\nkuva = pygame.Surface(($w,$h))\nprint()',
        'import pygame\nkuva = pygame.Surface(($w,$h))\nprint(kuva.get_size())',
        'import:pygame method:Surface method:get_size call:print',
        'w h',
        [(w,h,(w,h)) for w,h in [(20,10),(40,30),(32,24),(16,16),(50,20)]],
    )
    series(
        'Täytä värillä',
        'Luo 20 × 20 Surface. Täytä se värillä ($r, $g, $b) fill-metodilla. Tulosta pikselin (0, 0) RGB-väri get_at-metodilla ja [:3]-viipaleella.',
        'kuva.fill((r,g,b)) värittää pinnan.',
        'import pygame\nkuva = pygame.Surface((20,20))\n\nprint()',
        'import pygame\nkuva = pygame.Surface((20,20))\nkuva.fill(($r,$g,$b))\nprint(kuva.get_at((0,0))[:3])',
        'import:pygame method:Surface method:fill method:get_at node:Slice call:print',
        'r g b',
        [(r,g,b,(r,g,b)) for r,g,b in [(255,0,0),(0,255,0),(0,0,255),(255,255,0),(100,150,200)]],
    )
    series(
        'Piirrä pikseli',
        'Luo 20 × 20 Surface ja aseta pikselin ($x, $y) väriksi (255, 255, 255) set_at-metodilla. Tulosta kyseisen pikselin RGB-väri get_at-metodilla.',
        'set_at((x,y), vari) muuttaa yhden pikselin.',
        'import pygame\nkuva = pygame.Surface((20,20))\n\nprint()',
        'import pygame\nkuva = pygame.Surface((20,20))\nkuva.set_at(($x,$y),(255,255,255))\nprint(kuva.get_at(($x,$y))[:3])',
        'import:pygame method:Surface method:set_at method:get_at call:print',
        'x y',
        [(x,y,(255,255,255)) for x,y in [(2,3),(5,7),(0,0),(19,19),(10,4)]],
    )
    section(13,2,'animaatio','Animaatio','''Liike syntyy pienistä askelista

Pelin hahmo liikkuu, kun sen sijaintia muutetaan joka kierroksella. pygame.Rect kuvaa suorakulmiota: Rect(x, y, leveys, korkeus). x ja y kertovat vasemman yläkulman sijainnin. move_ip(dx, dy) siirtää suorakulmiota paikallaan. Positiivinen x-askel vie oikealle, negatiivinen vasemmalle. Positiivinen y vie alas.

    import pygame
    hahmo = pygame.Rect(10, 5, 4, 4)
    hahmo.move_ip(3, 0)
    print(hahmo.x, hahmo.y)

Tulos on 13 5. Jos liike toistetaan kolmesti, x kasvaa kolmella joka kerralla. Animaatiossa ruutu piirretään uudelleen jokaisella kierroksella. pygame.draw.rect piirtää suorakulmion pinnalle; pygame.draw.circle piirtää ympyrän. Säde kertoo ympyrän keskipisteestä reunaan olevan matkan.''')
    series(
        'Siirrä hahmoa',
        'Luo pygame.Rect paikassa ($x, $y), koko 5 × 5. Siirrä sitä move_ip-metodilla ($dx, $dy) ja tulosta uudet x- ja y-arvot samalla rivillä.',
        'Siirtymä lisätään nykyiseen sijaintiin.',
        'import pygame\nhahmo = pygame.Rect($x,$y,5,5)\n\nprint()',
        'import pygame\nhahmo = pygame.Rect($x,$y,5,5)\nhahmo.move_ip($dx,$dy)\nprint(hahmo.x,hahmo.y)',
        'import:pygame method:Rect method:move_ip attribute:x attribute:y call:print',
        'x y dx dy',
        [(x,y,dx,dy,f'{x+dx} {y+dy}') for x,y,dx,dy in [(10,5,3,0),(5,5,-2,1),(0,0,4,6),(8,9,0,-3),(12,4,2,2)]],
    )
    series(
        'Useita askelia',
        'Luo pygame.Rect paikassa (0, 0), koko 5 × 5. Siirrä hahmoa $n kertaa oikealle $step pikseliä for-silmukalla ja move_ip-metodilla. Tulosta x.',
        'Siirto silmukan sisällä toistuu joka kierroksella.',
        'import pygame\nhahmo = pygame.Rect(0,0,5,5)\nfor i in range($n):\n    pass\nprint(hahmo.x)',
        'import pygame\nhahmo = pygame.Rect(0,0,5,5)\nfor i in range($n):\n    hahmo.move_ip($step,0)\nprint(hahmo.x)',
        'import:pygame method:Rect for call:range method:move_ip call:print',
        'n step',
        [(n,step,n*step) for n,step in [(3,2),(4,5),(5,3),(2,8),(6,2)]],
    )
    series(
        'Piirrä suorakulmio',
        'Luo 30 × 30 Surface. Piirrä pygame.draw.rect-funktiolla punainen 5 × 5 suorakulmio paikalle ($x, $y). Tulosta sen vasemman yläkulman pikselin RGB-väri.',
        'pygame.draw.rect(kuva, vari, (x,y,leveys,korkeus)).',
        'import pygame\nkuva = pygame.Surface((30,30))\n\nprint()',
        'import pygame\nkuva = pygame.Surface((30,30))\npygame.draw.rect(kuva,(255,0,0),($x,$y,5,5))\nprint(kuva.get_at(($x,$y))[:3])',
        'import:pygame method:rect method:get_at call:print',
        'x y',
        [(x,y,(255,0,0)) for x,y in [(2,3),(10,10),(0,0),(20,5),(4,15)]],
    )
    series(
        'Piirrä ympyrä',
        'Luo 40 × 40 Surface. Piirrä vihreä ympyrä keskipisteeseen ($x, $y), säteellä $r, pygame.draw.circle-funktiolla. Tulosta keskipisteen RGB-väri.',
        'circle(kuva, vari, (x,y), sade) piirtää ympyrän.',
        'import pygame\nkuva = pygame.Surface((40,40))\n\nprint()',
        'import pygame\nkuva = pygame.Surface((40,40))\npygame.draw.circle(kuva,(0,255,0),($x,$y),$r)\nprint(kuva.get_at(($x,$y))[:3])',
        'import:pygame method:circle method:get_at call:print',
        'x y r',
        [(x,y,r,(0,255,0)) for x,y,r in [(10,10,3),(20,20,5),(15,25,4),(25,10,6)]],
    )
    section(13,3,'tapahtumat','Tapahtumat','''Pelaajan ohjaus

Tapahtuma kertoo, mitä tapahtui: näppäin painettiin, hiirtä liikutettiin tai ikkuna suljettiin. Pygamen tapahtumalla on type-attribuutti. KEYDOWN tarkoittaa näppäimen painallusta. K_LEFT, K_RIGHT, K_UP ja K_DOWN ovat nuolinäppäinten koodit. Harjoituksessa luodaan testitapahtuma, joten sinun ei tarvitse painaa oikeaa näppäintä.

    import pygame
    tapahtuma = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
    if tapahtuma.type == pygame.KEYDOWN:
        if tapahtuma.key == pygame.K_RIGHT:
            print("Oikea")

Tulos on Oikea. Oikeassa pelissä pygame.event.get() antaa tapahtumat for-silmukkaan. Liikkeen voi mallintaa muuttamalla sijaintia ehdon perusteella. QUIT tarkoittaa ikkunan sulkemista.''')
    series(
        'Tunnista nuoli',
        'Luo pygame KEYDOWN -testitapahtuma näppäimellä pygame.$key. Käytä if-ehtoa ja tulosta $word, kun tapahtuman key on sama näppäin.',
        'pygame.event.Event(pygame.KEYDOWN, key=...) luo tapahtuman.',
        'import pygame\ntapahtuma = pygame.event.Event(pygame.KEYDOWN, key=pygame.$key)\nif :\n    pass',
        'import pygame\ntapahtuma = pygame.event.Event(pygame.KEYDOWN,key=pygame.$key)\nif tapahtuma.key == pygame.$key:\n    print("$word")',
        'import:pygame method:Event node:If operator:Eq attribute:key call:print',
        'key word',
        [(k,w,w) for k,w in [('K_LEFT','Vasen'),('K_RIGHT','Oikea'),('K_UP','Ylös'),('K_DOWN','Alas')]],
    )
    series(
        'Nuoli siirtää hahmoa',
        'Hahmon x on $x. Luo KEYDOWN-tapahtuma nuolella $key. Jos näppäin on vasen (K_LEFT), vähennä x:stä 1, muuten lisää 1. Tulosta x. Käytä if ja else.',
        'Vasen on x-koordinaatin pienenemistä.',
        'import pygame\nx = $x\ntapahtuma = pygame.event.Event(pygame.KEYDOWN,key=pygame.$key)\nif :\n    pass\nelse:\n    pass\nprint(x)',
        'import pygame\nx = $x\ntapahtuma = pygame.event.Event(pygame.KEYDOWN,key=pygame.$key)\nif tapahtuma.key == pygame.K_LEFT:\n    x -= 1\nelse:\n    x += 1\nprint(x)',
        'import:pygame method:Event node:If else operator:Sub operator:Add call:print',
        'x key',
        [(x,k,x+(-1 if k=='K_LEFT' else 1)) for x,k in [(5,'K_LEFT'),(5,'K_RIGHT'),(2,'K_LEFT'),(10,'K_RIGHT'),(0,'K_RIGHT')]],
    )
    series(
        'Tunnista tapahtumatyyppi',
        'Luo tapahtuma pygame.$kind Event-funktiolla. Tulosta Sulje, jos type on pygame.QUIT, muuten Jatka. Käytä if/else-rakennetta.',
        'Vertaa tapahtuma.type arvoa pygame.QUIT.',
        'import pygame\ntapahtuma = pygame.event.Event(pygame.$kind)\nif :\n    pass\nelse:\n    pass',
        'import pygame\ntapahtuma = pygame.event.Event(pygame.$kind)\nif tapahtuma.type == pygame.QUIT:\n    print("Sulje")\nelse:\n    print("Jatka")',
        'import:pygame method:Event node:If else operator:Eq attribute:type call:print',
        'kind',
        [(k,'Sulje' if k=='QUIT' else 'Jatka') for k in ['QUIT','KEYDOWN','KEYUP','MOUSEMOTION']],
    )
    section(13,4,'lisaa-tekniikoita','Lisää pelitekniikoita','''Törmäykset ja piirron järjestys

Suorakulmioiden colliderect kertoo, peittävätkö niiden alueet toisiaan. Jos kaksi laatikkoa osuisi päällekkäin, tulos on True. Pelissä tätä käytetään esimerkiksi hahmon ja esteen törmäykseen.

    import pygame
    hahmo = pygame.Rect(0,0,10,10)
    este = pygame.Rect(8,0,5,5)
    print(hahmo.colliderect(este))

Tuloste on True, koska hahmo ulottuu oikealle kohtaan 10 ja este alkaa kohdasta 8. Reunojen pelkkä kosketus ei ole päällekkäisyyttä. blit piirtää yhden Surface-kuvan toisen päälle. Uudempi piirto peittää aiemman, jos alueet ovat samoissa kohdissa.''')
    series(
        'Törmäävätkö laatikot?',
        'Luo pygame.Rect a paikassa (0,0), koko 10 × 10, ja b paikassa ($x,$y), koko 5 × 5. Tulosta a.colliderect(b).',
        'colliderect tutkii suorakulmioiden päällekkäisyyttä.',
        'import pygame\na = pygame.Rect(0,0,10,10)\nb = pygame.Rect($x,$y,5,5)\nprint()',
        'import pygame\na = pygame.Rect(0,0,10,10)\nb = pygame.Rect($x,$y,5,5)\nprint(a.colliderect(b))',
        'import:pygame method:Rect method:colliderect call:print',
        'x y',
        [(x,y, x<10 and y<10 and x+5>0 and y+5>0) for x,y in [(8,0),(10,0),(5,5),(12,12),(-2,3),(0,10)]],
    )
    series(
        'Kopioi kuva',
        'Luo 30 × 30 Surface ja 5 × 5 toinen Surface, jonka täytät sinisellä (0,0,255). Kopioi pieni kuva isoon blit-metodilla paikalle ($x,$y). Tulosta tämän pikselin RGB-väri.',
        'iso.blit(pieni, (x,y)) piirtää pienen kuvan isoon.',
        'import pygame\niso = pygame.Surface((30,30))\npieni = pygame.Surface((5,5))\npieni.fill((0,0,255))\n\nprint()',
        'import pygame\niso = pygame.Surface((30,30))\npieni = pygame.Surface((5,5))\npieni.fill((0,0,255))\niso.blit(pieni,($x,$y))\nprint(iso.get_at(($x,$y))[:3])',
        'import:pygame method:Surface method:fill method:blit method:get_at call:print',
        'x y',
        [(x,y,(0,0,255)) for x,y in [(2,3),(10,10),(0,0),(20,5)]],
    )

    section(14,1,'peliprojekti','Peliprojekti: suunnittelu','''Peli pieninä toimintoina

Suunnittele peli ennen suurta ohjelmaa. Tässä peliprojektissa hahmo kerää tähtiä ruudukosta. Jokainen ruutu voidaan kuvata koordinaatilla (x,y). Esimerkiksi neljä saraketta ja kolme riviä tarkoittaa 12 ruutua. Pisteet kertovat kerättyjen tähtien määrän. Aloita mallintamalla ruudukko ja laskemalla pisteet, ennen grafiikkaa.

    kentta = [[0,1],[0,0]]
    print(kentta[0][1])

Tulos on 1, joka voi tarkoittaa tähteä. Tyhjä ruutu on 0, tähti 1. Tämän kurssin pienet projektitehtävät harjoittelevat omia pelin osia yksi kerrallaan.''')
    series(
        'Laske kentän koko',
        'Luo funktio koko, joka ottaa ruudukon leveyden ja korkeuden ja palauttaa ruutujen määrän. Tulosta tulos mitoilla $w × $h.',
        'Leveys kertaa korkeus antaa ruutujen määrän.',
        'def koko(leveys,korkeus):\n    pass\nprint()',
        'def koko(leveys,korkeus):\n    return leveys*korkeus\nprint(koko($w,$h))',
        'function:koko call:koko operator:Mult return call:print',
        'w h',
        [(w,h,w*h) for w,h in [(4,3),(5,4),(6,5),(8,3)]],
    )
    series(
        'Laske tähdet',
        'Kenttä on $items, jossa 1 tarkoittaa tähteä. Laske kaikkien tähtien määrä kahdella for-silmukalla ja tulosta määrä.',
        'Käy ensin läpi rivit ja sitten niiden alkiot.',
        'kentta = $items\nmaara = 0\nfor rivi in kentta:\n    for ruutu in rivi:\n        pass\nprint(maara)',
        'kentta = $items\nmaara = 0\nfor rivi in kentta:\n    for ruutu in rivi:\n        if ruutu == 1:\n            maara += 1\nprint(maara)',
        'node:List for node:If operator:Eq operator:Add call:print',
        'items',
        [(x,sum(sum(row) for row in x)) for x in [[[0,1],[1,0]],[[1,1],[0,1]],[[0,0,1],[1,0,1]],[[1,0,0],[0,0,0]]]],
    )
    section(14,2,'robo-ja-laatikot','Peliprojekti: liike ruudukossa','''Liike ja rajat

Yhdessä ruudukkopelissä hahmo liikkuu vain yhden ruudun kerrallaan. x on sarake ja y rivi. Uusi sijainti lasketaan x + dx ja y + dy. Jos kentän leveys on 4, sallittuja x-arvoja ovat 0, 1, 2 ja 3. Hahmon ei saa antaa mennä kentän ulkopuolelle.

    x = 3
    uusi = x + 1
    if 0 <= uusi < 4:
        x = uusi
    print(x)

Tulos on 3, koska 4 on alueen ulkopuolella. Kun hahmo osuu tähteen, tähden voi poistaa ja kasvattaa pisteitä. Tässä harjoitellaan oman pienen keräilypelin osia, kuten sijainnin päivitystä ja seinän tarkistamista.''')
    series(
        'Pysy kentällä',
        'Kirjoita funktio siirra(x, dx, leveys), joka palauttaa x + dx, jos uusi x on vähintään 0 ja pienempi kuin leveys, muuten vanhan x:n. Tulosta siirra($x, $dx, $w).',
        'Tarkista uusi sijainti ennen palautusta.',
        'def siirra(x,dx,leveys):\n    uusi = x+dx\n    if :\n        pass\n    return x\nprint(siirra($x,$dx,$w))',
        'def siirra(x,dx,leveys):\n    uusi = x+dx\n    if 0 <= uusi < leveys:\n        return uusi\n    return x\nprint(siirra($x,$dx,$w))',
        'function:siirra call:siirra node:If operator:Add operator:Lt return call:print',
        'x dx w',
        [(x,dx,w,x+dx if 0<=x+dx<w else x) for x,dx,w in [(1,1,4),(3,1,4),(0,-1,4),(2,-1,4),(4,1,5)]],
    )
    series(
        'Kerää tähti',
        'Luo kenttä lista $items. Hahmo on indeksissä $i. Jos siinä on tähti (1), muuta arvo nollaksi ja lisää pisteisiin 1. Tulosta pisteet ja kenttä eri riveillä.',
        'Tarkista kentta[i] == 1 ennen muutosta.',
        'kentta = $items\npisteet = 0\nif :\n    pass\nprint(pisteet)\nprint(kentta)',
        'kentta = $items\npisteet = 0\nif kentta[$i] == 1:\n    kentta[$i] = 0\n    pisteet += 1\nprint(pisteet)\nprint(kentta)',
        'node:List node:If node:Subscript operator:Eq operator:Add call:print',
        'items i',
        [(x,i,f'{x[i]}\n{x[:i]+[0]+x[i+1:]}') for x,i in [([1,0,1],0),([0,1,1],1),([0,0,1],0),([1,1,0],2),([1,0,1],2)]],
    )
    section(14,3,'pelin-viimeistely','Peliprojekti: viimeistely','''Pelitila ja voittaminen

Peli tarvitsee ehdon, jolla se tunnistaa loppumisen. Keräilypelissä voitto syntyy, kun kaikki tähdet on kerätty. Jäljellä olevien tähtien määrä saadaan laskemalla listan 1-arvot count-metodilla. Jos määrä on 0, peli on valmis. Pisteiden näyttäminen f-merkkijonolla kertoo tilanteen pelaajalle.

    pisteet = 3
    print(f"Pisteet: {pisteet}")

Testaa sekä voittotilanne että tilanne, jossa kerättävää vielä on. Hyvä peli käsittelee myös kentän reunat, pitää kirjaa pisteistä ja näyttää lopuksi selkeän viestin.''')
    series(
        'Onko peli voitettu?',
        'Määrittele funktio voitettu, joka palauttaa True, jos kenttälistassa ei ole arvoa 1. Käytä count-metodia ja ==-vertailua. Tulosta tulos kentällä $items.',
        'kentta.count(1) kertoo jäljellä olevien tähtien määrän.',
        'def voitettu(kentta):\n    pass\nprint(voitettu($items))',
        'def voitettu(kentta):\n    return kentta.count(1)==0\nprint(voitettu($items))',
        'function:voitettu call:voitettu method:count operator:Eq return call:print',
        'items',
        [(x,x.count(1)==0) for x in [[0,0,0],[1,0,0],[0,1,1],[0,0],[1,1,1]]],
    )
    series(
        'Pelin pistetaulu',
        'Tallenna pisteet $n ja tavoite $target. Tulosta f-merkkijonolla Pisteet: $n/$target ja toiselle riville Voitto, jos pisteet ovat vähintään tavoite, muuten Jatka.',
        'if pisteet >= tavoite tutkii lopetusehdon.',
        'pisteet = $n\ntavoite = $target\nprint()\nif :\n    pass\nelse:\n    pass',
        'pisteet = $n\ntavoite = $target\nprint(f"Pisteet: {pisteet}/{tavoite}")\nif pisteet>=tavoite:\n    print("Voitto")\nelse:\n    print("Jatka")',
        'node:JoinedStr node:If else operator:GtE call:print',
        'n target',
        [(n,t,f'Pisteet: {n}/{t}\n'+('Voitto' if n>=t else 'Jatka')) for n,t in [(3,5),(5,5),(7,6),(0,4)]],
    )
    section(14,4,'oma-peli','Oma peli: yhdistä opitut asiat','''Pieni oma peli

Voit yhdistää oppimasi suunnittelemalla oman tähtiä keräävän hahmon. Tee luokka Pelaaja, joka säilyttää paikan ja pisteet. Tee omat metodit liikkumiselle ja tähden keräämiselle. Piirrä ruudukon solut Surface-pinnalle ja käytä pieniä funktioita.

Ruudukon x-solun pikselikohta saadaan kertomalla x solun koolla. Jos solu on 10 pikseliä leveä, sarake 3 alkaa pikselistä 30. Sama lasku toimii y-koordinaatille. Näin pelin tiedot ja grafiikka voidaan yhdistää. Kun osat toimivat, voit käyttää niitä oman pelisi pohjana.''')
    series(
        'Pelaajan liike',
        'Tee Pelaaja-luokka, jossa x ja pisteet alkavat nollasta. Metodi liiku kasvattaa x:ää annetulla määrällä ja keraa pisteitä yhdellä. Kutsu liiku($dx) ja kerran keraa. Tulosta x ja pisteet.',
        'Metodit muuttavat self-attribuutteja erikseen.',
        'class Pelaaja:\n    def __init__(self):\n        self.x = 0\n        self.pisteet = 0\n    def liiku(self,dx):\n        pass\n    def keraa(self):\n        pass\np = Pelaaja()\np.liiku($dx)\np.keraa()\nprint()',
        'class Pelaaja:\n    def __init__(self):\n        self.x = 0\n        self.pisteet = 0\n    def liiku(self,dx):\n        self.x += dx\n    def keraa(self):\n        self.pisteet += 1\np = Pelaaja()\np.liiku($dx)\np.keraa()\nprint(p.x,p.pisteet)',
        'class:Pelaaja function:liiku function:keraa method:liiku method:keraa operator:Add call:print',
        'dx',
        [(n,f'{n} 1') for n in [1,2,3,4]],
    )
    series(
        'Piirrä ruudun tähti',
        'Luo 40 × 40 pygame Surface, solun koko 10. Piirrä keltainen 10 × 10 suorakulmio ruudukon soluun ($x,$y), käyttäen kertolaskua pikselikoordinaatteihin. Tulosta tähden vasemman yläkulman pikselin RGB-väri.',
        'Pikselin x = sarake * 10, y = rivi * 10.',
        'import pygame\nkuva = pygame.Surface((40,40))\nx = $x\ny = $y\n\nprint()',
        'import pygame\nkuva = pygame.Surface((40,40))\nx = $x*10\ny = $y*10\npygame.draw.rect(kuva,(255,255,0),(x,y,10,10))\nprint(kuva.get_at((x,y))[:3])',
        'import:pygame method:Surface method:rect operator:Mult method:get_at call:print',
        'x y',
        [(x,y,(255,255,0)) for x,y in [(0,0),(1,2),(2,1),(3,3),(0,3)]],
    )
