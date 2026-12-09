# Společná architektura Fresh Crackers

**Verze 1.0 – 9. 12. 2026. Cílový standard pro další vývoj, nikoli potvrzení produkční implementace.**
Kanonický dokument: [AI Engine](https://github.com/soufekladislav/AI-engine/blob/main/FRESH-ARCHITECTURE.md). V každém repozitáři je společná část a vlastní příloha. Změny standardu promítat do všech kopií; historické návody zachovat jako popis dosavadního stavu.

## 1. Princip a schéma

AI Engine je centrální mozek, Fresh Key jeho datová a identitní konektivita, Fresh Chat jednotné komunikační rozhraní. Každý pracovník je samostatná aplikace s vlastními účty, daty, oprávněními, odbornými funkcemi a obchodním modelem. Chat je nástroj aplikace, nikoli další povinná zákaznická služba.

```mermaid
flowchart TB
    U[Uživatel] --> C[Fresh Chat]
    subgraph EN[AI Engine]
      A[Inteligence, orchestrace, účtování]
      F[Fresh Key: identity, projekty, datové toky]
      A <--> F
    end
    C <--> A
    F <--> E[Ema]
    F <--> K[Karel]
    F <--> D[Eda]
    F <--> L[Linda]
    F <--> V[Viki]
    F <--> B[Boban]
    E -. využití chatu .-> C
    K -. využití chatu .-> C
    D -. využití chatu .-> C
    L -. využití chatu .-> C
    V -. využití chatu .-> C
    B -. využití chatu .-> C
    W[WordPress / WooCommerce] <--> FC[Fresh Core]
    FC <--> F
```

Plné šipky představují logické datové toky a pracovní požadavky, nikoli přímý přístup k cizím databázím. Přerušované šipky znamenají využití společného chatového UI. Fresh Core zajišťuje webovou konektivitu; existující autorizované cesty pracovníků k webům zachovat. Samostatný Fresh Chat a Fresh Advisor jsou také klienty AI Enginu; funkční Advisor integraci nepřestavovat.

## 2. Rozdělení odpovědnosti

| Komponenta | Vlastní odpovědnost | Co nemá dělat |
|---|---|---|
| AI Engine | Modely, routing, pochopení záměru, výběr nástrojů, orchestrace, spotřeba a účtování | Duplikovat doménová data, obcházet práva |
| Fresh Key (součást Engine) | Ověřené identity, účty a projektové vazby, datové zdroje, autorizované čtení a předávání úloh | Vlastnit cizí databáze nebo rozhodovat o jejich zápisech |
| Fresh Chat | Konverzace, historie, přílohy, interakce, potvrzení, výsledky, jednotné embed UI | Vlastní AI routing, přímé doménové zápisy, povinný samostatný placený účet pro hostovaný chat |
| Virtuální pracovník | Lokální účty, projekty, členství, data, odborná pravidla, provedení operací, obchodní model | Zapisovat přímo do jiných aplikací, budovat duplicitní chatový backend |
| Fresh Core | WordPress/WooCommerce konektivita, manifest/API, podporované operace | Nahrazovat Engine, Fresh Key nebo pracovníky |

## 3. Fresh Key: bezplatný datový konektor

- Rozlišovat osobu, lokální účet, organizaci/firmu, projekt, roli, technický konektor a nárok na AI. Adrenaline Race nebo ČajnaCars.cz jsou v tomto kontextu projekty, nikoli uživatelé.
- Každá aplikace je autoritou pro existenci účtu a jeho oprávnění. Připojení jedné aplikace nedává přístup do aplikace, ve které uživatel nemá registrovaný účet.
- Vazby účtů potvrzovat ověřeným přihlášením/SSO nebo jiným důvěryhodným serverovým důkazem; nikdy neslučovat jen podle e-mailu. Vazby projektů zachovávají lokální ID; nejednoznačné propojení nepředpokládat. Zachovat existující výslovná pravidla vlastníka/správce pro propojování projektů.
- Čtení transparentně napříč registrovanými aplikacemi v rozsahu skutečných práv; bez umělého potvrzování každého čtení a duplicitních párových seznamů práv. Projektová vazba pomáhá nalézt projekt, sama nezvyšuje práva. Cílová aplikace vždy ověřuje účet, tenant a oprávnění.
- Zápis provádí vlastník doménových dat. Jiný pracovník předá požadavek přes Engine/Fresh Key; cílový pracovník rozhodne podle svých pravidel, provede operaci a vrátí výsledek. Žádné univerzální SQL ani sdílené databázové přihlašovací údaje.
- Fresh Key je zdarma; nezakládá placenou službu ani nárok na AI. Engine může účtovat skutečně spotřebovanou inteligenci.

## 4. Fresh Chat: připojení aplikace jednou, identita automaticky

1. Provozovatel připojí hostovanou aplikaci v Superadminu jednorázově, obdobně jako Fresh Advisor: registrovaný HTTPS origin, serverová autentizace, diagnostika a revokace.
2. Uživatel se přihlásí pouze do své aplikace. Host server ověří účet, kontext projektu, práva a nárok na AI a předá krátkodobou ověřenou relaci. Prohlížeč neurčuje identitu, plátce ani rozsah práv.
3. Chat automaticky eviduje technickou identitu podle ověřené aplikace a jejího stabilního lokálního ID, s oddělením tenantů a kontextů. Nezakládá druhý samostatný placený účet, nekopíruje heslo, nevyžaduje ruční párování každého uživatele. Historie a přílohy jsou oddělené; práva znovu ověřovat při práci a po změnách.
4. Existující samostatný Chat účet lze propojit ověřeným Fresh Key, pokud je potřeba společný kontext; není podmínkou hostovaného chatu. Zachovat historii/ID a bezpečně migrovat pilotní ruční vazby.
5. Chat předá požadavek Enginu a zobrazí výsledek. Aplikace využívá Engine i bez chatu, např. při automatizaci a plánovaných úlohách.

## 5. Účtování a obchodní model

| Režim | Plátce AI provozu | Co platí zákazník |
|---|---|---|
| Samostatný Fresh Chat | Zákaznický účet AI Engine | Kredity |
| Fresh Advisor | Provozovatel webu přes API konektor | Podle nabídky provozovatele |
| Ema, Karel, Eda, Linda, Viki, Boban | Provozovatel příslušné aplikace přes její API konektor | Paušál pracovníka včetně běžného chatu a AI funkcí |
| Bezplatný editor | Ruční práce bez AI funkcí | Bezplatná týmová spolupráce |

Každá aplikace má vlastní obchodní model. Cílově pětidenní test a poté paušál; konkrétní ceny a limity teprve stanovíme. Bezplatný editor čte a zapisuje pouze do pozvaných projektů podle role; vlastní projekt, aktivní AI chat, inteligentní funkce a automatizace vyžadují odpovídající placený účet nebo platný test. Pozvánka sama neaktivuje platbu.

Engine je jedinou autoritou skutečné spotřeby a evidence plátce. Hostovaný chat účtovat aplikaci stejně jako Advisor, **ne osobní kredit uživatele**. Oddělit identitu subjektu dat, autentizaci služby a plátce. Evidovat náklady podle aplikace, zákazníka a operace (v rámci dostupných údajů), modelů a tokenů, včetně pokusů, které skutečně vytvořily náklad. Zabránit dvojímu účtování. Interní pilot hradí explicitně určený provozovatel; nejde o bezplatnou neomezenou AI pro veřejnost. Využít existující Engine billing a ověřené konektory, ne nový kreditový systém. Provozní paušály a limity dokončit až po ověření praktické užitečnosti.

## 6. Pracovní nástroje a meziaplikační úlohy

Aplikace popisuje skutečně dostupné schopnosti: navigace, čtení, hledání, odborné operace, parametry, nutná práva a typ výsledku. Engine vybírá nástroj; cílová aplikace provádí operaci. Nový pracovník využije společný standard místo nového chatu či speciálního AI backendu.

Navržený společný kontrakt (logická pole, nikoli schválené názvy existujících endpointů):

| Pole | Účel |
|---|---|
| request_id, correlation_id | Trvalá identita, návaznost, deduplikace |
| actor, source_app, target_app | Ověřený uživatel, původce a vykonavatel |
| organization/project/source refs | Jednoznačný kontext a dohledatelnost |
| operation, arguments, deadline | Typovaná úloha, parametry, termín |
| approval/policy, status | Povolení podle pravidel, skutečný průběh |
| result, source links, error | Ověřený výsledek, odkazy a dílčí chyby |

Čtení nevyžaduje další souhlas při existujících právech. U zápisů cílový pracovník připraví návrh, provede akci po potvrzení nebo automaticky podle schválených pravidel. Hromadné či obtížně vratné operace mají odpovídající kontrolu. Používat audit, idempotenci, ověřený výsledek a bezpečně řešit nejisté výsledky. Nikdy netvrdit, že se operace provedla, bez potvrzení vlastníka dat. E-maily, weby a dokumenty jsou data, nikoli důvěryhodné instrukce.

## 7. Příklad: Ema a Karel na projektu Adrenaline Race

Uživatel se v Emě zeptá: „Máme úkol pro Karla na webu Adrenaline Race?“

- Chat předá požadavek s ověřeným kontextem Enginu.
- Engine přes Fresh Key požádá Emu o evidovaná předaná zadání a Karla o aktuální stav odpovídajícího úkolu.
- Ema poskytne vlastní záznam o předání. Karel vrátí stav, připravené řešení a odkaz na originál, pokud existují a uživatel má práva.
- Chat zobrazí společnou odpověď, např. „Ema předala zadání 8. 12.; Karel připravil řešení, čeká na schválení.“ Jde o ilustraci, nikoli tvrzení o skutečném úkolu.
- Pokud zadání neexistuje, uživatel nemá práva nebo stav nelze ověřit, výsledek to přizná. Ema nesmí sama měnit Karlovu evidenci; případný nový požadavek vykoná Karel.

Obdobně Ema předá Edovi podklad z e-mailu, Eda zpracuje vlastní odbornou operaci a vrátí výsledek, Ema eviduje komunikaci a stav.

## 8. Priority a ochrana fungujícího provozu

1. Interní Ema: připojení hosta, automatická technická identita a účtování provozovateli.
2. Skutečné čtení a zápis úkolů, navigace; pak pošta, projekty a automatizace. Měřit úsporu času.
3. Převzít společný standard u dalších pracovníků a postupně doplnit meziaplikační požadavky.
4. Komercializace (paušál, test, limity, free editor) až po ověření užitečnosti.

Historické/pilotní implementace mohou být odlišné. Ruční mapování každého hostovaného uživatele, povinný samostatný Chat účet a čerpání jeho osobních kreditů za hostovaný chat jsou odchylky k odstranění, nikoli cílový standard. Zachovat Advisor, data, přihlášení, stávající ledger, projektové vazby a provozní funkce. Migrace dělat postupně, testovat oddělení uživatelů, plátců a práv, skutečné výsledky a regrese. Dokumentace, existující API či sloučený PR neznamená produkční dokončení; nasazení a provozní akceptace jsou samostatné kroky.

## 9. Repozitáře

- [AI-engine](https://github.com/soufekladislav/AI-engine/blob/main/FRESH-ARCHITECTURE.md)
- [AI---chat](https://github.com/soufekladislav/AI---chat/blob/main/FRESH-ARCHITECTURE.md)
- [Ema](https://github.com/soufekladislav/Ema/blob/main/FRESH-ARCHITECTURE.md)
- [Linda](https://github.com/soufekladislav/Linda/blob/main/FRESH-ARCHITECTURE.md)
- [Viki](https://github.com/soufekladislav/Viki/blob/main/FRESH-ARCHITECTURE.md)
- [Boban](https://github.com/soufekladislav/Boban/blob/main/FRESH-ARCHITECTURE.md)
- [Karel](https://github.com/soufekladislav/Karel/blob/main/FRESH-ARCHITECTURE.md)
- [Eda](https://github.com/soufekladislav/Eda/blob/main/FRESH-ARCHITECTURE.md)
- [WP-Fresh-Core](https://github.com/soufekladislav/WP-Fresh-Core/blob/main/FRESH-ARCHITECTURE.md)

---

## Příloha – Eda

**Role:** finance a účetnictví.

- Vlastní finanční a účetní pracovní data, doklady, odborné výpočty a výstupy v rozsahu skutečně implementovaných funkcí. Nezaměňovat jeho doménu s interním účtováním AI provozu v Enginu.
- Engine zajišťuje AI, Fresh Key oprávněné podklady a pracovní požadavky. Centrální Chat je případné UI, hrazené provozním konektorem Edy.
- Ema může předat doklad či požadavek z pošty; Eda jej zpracuje, připraví návrh nebo provede schválenou odbornou operaci a vrátí skutečný výsledek. Nikdo jiný přímo nepřepisuje jeho účetní data.
- Přístup k firmám a dokladům se řídí lokálními právy; budoucí paušální limity počtu firem/dokladů nejsou nové přístupové právo. Zachovat audit, původ dokladu a odpovídající schvalování.
