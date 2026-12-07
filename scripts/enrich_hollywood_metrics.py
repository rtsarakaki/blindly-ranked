#!/usr/bin/env python3
"""Enrich actors/actresses catalogs with heightCm and firstFilmYear.

Approximate but commonly cited values (cm + debut film year). Re-run after
regenerating person catalogs to keep metrics attached.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# name -> (heightCm, firstFilmYear)
ACTOR_METRICS: dict[str, tuple[int, int]] = {
    "Tom Hanks": (183, 1980),
    "Leonardo DiCaprio": (183, 1991),
    "Denzel Washington": (185, 1981),
    "Brad Pitt": (180, 1987),
    "Robert Downey Jr.": (174, 1970),
    "Johnny Depp": (178, 1984),
    "Morgan Freeman": (188, 1964),
    "Al Pacino": (170, 1969),
    "Robert De Niro": (178, 1965),
    "Tom Cruise": (170, 1981),
    "Will Smith": (188, 1992),
    "Matt Damon": (178, 1988),
    "George Clooney": (180, 1983),
    "Harrison Ford": (185, 1966),
    "Samuel L. Jackson": (189, 1972),
    "Christian Bale": (183, 1987),
    "Hugh Jackman": (190, 1994),
    "Keanu Reeves": (186, 1986),
    "Ryan Gosling": (184, 1997),
    "Chris Hemsworth": (190, 2009),
    "Chris Evans": (183, 2001),
    "Chris Pratt": (188, 2000),
    "Mark Ruffalo": (173, 1996),
    "Benedict Cumberbatch": (183, 2002),
    "Michael B. Jordan": (183, 2009),
    "Idris Elba": (189, 1999),
    "Daniel Craig": (178, 1992),
    "Joaquin Phoenix": (173, 1986),
    "Anthony Hopkins": (174, 1968),
    "Ian McKellen": (180, 1969),
    "Patrick Stewart": (178, 1975),
    "Jake Gyllenhaal": (182, 1991),
    "Ryan Reynolds": (188, 1999),
    "Timothée Chalamet": (178, 2014),
    "Adam Driver": (189, 2011),
    "Oscar Isaac": (174, 2006),
    "Pedro Pascal": (178, 2005),
    "Javier Bardem": (181, 1992),
    "Antonio Banderas": (174, 1982),
    "Sean Connery": (188, 1957),
    "Clint Eastwood": (193, 1955),
    "Jack Nicholson": (177, 1958),
    "Marlon Brando": (175, 1950),
    "Paul Newman": (177, 1954),
    "Steve McQueen": (177, 1956),
    "Dustin Hoffman": (166, 1967),
    "Gene Hackman": (188, 1961),
    "Robin Williams": (170, 1977),
    "Jim Carrey": (188, 1983),
    "Eddie Murphy": (175, 1982),
    "Steve Carell": (175, 2003),
    "Seth Rogen": (180, 2001),
    "Jonah Hill": (170, 2004),
    "Paul Rudd": (178, 1995),
    "Jason Statham": (178, 1998),
    "Dwayne Johnson": (196, 2001),
    "Vin Diesel": (182, 1999),
    "Bruce Willis": (183, 1980),
    "Arnold Schwarzenegger": (188, 1970),
    "Sylvester Stallone": (177, 1970),
    "Jackie Chan": (174, 1971),
    "Jet Li": (168, 1982),
    "Nicolas Cage": (183, 1981),
    "John Travolta": (188, 1975),
    "Kevin Costner": (185, 1981),
    "Mel Gibson": (177, 1977),
    "Russell Crowe": (182, 1990),
    "Hugh Grant": (180, 1987),
    "Colin Firth": (187, 1984),
    "Jude Law": (180, 1994),
    "Ewan McGregor": (178, 1994),
    "Orlando Bloom": (180, 1997),
    "Viggo Mortensen": (180, 1985),
    "Sean Penn": (173, 1981),
    "Edward Norton": (183, 1996),
    "Ralph Fiennes": (180, 1992),
    "Gary Oldman": (174, 1986),
    "Willem Dafoe": (175, 1981),
    "Jeff Goldblum": (194, 1974),
    "Bill Murray": (185, 1979),
    "Owen Wilson": (180, 1996),
    "Ben Stiller": (173, 1987),
    "Vince Vaughn": (196, 1996),
    "Matthew McConaughey": (182, 1993),
    "Woody Harrelson": (178, 1986),
    "John Goodman": (188, 1983),
    "Forest Whitaker": (188, 1982),
    "Jamie Foxx": (175, 1992),
    "Don Cheadle": (173, 1987),
    "Mahershala Ali": (178, 2001),
    "Chadwick Boseman": (183, 2008),
    "John David Washington": (178, 2017),
    "Lakeith Stanfield": (183, 2013),
    "Dev Patel": (185, 2008),
    "Riz Ahmed": (173, 2006),
    "Andrew Garfield": (180, 2007),
    "Tobey Maguire": (173, 1993),
    "Tom Holland": (173, 2012),
    "Austin Butler": (178, 2012),
    "Barry Keoghan": (173, 2016),
}

ACTRESS_METRICS: dict[str, tuple[int, int]] = {
    "Meryl Streep": (168, 1977),
    "Scarlett Johansson": (160, 1994),
    "Jennifer Lawrence": (175, 2008),
    "Natalie Portman": (160, 1994),
    "Emma Stone": (168, 2007),
    "Anne Hathaway": (173, 2001),
    "Sandra Bullock": (171, 1987),
    "Julia Roberts": (175, 1988),
    "Nicole Kidman": (180, 1983),
    "Cate Blanchett": (174, 1994),
    "Charlize Theron": (177, 1996),
    "Angelina Jolie": (169, 1993),
    "Halle Berry": (165, 1991),
    "Viola Davis": (165, 1996),
    "Michelle Yeoh": (163, 1985),
    "Zoe Saldaña": (170, 2000),
    "Gal Gadot": (178, 2009),
    "Margot Robbie": (168, 2008),
    "Zendaya": (178, 2017),
    "Florence Pugh": (162, 2014),
    "Anya Taylor-Joy": (173, 2015),
    "Saoirse Ronan": (168, 2007),
    "Emma Watson": (165, 2001),
    "Keira Knightley": (170, 1999),
    "Kate Winslet": (175, 1994),
    "Helen Mirren": (163, 1967),
    "Judi Dench": (155, 1964),
    "Maggie Smith": (165, 1956),
    "Julianne Moore": (160, 1990),
    "Amy Adams": (163, 1999),
    "Jessica Chastain": (163, 2008),
    "Reese Witherspoon": (156, 1991),
    "Jennifer Aniston": (164, 1993),
    "Courteney Cox": (165, 1987),
    "Lisa Kudrow": (173, 1994),
    "Sarah Jessica Parker": (160, 1984),
    "Gwyneth Paltrow": (175, 1991),
    "Cameron Diaz": (174, 1994),
    "Drew Barrymore": (163, 1980),
    "Winona Ryder": (161, 1986),
    "Uma Thurman": (180, 1987),
    "Penélope Cruz": (168, 1992),
    "Salma Hayek": (157, 1993),
    "Jennifer Lopez": (164, 1997),
    "Eva Mendes": (168, 1998),
    "Rachel McAdams": (163, 2002),
    "Blake Lively": (178, 2005),
    "Emily Blunt": (173, 2004),
    "Rosamund Pike": (174, 2002),
    "Rebecca Ferguson": (165, 2013),
    "Lupita Nyong'o": (165, 2013),
    "Janelle Monáe": (160, 2016),
    "Tessa Thompson": (163, 2010),
    "Brie Larson": (170, 2006),
    "Elizabeth Olsen": (168, 2011),
    "Sophie Turner": (175, 2013),
    "Maisie Williams": (155, 2015),
    "Millie Bobby Brown": (163, 2017),
    "Sydney Sweeney": (161, 2018),
    "Jenna Ortega": (155, 2013),
    "Ariana Grande": (153, 2011),
    "Lady Gaga": (155, 2018),
    "Beyoncé": (169, 2001),
    "Rihanna": (173, 2012),
    "Kirsten Dunst": (170, 1989),
    "Carey Mulligan": (170, 2009),
    "Olivia Colman": (163, 2007),
    "Emma Thompson": (173, 1989),
    "Sigourney Weaver": (182, 1977),
    "Glenn Close": (165, 1980),
    "Susan Sarandon": (170, 1970),
    "Diane Keaton": (169, 1970),
    "Whoopi Goldberg": (165, 1985),
    "Oprah Winfrey": (169, 1985),
    "Angela Bassett": (163, 1991),
    "Octavia Spencer": (163, 1996),
    "Taraji P. Henson": (163, 2001),
    "Regina King": (163, 1991),
    "Kerry Washington": (163, 1996),
    "Zoe Kravitz": (157, 2007),
    "Laura Dern": (178, 1985),
    "Tilda Swinton": (180, 1986),
    "Frances McDormand": (165, 1984),
    "Melissa McCarthy": (160, 1999),
    "Kristen Wiig": (174, 2006),
    "Tina Fey": (163, 2004),
    "Amy Poehler": (160, 2004),
    "Awkwafina": (157, 2018),
    "Constance Wu": (163, 2015),
    "Gemma Chan": (173, 2009),
    "Sandra Oh": (165, 1994),
    "Lucy Liu": (160, 1999),
    "Zhang Ziyi": (162, 1999),
    "Gong Li": (170, 1987),
    "Priyanka Chopra": (167, 2002),
    "Deepika Padukone": (174, 2006),
    "Ana de Armas": (168, 2015),
    "Eiza González": (173, 2013),
    "Daisy Ridley": (170, 2015),
    "Felicity Jones": (160, 2007),
}


def enrich(kind: str, metrics: dict[str, tuple[int, int]]) -> None:
    path = ROOT / "frontend" / "public" / "assets" / kind / f"{kind}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data[kind]
    missing: list[str] = []
    for item in items:
        name = item["name"]
        if name not in metrics:
            missing.append(name)
            item["heightCm"] = None
            item["firstFilmYear"] = None
            continue
        height_cm, first_film_year = metrics[name]
        item["heightCm"] = height_cm
        item["firstFilmYear"] = first_film_year
    data[kind] = items
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ok_h = sum(1 for i in items if isinstance(i.get("heightCm"), int) and i["heightCm"] >= 1)
    ok_y = sum(
        1 for i in items if isinstance(i.get("firstFilmYear"), int) and i["firstFilmYear"] > 0
    )
    print(f"{kind}: {len(items)} · heightCm {ok_h} · firstFilmYear {ok_y} · missing {len(missing)}")
    if missing:
        print("  missing:", ", ".join(missing))


def main() -> None:
    enrich("actors", ACTOR_METRICS)
    enrich("actresses", ACTRESS_METRICS)


if __name__ == "__main__":
    main()
