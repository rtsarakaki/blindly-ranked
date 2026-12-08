#!/usr/bin/env python3
"""Olympic athlete pools for Blindly Ranked (men and women)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, write_dataset  # noqa: E402

# Medal totals, birth years, and Olympic debuts are the curated gameplay list.
# Photos come from Wikipedia summaries. Sport is shown under the name; country stays in the data.

SPORTS: dict[str, str] = {
    "michael-phelps": "Natação",
    "johannes-hosflot-klaebo": "Esqui cross-country",
    "paavo-nurmi": "Atletismo",
    "mark-spitz": "Natação",
    "carl-lewis": "Atletismo",
    "usain-bolt": "Atletismo",
    "ryan-lochte": "Natação",
    "matt-biondi": "Natação",
    "ole-einar-bjorndalen": "Biatlo",
    "bjorn-daehlie": "Esqui cross-country",
    "sawao-kato": "Ginástica",
    "takashi-ono": "Ginástica",
    "edoardo-mangiarotti": "Esgrima",
    "nikolai-andrianov": "Ginástica",
    "boris-shakhlin": "Ginástica",
    "alexei-nemov": "Ginástica",
    "vitaly-scherbo": "Ginástica",
    "birger-ruud": "Salto de esqui",
    "eric-heiden": "Patinação de velocidade",
    "sven-kramer": "Patinação de velocidade",
    "kjetil-andre-aamodt": "Esqui alpino",
    "ole-kristian-furuseth": "Esqui alpino",
    "armin-zoggeler": "Luge",
    "michael-jordan": "Basquete",
    "lebron-james": "Basquete",
    "kobe-bryant": "Basquete",
    "kevin-durant": "Basquete",
    "carmelo-anthony": "Basquete",
    "roger-federer": "Tênis",
    "rafael-nadal": "Tênis",
    "andy-murray": "Tênis",
    "novak-djokovic": "Tênis",
    "mo-farah": "Atletismo",
    "haile-gebrselassie": "Atletismo",
    "eliud-kipchoge": "Atletismo",
    "emil-zatopek": "Atletismo",
    "jesse-owens": "Atletismo",
    "bob-beamon": "Atletismo",
    "sergey-bubka": "Atletismo",
    "tommie-smith": "Atletismo",
    "michael-johnson": "Atletismo",
    "arthur-zanetti": "Ginástica",
    "robert-scheidt": "Vela",
    "torben-grael": "Vela",
    "gustavo-borges": "Natação",
    "cesar-cielo": "Natação",
    "shaun-white": "Snowboard",
    "larisa-latynina": "Ginástica",
    "katie-ledecky": "Natação",
    "marit-bjorgen": "Esqui cross-country",
    "birgit-fischer": "Canoagem",
    "jenny-thompson": "Natação",
    "dara-torres": "Natação",
    "emma-mckeon": "Natação",
    "natalie-coughlin": "Natação",
    "kristin-otto": "Natação",
    "amy-van-dyken": "Natação",
    "allison-schmitt": "Natação",
    "simone-biles": "Ginástica",
    "nadia-comaneci": "Ginástica",
    "svetlana-khorkina": "Ginástica",
    "shannon-miller": "Ginástica",
    "aly-raisman": "Ginástica",
    "gabby-douglas": "Ginástica",
    "rebeca-andrade": "Ginástica",
    "daiane-dos-santos": "Ginástica",
    "jade-barbosa": "Ginástica",
    "jackie-joyner-kersee": "Atletismo",
    "allyson-felix": "Atletismo",
    "florence-griffith-joyner": "Atletismo",
    "shelly-ann-fraser-pryce": "Atletismo",
    "elaine-thompson-herah": "Atletismo",
    "sifan-hassan": "Atletismo",
    "fanny-blankers-koen": "Atletismo",
    "wilma-rudolph": "Atletismo",
    "yelena-isinbayeva": "Atletismo",
    "steffi-graf": "Tênis",
    "serena-williams": "Tênis",
    "venus-williams": "Tênis",
    "monica-seles": "Tênis",
    "lindsey-vonn": "Esqui alpino",
    "mikaela-shiffrin": "Esqui alpino",
    "yuna-kim": "Patinação artística",
    "katarina-witt": "Patinação artística",
    "claudia-pechstein": "Patinação de velocidade",
    "janica-kostelic": "Esqui alpino",
    "ester-ledecka": "Esqui alpino",
    "marta": "Futebol",
    "formiga": "Futebol",
    "fabi-alvim": "Vôlei",
    "sheilla-castro": "Vôlei",
    "jaqueline-carvalho": "Vôlei",
    "maurren-maggi": "Atletismo",
    "sarah-menezes": "Judô",
}

MEN: list[tuple] = [
    ("michael-phelps", "Michael Phelps", "EUA", 1985, 28, 2000, "Michael_Phelps"),
    ("johannes-hosflot-klaebo", "Johannes Høsflot Klæbo", "Noruega", 1996, 13, 2018, "Johannes_Høsflot_Klæbo"),
    ("paavo-nurmi", "Paavo Nurmi", "Finlândia", 1897, 12, 1920, "Paavo_Nurmi"),
    ("mark-spitz", "Mark Spitz", "EUA", 1950, 11, 1968, "Mark_Spitz"),
    ("carl-lewis", "Carl Lewis", "EUA", 1961, 10, 1984, "Carl_Lewis"),
    ("usain-bolt", "Usain Bolt", "Jamaica", 1986, 8, 2004, "Usain_Bolt"),
    ("ryan-lochte", "Ryan Lochte", "EUA", 1984, 12, 2004, "Ryan_Lochte"),
    ("matt-biondi", "Matt Biondi", "EUA", 1965, 11, 1984, "Matt_Biondi"),
    ("ole-einar-bjorndalen", "Ole Einar Bjørndalen", "Noruega", 1974, 13, 1994, "Ole_Einar_Bjørndalen"),
    ("bjorn-daehlie", "Bjørn Dæhlie", "Noruega", 1967, 12, 1992, "Bjørn_Dæhlie"),
    ("sawao-kato", "Sawao Kato", "Japão", 1946, 12, 1968, "Sawao_Kato"),
    ("takashi-ono", "Takashi Ono", "Japão", 1931, 13, 1952, "Takashi_Ono_(gymnast)"),
    ("edoardo-mangiarotti", "Edoardo Mangiarotti", "Itália", 1919, 13, 1936, "Edoardo_Mangiarotti"),
    ("nikolai-andrianov", "Nikolai Andrianov", "URSS", 1952, 15, 1972, "Nikolai_Andrianov"),
    ("boris-shakhlin", "Boris Shakhlin", "URSS", 1932, 13, 1956, "Boris_Shakhlin"),
    ("alexei-nemov", "Alexei Nemov", "Rússia", 1976, 12, 1996, "Alexei_Nemov"),
    ("vitaly-scherbo", "Vitaly Scherbo", "Belarus", 1972, 10, 1992, "Vitaly_Scherbo"),
    ("birger-ruud", "Birger Ruud", "Noruega", 1911, 3, 1932, "Birger_Ruud"),
    ("eric-heiden", "Eric Heiden", "EUA", 1958, 5, 1980, "Eric_Heiden"),
    ("sven-kramer", "Sven Kramer", "Países Baixos", 1986, 9, 2006, "Sven_Kramer"),
    ("kjetil-andre-aamodt", "Kjetil André Aamodt", "Noruega", 1971, 8, 1992, "Kjetil_André_Aamodt"),
    ("ole-kristian-furuseth", "Ole Kristian Furuseth", "Noruega", 1967, 2, 1988, "Ole_Kristian_Furuseth"),
    ("armin-zoggeler", "Armin Zöggeler", "Itália", 1974, 6, 1994, "Armin_Zöggeler"),
    ("michael-jordan", "Michael Jordan", "EUA", 1963, 2, 1984, "Michael_Jordan"),
    ("lebron-james", "LeBron James", "EUA", 1984, 4, 2004, "LeBron_James"),
    ("kobe-bryant", "Kobe Bryant", "EUA", 1978, 2, 2008, "Kobe_Bryant"),
    ("kevin-durant", "Kevin Durant", "EUA", 1988, 4, 2012, "Kevin_Durant"),
    ("carmelo-anthony", "Carmelo Anthony", "EUA", 1984, 3, 2004, "Carmelo_Anthony"),
    ("roger-federer", "Roger Federer", "Suíça", 1981, 2, 2000, "Roger_Federer"),
    ("rafael-nadal", "Rafael Nadal", "Espanha", 1986, 2, 2004, "Rafael_Nadal"),
    ("andy-murray", "Andy Murray", "Reino Unido", 1987, 3, 2008, "Andy_Murray"),
    ("novak-djokovic", "Novak Djokovic", "Sérvia", 1987, 1, 2008, "Novak_Djokovic"),
    ("mo-farah", "Mo Farah", "Reino Unido", 1983, 4, 2008, "Mo_Farah"),
    ("haile-gebrselassie", "Haile Gebrselassie", "Etiópia", 1973, 2, 1996, "Haile_Gebrselassie"),
    ("eliud-kipchoge", "Eliud Kipchoge", "Quênia", 1984, 2, 2004, "Eliud_Kipchoge"),
    ("emil-zatopek", "Emil Zátopek", "Tchecoslováquia", 1922, 5, 1948, "Emil_Zátopek"),
    ("jesse-owens", "Jesse Owens", "EUA", 1913, 4, 1936, "Jesse_Owens"),
    ("bob-beamon", "Bob Beamon", "EUA", 1946, 1, 1968, "Bob_Beamon"),
    ("sergey-bubka", "Sergey Bubka", "Ucrânia", 1963, 1, 1988, "Sergey_Bubka"),
    ("tommie-smith", "Tommie Smith", "EUA", 1944, 2, 1968, "Tommie_Smith"),
    ("michael-johnson", "Michael Johnson", "EUA", 1967, 4, 1992, "Michael_Johnson_(sprinter)"),
    ("arthur-zanetti", "Arthur Zanetti", "Brasil", 1990, 2, 2012, "Arthur_Zanetti"),
    ("robert-scheidt", "Robert Scheidt", "Brasil", 1973, 5, 1996, "Robert_Scheidt"),
    ("torben-grael", "Torben Grael", "Brasil", 1960, 5, 1984, "Torben_Grael"),
    ("gustavo-borges", "Gustavo Borges", "Brasil", 1972, 4, 1992, "Gustavo_Borges"),
    ("cesar-cielo", "César Cielo", "Brasil", 1987, 3, 2008, "César_Cielo"),
    ("shaun-white", "Shaun White", "EUA", 1986, 3, 2006, "Shaun_White"),
]

WOMEN: list[tuple] = [
    ("larisa-latynina", "Larisa Latynina", "URSS", 1934, 18, 1956, "Larisa_Latynina"),
    ("katie-ledecky", "Katie Ledecky", "EUA", 1997, 14, 2012, "Katie_Ledecky"),
    ("marit-bjorgen", "Marit Bjørgen", "Noruega", 1980, 15, 2002, "Marit_Bjørgen"),
    ("birgit-fischer", "Birgit Fischer", "Alemanha", 1962, 12, 1980, "Birgit_Fischer"),
    ("jenny-thompson", "Jenny Thompson", "EUA", 1973, 12, 1992, "Jenny_Thompson"),
    ("dara-torres", "Dara Torres", "EUA", 1967, 12, 1984, "Dara_Torres"),
    ("emma-mckeon", "Emma McKeon", "Austrália", 1994, 14, 2016, "Emma_McKeon"),
    ("natalie-coughlin", "Natalie Coughlin", "EUA", 1982, 12, 2004, "Natalie_Coughlin"),
    ("kristin-otto", "Kristin Otto", "Alemanha Oriental", 1966, 6, 1988, "Kristin_Otto"),
    ("amy-van-dyken", "Amy Van Dyken", "EUA", 1973, 6, 1996, "Amy_Van_Dyken"),
    ("allison-schmitt", "Allison Schmitt", "EUA", 1990, 8, 2008, "Allison_Schmitt"),
    ("simone-biles", "Simone Biles", "EUA", 1997, 11, 2016, "Simone_Biles"),
    ("nadia-comaneci", "Nadia Comăneci", "Romênia", 1961, 9, 1976, "Nadia_Comăneci"),
    ("svetlana-khorkina", "Svetlana Khorkina", "Rússia", 1979, 7, 1996, "Svetlana_Khorkina"),
    ("shannon-miller", "Shannon Miller", "EUA", 1977, 7, 1992, "Shannon_Miller"),
    ("aly-raisman", "Aly Raisman", "EUA", 1994, 6, 2012, "Aly_Raisman"),
    ("gabby-douglas", "Gabby Douglas", "EUA", 1995, 3, 2012, "Gabby_Douglas"),
    ("rebeca-andrade", "Rebeca Andrade", "Brasil", 1999, 6, 2016, "Rebeca_Andrade"),
    ("daiane-dos-santos", "Daiane dos Santos", "Brasil", 1983, 0, 2004, "Daiane_dos_Santos"),
    ("jade-barbosa", "Jade Barbosa", "Brasil", 1991, 0, 2008, "Jade_Barbosa"),
    ("jackie-joyner-kersee", "Jackie Joyner-Kersee", "EUA", 1962, 6, 1984, "Jackie_Joyner-Kersee"),
    ("allyson-felix", "Allyson Felix", "EUA", 1985, 11, 2004, "Allyson_Felix"),
    ("florence-griffith-joyner", "Florence Griffith-Joyner", "EUA", 1959, 3, 1984, "Florence_Griffith_Joyner"),
    ("shelly-ann-fraser-pryce", "Shelly-Ann Fraser-Pryce", "Jamaica", 1986, 8, 2008, "Shelly-Ann_Fraser-Pryce"),
    ("elaine-thompson-herah", "Elaine Thompson-Herah", "Jamaica", 1992, 5, 2012, "Elaine_Thompson-Herah"),
    ("sifan-hassan", "Sifan Hassan", "Países Baixos", 1993, 6, 2016, "Sifan_Hassan"),
    ("fanny-blankers-koen", "Fanny Blankers-Koen", "Países Baixos", 1918, 4, 1936, "Fanny_Blankers-Koen"),
    ("wilma-rudolph", "Wilma Rudolph", "EUA", 1940, 3, 1956, "Wilma_Rudolph"),
    ("yelena-isinbayeva", "Yelena Isinbayeva", "Rússia", 1982, 3, 2004, "Yelena_Isinbayeva"),
    ("steffi-graf", "Steffi Graf", "Alemanha", 1969, 1, 1988, "Steffi_Graf"),
    ("serena-williams", "Serena Williams", "EUA", 1981, 4, 2000, "Serena_Williams"),
    ("venus-williams", "Venus Williams", "EUA", 1980, 5, 2000, "Venus_Williams"),
    ("monica-seles", "Monica Seles", "EUA", 1973, 0, 1996, "Monica_Seles"),
    ("lindsey-vonn", "Lindsey Vonn", "EUA", 1984, 3, 2002, "Lindsey_Vonn"),
    ("mikaela-shiffrin", "Mikaela Shiffrin", "EUA", 1995, 3, 2014, "Mikaela_Shiffrin"),
    ("yuna-kim", "Yuna Kim", "Coreia do Sul", 1990, 2, 2010, "Yuna_Kim"),
    ("katarina-witt", "Katarina Witt", "Alemanha Oriental", 1965, 4, 1984, "Katarina_Witt"),
    ("claudia-pechstein", "Claudia Pechstein", "Alemanha", 1972, 9, 1992, "Claudia_Pechstein"),
    ("janica-kostelic", "Janica Kostelić", "Croácia", 1982, 6, 1998, "Janica_Kostelić"),
    ("ester-ledecka", "Ester Ledecká", "República Tcheca", 1995, 3, 2014, "Ester_Ledecká"),
    ("marta", "Marta Vieira da Silva", "Brasil", 1986, 0, 2004, "Marta_(footballer)"),
    ("formiga", "Formiga", "Brasil", 1978, 0, 1996, "Formiga_(footballer)"),
    ("fabi-alvim", "Fabi Alvim", "Brasil", 1980, 2, 2000, "Fabiana_Alvim"),
    ("sheilla-castro", "Sheilla Castro", "Brasil", 1983, 2, 2004, "Sheilla_Castro"),
    ("jaqueline-carvalho", "Jaqueline Carvalho", "Brasil", 1983, 2, 2004, "Jaqueline_Carvalho"),
    ("maurren-maggi", "Maurren Maggi", "Brasil", 1976, 1, 2000, "Maurren_Maggi"),
    ("sarah-menezes", "Sarah Menezes", "Brasil", 1990, 1, 2008, "Sarah_Menezes"),
]


def to_items(rows: list[tuple]) -> list[dict]:
    items: list[dict] = []
    for item_id, name, country, birth, medals, debut, wiki in rows:
        items.append(
            {
                "id": item_id,
                "name": name,
                "sport": SPORTS[item_id],
                "country": country,
                "birthYear": birth,
                "medalCount": medals,
                "debutYear": debut,
                "wikipediaTitle": wiki,
                "wikiFallbacks": [("pt", wiki)],
            }
        )
    return items


def publish(
    key: str,
    rows: list[tuple],
    *,
    folder: str,
    colors: dict[str, str],
    photos_folder: str | None = None,
) -> None:
    assets = ROOT / "frontend/public/assets" / folder
    photo_root = photos_folder or folder
    items = enrich_photos(
        to_items(rows),
        photos_dir=ROOT / "frontend/public/assets" / photo_root / "photos",
        asset_prefix=f"/assets/{photo_root}/photos",
        label_key="name",
        placeholder_colors=colors,
    )
    for item in items:
        item.pop("wikiFallbacks", None)
    ok = sum(1 for item in items if item.get("photoOk"))
    payload = {
        "version": 1,
        "count": len(items),
        "fields": {
            "sport": "Discipline shown under the name during play",
            "country": "Country or historical NOC, kept off the card",
            "birthYear": "Year of birth, hidden until reveal",
            "medalCount": "Olympic medal total used for ranking",
            "debutYear": "Year of Olympic debut, hidden until reveal",
            "photoOk": "True when a usable JPG exists under photos/",
        },
        key: items,
    }
    write_dataset(assets / f"{key if key != 'olympianWomen' else 'olympian-women'}.json", payload)
    missing = [item["id"] for item in items if not item.get("photoOk")]
    print(f"{key}: {ok}/{len(items)} photos")
    if missing:
        print("  missing:", ", ".join(missing))


def main() -> None:
    publish(
        "olympians",
        MEN,
        folder="olympians",
        colors={
            "top": "#1a160c",
            "bottom": "#0c0e12",
            "accent": "#e0b03a",
            "text": "#f6f1e6",
        },
    )
    publish(
        "olympianWomen",
        WOMEN,
        folder="olympian-women",
        photos_folder="olympians",
        colors={
            "top": "#16181c",
            "bottom": "#0c0e12",
            "accent": "#d7dbe2",
            "text": "#f6f1e6",
        },
    )


if __name__ == "__main__":
    main()
