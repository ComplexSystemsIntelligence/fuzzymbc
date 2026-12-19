# Fuzzy Model Identification for Control – az újraírás terve

A szóbeli visszajelzés (2026. december 19.) alapján az első változatot nem foltozgatjuk, hanem alapjaiban
újragondoljuk. A cél egy tankönyv, amelyből tanulni lehet: minden fogalom előbb szavakban és ábrán
jelenik meg, csak utána formulában; minden formula után kidolgozott példa és kód következik. Az eredeti
(2003-as) könyv anyaga forrás, de a szerkezete nem kötelező.

## 1. Alapelvek

1. **Tanító szöveg mindenütt.** Minden fejezet elején egy bekezdésnyi útiterv: mit, miért, mire
   épít. Minden szakasz a problémával és a szemléletes képpel indul. Minden algoritmus után összefoglaló
   doboz áll. A fejezetek végén ellenőrző kérdések szerepelnek.
2. **Ábrák.** Fogalmanként legalább egy didaktikus, színes TikZ-ábra: blokkdiagramok, jelfolyamok,
   tagsági függvények, szabálytáblák, következtetési lépések és szabályozási körök. A könyv nagyjából
   90–110 koncepcióábrát kap, a számolt ábrák (a példaszkriptek eredményei) ezen felül vannak.
3. **Egységes jelölés.** Egy jelölésjegyzék (lásd 3. pont) érvényes az egész könyvben és a csomagban.
   Minden fejezet ezt használja, eltérni nem lehet.
4. **Előbb SISO, aztán MIMO.** Minden modell- és szabályozótípus egy bemenettel és egy kimenettel
   jelenik meg először, a többváltozós eset külön szakaszban vagy fejezetben következik.
5. **Kód a fogalom mellett.** Ahol egy fogalom bevezetésre kerül, ott rögtön látszik a Python-megfelelője
   is: az osztály, a paraméterei és egy rövid futtatható részlet.
6. **Őszinte eredmények.** Mért és szimulált adat egyértelműen jelölve. Ha a fuzzy megoldás nem jobb,
   az is kiderül.

## 2. Az új szerkezet

### I. rész – Alapok

**1. Fuzzy modellek és szabályozás: áttekintés**
- Miért kell modell a szabályozáshoz, mit ad a fuzzy modell (átlátható, tudás beépíthető, lokális
  lineáris modellek). Ábra: nemlineáris folyamat munkapontjai és a lokális modellek.
- Szabályozási alapkörök ábrákkal: nyílt hurok, visszacsatolás, előrecsatolás, kaszkád. Benne a
  fuzzy rendszer kétféle szerepe:
  (a) a fuzzy rendszer maga a szabályozó (bemenete a hiba és a hibaváltozás, kimenete a
      beavatkozó jel);
  (b) a fuzzy rendszer a folyamat modellje (bemenete a múltbeli be- és kimenetek, kimenete a
      következő kimenet), és a modellből szabályozót tervezünk.
- Hogyan lesz a modellből szabályozó: inverz modell, IMC, prediktív szabályozás, állapot-visszacsatolás
  (PDC) – egy-egy blokkábrával.
- Milyen információ áll rendelkezésre: első elvek, mérési adat, szakértői és kvalitatív tudás. Fehér,
  szürke és fekete doboz modellek példákkal; hol helyezkedik el a fuzzy modell.
- A modellépítés folyamata (folyamatábra): kísérlettervezés → struktúra → paraméterek → validálás.
- A könyv célja, szerkezete, olvasási útvonalak; a csomag és a példák használata.

**2. Fuzzy halmazok, szabályok és következtetés**
- Fuzzy halmaz, tagsági függvény (háromszög, trapéz, Gauss, általánosított harang, szigmoid,
  szingleton), mag, tartó, α-vágat. Nyelvi változó, nyelvi értékek, partíció, Ruspini-partíció.
- Műveletek: t-normák (minimum, szorzat), t-konormák, komplemens; a szabály feltételrészének
  kiértékelése.
- Szabálybázis: szabály, feltételrész (antecedens), következményrész (konszekvens), súly. Szabálytábla
  (rácsos) és szórt (klaszter alapú) szabálybázis.
- **Mamdani-modell** lépésről lépésre egy kétbemenetes példán: fuzzifikálás → tüzelési erősség →
  implikáció → aggregálás → defuzzifikálás (súlypont, maximum-középpont). Minden lépéshez ábra.
- **Takagi–Sugeno-modell**: szingleton (nulladrendű) és affin (elsőrendű) következmények, súlyozott
  átlag, normalizált tüzelési erősség.
- **A lokális modellek interpolációja**: mit jelent a lokális modell, miért „simítja össze” a TS-modell
  a lokális lineáris modelleket, mikor értelmezhető a lokális modell a folyamat linearizáltjaként
  (Abonyi–Babuška, FUZZ-IEEE 2000; Johansen–Shorten–Murray-Smith, 2000). Ábrák: 1D interpoláció,
  lokális egyenesek és globális görbe, rossz és jó lokális értelmezés.
- Többváltozós tagsági függvények és a Delaunay-alapú (MMF) modell mint a rácsos partíció
  általánosítása.
- **Linearizálás**: a fuzzy modell deriváltja, a Taylor-féle és az LPV (lokális) értelmezés közti
  különbség, példával és ábrával.
- **Invertálás**: mit jelent, mikor létezik (monotonitás), hogyan számoljuk (analitikus a szingleton
  modellnél, numerikus az általános esetben), ábrával.
- Fuzzy modell mint univerzális közelítő; kapcsolat a lokális modellhálózatokkal és a
  neuro-fuzzy rendszerekkel.

**3. Fuzzy modellek a fuzzymbc csomagban**
- A csomag felépítése (ábra): halmazok → nyelvi változók → szabályok → következtetés → modell →
  dinamikus modell → szabályozó.
- Tagsági függvény osztályok, paramétereik; nyelvi változó és partíció; szabály és szabálybázis
  megadása; következmény-típusok (konstans, affin, fuzzy halmaz); következtetési beállítások (t-norma,
  implikáció, aggregálás, defuzzifikálás); a modell kiértékelése, linearizálása, invertálása és
  szabálytáblája. Minden lépéshez futtatható kódrészlet és ábra.
- Az identifikált modell ugyanebben az ábrázolásban jelenik meg: bármelyik identifikációs módszer
  eredménye kiolvasható szabálybázisként és módosítható.

**4. Diszkrét idejű dinamikus modellek**
- Dinamikus rendszer blokkábrája, mintavételezés, tartószerv (zero-order hold), késleltetés,
  holtidő; a késleltető lánc ábrája.
- Lineáris modellek (SISO): FIR, ARX, ARMAX, OE, Box–Jenkins. Az átviteli függvény és a differencia-
  egyenlet kapcsolata; a regresszorvektor felépítése ábrával.
- Nemlineáris általánosítás: NFIR, NARX, NOE, NARMAX. Soros-párhuzamos (egylépéses predikció) és
  párhuzamos (szimuláció) konfiguráció ábrával; mire való az egyik és a másik.
- **Munkapont, linearizálás, lokális dinamika**: állandósult állapot, Jacobi-mátrix, lokális ARX-modell;
  pólusok, stabilitás, erősítés, időállandó, beállási idő, csillapítás; milyen előírásokat
  fogalmazhatunk meg ezekre.
- **Blokkorientált modellek**: a stacionárius nemlinearitás és a lineáris dinamika szétválasztása,
  Hammerstein-, Wiener-, Wiener–Hammerstein- és Hammerstein–Wiener-modell, konvolúciós modellek;
  mikor melyik illik a folyamathoz (példák: szelep, szenzor, hőcserélő).
- Többváltozós (MIMO) modellek: mátrix-polinomok, csatolások, a MIMO ARX és NARX felépítése.

**5. Dinamikus fuzzy modellek**
- Fuzzy NARX: a regresszorok két szerepe – a scheduling variables (a nemlinearitást leíró változók,
  a szabályok feltételrésze) és a következményrész változói; ezek megválasztásának szempontjai
  (fizikai ismeret, munkapontváltozók, adatból: modellrend, OLS).
- Lokális ARX-modellek, a fuzzy NARX mint kvázi-LPV rendszer; állapottér-alak.
- Fuzzy blokkorientált modellek: fuzzy Hammerstein, fuzzy Wiener, hibrid fuzzy konvolúciós modell.
- MIMO fuzzy modellek.

### II. rész – Identifikáció
6. Az identifikáció feladata és a felhasználható információ (adat, a priori tudás), kísérlettervezés,
   validálás.
7. A következményrész becslése: lokális, globális, kombinált legkisebb négyzetek; a priori tudás mint
   lineáris korlát (stabilitás, erősítés, állandósult állapot, monotonitás), QP, rekurzív becslés.
8. A feltételrész és a struktúra: rácsos partíció, klaszterezés (GK, GG, mGG), OLS, modellrend,
   értelmezhetőség.
9. Delaunay-alapú (MMF) modellek identifikációja.
10. Blokkorientált fuzzy modellek identifikációja.
11. Többváltozós modellek identifikációja (desztillációs oszlop).
12. Online tanulás: eTS, gradiens alapú TSK.

### III. rész – Szabályozás
13. Modell alapú szabályozás fuzzy modellekkel: áttekintés (struktúrák, inverz, IMC, prediktív).
14. Inverz modell és IMC.
15. Prediktív szabályozás: GPC lokális linearizálással, nemlineáris MPC, korlátok.
16. Többváltozós prediktív szabályozás.
17. Blokkorientált modellekre épülő szabályozás.
18. Adaptív szabályozás a priori tudással.
19. Stabilitás és párhuzamos elosztott kompenzáció (PDC).

Függelékek: folyamatmodellek, MATLAB→Python átállás, példagaléria, jelölésjegyzék.

## 3. Egységes jelölés (a teljes könyvben és a kódban)

| Jel | Jelentés | Kód |
|---|---|---|
| $k$ | diszkrét idő (mintavételi index), $T_s$ a mintavételi idő | `k`, `dt` |
| $u(k)$, $y(k)$ | bemenet (beavatkozó jel), kimenet | `u`, `y` |
| $d(k)$, $r(k)$, $e(k)$ | zavarás, alapjel, szabályozási hiba $e=r-y$ | `d`, `r` |
| $n_a$, $n_b$, $n_d$ | kimeneti és bemeneti rend, holtidő (mintában) | `na`, `nb`, `nk` |
| $\boldsymbol\varphi(k)$ | regresszorvektor $[y(k-1),\dots,y(k-n_a),u(k-n_d),\dots]^T$ | `make_regressors` |
| $\mathbf z(k)$ | scheduling variables (a nemlinearitást leíró változók, a feltételrész bemenete), $\mathbf z\subseteq\boldsymbol\varphi$ | `scheduling` |
| $\mathbf x$ | statikus modell bemenetvektora ($n$ elem) | `X` |
| $A_{i,j}$, $\mu_{A_{i,j}}(\cdot)$ | az $i$-edik szabály $j$-edik bemenetére vonatkozó fuzzy halmaz és tagsági függvénye | `MembershipFunction` |
| $R_i$, $i=1,\dots,c$ | az $i$-edik szabály, $c$ a szabályok száma | `Rule`, `n_rules` |
| $w_i(\mathbf z)$, $\beta_i(\mathbf z)$ | tüzelési erősség és normalizált tüzelési erősség | `firing_strengths(normalize=...)` |
| $\boldsymbol\theta_i=[\mathbf a_i^T\; b_i]^T$ | az $i$-edik szabály következményparaméterei | `rule.consequent` |
| $\mathbf A(q)$, $\mathbf B(q)$ | lineáris dinamika polinomjai, $q^{-1}$ a késleltető operátor | `ARXModel` |
| $H_p$, $H_c$, $\lambda$ | predikciós és beavatkozási horizont, súly | `hp2`, `hc`, `lam` |

## 4. A Python-ábrázolás egységesítése

Új, közös mag az `fuzzymbc.fuzzy` modulban:

- `MembershipFunction` alaposztály: `Triangular`, `Trapezoidal`, `Gaussian`, `GeneralizedBell`,
  `Sigmoid`, `Singleton`. Mindegyik tudja: `__call__`, `derivative`, `params`, `core`, `support`,
  `plot`.
- `LinguisticVariable(name, universe, terms)`: nyelvi értékek tagsági függvényekkel; gyártók:
  `ruspini`, `uniform`.
- `Rule(antecedent={var: term}, consequent, weight)`; következmények: `Constant`, `Affine`,
  `FuzzyTerm` (Mamdani).
- `RuleBase`: szabályok listája, szabálytábla, rácsos és szórt szabálybázis létrehozása.
- `Inference(and_="prod"|"min", implication, aggregation, defuzzification)`.
- `FuzzySystem(inputs, outputs, rules, inference)`: közös kiértékelés a Mamdani- és a TS-modellre;
  `evaluate`, `firing_strengths`, `local_models`, `linearize`, `invert`, `rule_table`, `plot_*`.
- A meglévő `TSModel`, `MMFModel` identifikációs becslők eredménye mindig egy `FuzzySystem`
  (`model.system_`), így bármelyik identifikált modell szabálybázisként olvasható és szerkeszthető.
  A régi `Partition` és `RuleAntecedent` a `LinguisticVariable`/`RuleBase` vékony
  kompatibilitási burka marad.

### A csomag szerkezetének felülvizsgálata

A csomagot is átvizsgálom és validálom, nem csak a fuzzy modellek ábrázolását. A cél egy átgondolt,
rétegzett szerkezet, amely általánosan alkalmas dinamikus rendszerek modellezésére:

- **Statikus leképezés** (`fuzzymbc.fuzzy`): a fuzzy rendszer, illetve bármely sklearn-kompatibilis
  regresszor.
- **Dinamikus modell** (`fuzzymbc.dynamic`): közös `DynamicModel` interfész (`predict` egylépéses,
  `simulate` szabad futás, `forecast` horizontra, `linearize` lokális ARX- és állapottér-modellre,
  `steady_state`). Erre épül a NARX, a NOE, a blokkorientált és a MIMO modell, ugyanazzal a
  regresszor-konvencióval.
- **Szabályozó** (`fuzzymbc.control`): közös `Controller` interfész és egy strukturált MPC-keret.
  Különválik benne a predikciós modell, a célfüggvény (horizontok, súlyok, referenciapálya),
  a korlátok (be- és kimenet, változási sebesség), az optimalizáló (QP, SQP) és a receding horizon
  végrehajtás. A GPC, a DMC, a linearizált fuzzy MPC, a nemlineáris MPC, a többváltozós MPC és a
  Hammerstein-MPC ugyanennek a keretnek a változatai.
- A validálás része egységtesztek, regressziós tesztek az első kiadás MATLAB-eredményeivel, és
  összevetés a python-control/scipy referenciamegoldásaival (lineáris MPC, LQR-határeset).

### A szabályozási rész

A III. rész minden algoritmust részletesen levezet és elmagyaráz, nem csak felsorol: a predikciós
és a beavatkozási horizont szerepe és megválasztása, a súlyozás, a szabad és a kényszerített válasz,
a receding horizon elv, a korlátok kezelése, a modellhiba kompenzálása (IMC, zavarmodell), az
invertálás mint a legegyszerűbb modell alapú szabályozó, és mindegyiknél a teljes kör blokkábrája,
a számítási folyamat folyamatábrája, kidolgozott példa és a beállítási paraméterek hatása.

## 5. Ábrák (válogatás a tervezett koncepcióábrákból)

- 1. fejezet: lokális modellek egy nemlineáris karakterisztikán; fuzzy szabályozó és fuzzy modell
  szerepe a körben; visszacsatolás/előrecsatolás; modellből szabályozó (inverz, IMC, MPC, PDC);
  fehér/szürke/fekete doboz; modellépítés folyamatábrája; a könyv térképe.
- 2. fejezet: tagsági függvénytípusok; nyelvi változó; t-normák; Mamdani-következtetés öt lépése;
  TS-következtetés; lokális interpoláció; lokális/globális értelmezés; MMF partíció; linearizálás;
  invertálás.
- 3. fejezet: a csomag rétegei; osztálydiagram; adatfolyam a kiértékelésben.
- 4. fejezet: mintavételezés és késleltetés; késleltető lánc és regresszor; ARX, ARMAX, OE, BJ
  zajmodellek; NARX/NOE soros-párhuzamos és párhuzamos konfiguráció; munkapont és linearizálás;
  pólusok és lépésválasz; blokkorientált családok.
- 5. fejezet: scheduling variables kontra következményváltozók; fuzzy NARX szerkezete; kvázi-LPV
  értelmezés; fuzzy Hammerstein/Wiener.
- III. rész: minden szabályozónál a teljes kör blokkábrája és a számítás folyamatábrája.

## 6. A munka sorrendje

1. A Python-mag egységesítése (`fuzzymbc.fuzzy`), tesztekkel; a meglévő példák továbbra is futnak.
2. I. rész (1–5. fejezet) teljes újraírása ábrákkal; ezt egyben adom át véleményezésre.
3. II. és III. rész újraírása ugyanezen elvek szerint.
4. Borító a fuzzy szabályokra utaló motívummal; jelölésjegyzék; PDF, EPUB és webes kiadás;
   közzététel a GitHubon.
