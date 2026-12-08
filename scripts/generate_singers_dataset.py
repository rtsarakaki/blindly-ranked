#!/usr/bin/env python3
"""Generate the singers catalog (cantores e cantoras) with Wikipedia photos.

Columns from the curated list:
  birth year, net worth in millions of USD (N/D → null), debut year.
Band rows replace fortune and debut for the named singers.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import (  # noqa: E402
    USER_AGENT,
    download_photo,
    enrich_photos,
    fetch_thumbnail,
    slugify,
    sync_photo_ok,
    write_dataset,
)

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "singers"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "singers.json"
README_PATH = OUT_DIR / "README.md"
ASSET_PREFIX = "/assets/singers/photos"

# name → (group, net worth millions, debut year). Replaces the solo row.
BAND_FIXES: dict[str, tuple[str, int, int]] = {
    "Freddie Mercury": ("Queen", 300, 1973),
    "Bono": ("U2", 170, 1980),
    "Mick Jagger": ("Rolling Stones", 250, 1964),
    "Axl Rose": ("Guns N' Roses", 100, 1987),
    "Kurt Cobain": ("Nirvana", 75, 1989),
    "Jon Bon Jovi": ("Bon Jovi", 130, 1984),
    "Adam Levine": ("Maroon 5", 100, 2002),
    "Chris Martin": ("Coldplay", 100, 2000),
}

NAME_FIXES = {
    "Gusttavo Mioto": "Gustavo Mioto",
}

# Disambiguation only. Everyone else uses the name with spaces as underscores.
WIKI_EN: dict[str, str] = {
    "Prince": "Prince_(musician)",
    "Sting": "Sting_(musician)",
    "Drake": "Drake_(musician)",
    "Usher": "Usher_(musician)",
    "Pitbull": "Pitbull_(rapper)",
    "Sia": "Sia_(musician)",
    "P!nk": "Pink_(singer)",
    "Madonna": "Madonna_(entertainer)",
    "Ozuna": "Ozuna_(singer)",
    "Maluma": "Maluma_(singer)",
    "Roberto Carlos": "Roberto_Carlos_(singer)",
    "Fábio Jr.": "Fábio_Júnior",
    "Daniel": "Daniel_(Brazilian_singer)",
    "Bruno (Bruno & Marrone)": "Bruno_&_Marrone",
    "Marrone": "Bruno_&_Marrone",
    "Jorge (Jorge & Mateus)": "Jorge_&_Mateus",
    "Mateus (Jorge & Mateus)": "Jorge_&_Mateus",
    "Henrique (Henrique & Juliano)": "Henrique_&_Juliano",
    "Juliano (Henrique & Juliano)": "Henrique_&_Juliano",
    "Zé Neto": "Zé_Neto_&_Cristiano",
    "Cristiano (Zé Neto & Cristiano)": "Zé_Neto_&_Cristiano",
    "Chitãozinho": "Chitãozinho_&_Xororó",
    "Xororó": "Chitãozinho_&_Xororó",
    "Zezé Di Camargo": "Zezé_Di_Camargo_&_Luciano",
    "Luciano": "Luciano_Camargo",
    "Leonardo": "Leonardo_(Brazilian_singer)",
    "Belo": "Belo_(singer)",
    "Alok": "Alok_(DJ)",
    "Péricles": "Péricles_(singer)",
    "Ferrugem": "Ferrugem_(singer)",
    "Belchior": "Belchior_(singer)",
    "Fagner": "Raimundo_Fagner",
    "Simone": "Simone_Bittencourt_de_Oliveira",
    "Sandy": "Sandy_(Brazilian_singer)",
    "Melody": "Melody_(Brazilian_singer)",
    "Priscilla": "Priscilla_Alcântara",
    "Tiê": "Tiê_(singer)",
    "Céu": "Céu_(singer)",
    "Iza": "IZA_(singer)",
    "Anitta": "Anitta_(singer)",
    "Ludmilla": "Ludmilla_(singer)",
    "Joelma": "Joelma_(singer)",
    "Lexa": "Lexa_(singer)",
    "Alcione": "Alcione_(singer)",
    "Ana Carolina": "Ana_Carolina_(singer)",
    "Gabriela Rocha": "Gabriela_Rocha_(singer)",
    "Gretchen": "Gretchen_(singer)",
    "Teresa Cristina": "Teresa_Cristina_(singer)",
    "MC Kevinho": "Kevinho",
    "Gustavo Mioto": "Gustavo_Mioto",
}

WIKI_PT: dict[str, str] = {
    "Roberto Carlos": "Roberto_Carlos_(cantor)",
    "Fábio Jr.": "Fábio_Júnior",
    "Daniel": "Daniel_(cantor)",
    "Bruno (Bruno & Marrone)": "Bruno_(cantor)",
    "Marrone": "Marrone",
    "Jorge (Jorge & Mateus)": "Jorge_&_Mateus",
    "Mateus (Jorge & Mateus)": "Jorge_&_Mateus",
    "Henrique (Henrique & Juliano)": "Henrique_&_Juliano",
    "Juliano (Henrique & Juliano)": "Henrique_&_Juliano",
    "Zé Neto": "Zé_Neto_&_Cristiano",
    "Cristiano (Zé Neto & Cristiano)": "Zé_Neto_&_Cristiano",
    "Luciano": "Luciano_Camargo",
    "Leonardo": "Leonardo_(cantor)",
    "Belo": "Belo_(cantor)",
    "Péricles": "Péricles_(cantor)",
    "Ferrugem": "Ferrugem_(cantor)",
    "Belchior": "Belchior_(cantor)",
    "Fagner": "Raimundo_Fagner",
    "Simone": "Simone_(cantora)",
    "Sandy": "Sandy_(cantora)",
    "Melody": "Melody_(cantora)",
    "Priscilla": "Priscilla_Alcântara",
    "Céu": "Céu_(cantora)",
    "Iza": "IZA_(cantora)",
    "Joelma": "Joelma_(cantora)",
    "Alcione": "Alcione_(cantora)",
    "Ana Carolina": "Ana_Carolina",
    "Gretchen": "Gretchen",
    "Teresa Cristina": "Teresa_Cristina",
    "MC Livinho": "MC_Livinho",
    "MC Hariel": "Hariel",
    "Gabriel o Pensador": "Gabriel_o_Pensador",
    "Baby do Brasil": "Baby_do_Brasil",
}

MALE_INTL = """
1	Michael Jackson	1958	400	1972
2	Elvis Presley	1935	500	1956
3	Freddie Mercury	1946	N/D	1985
4	Elton John	1947	300	1969
5	David Bowie	1947	140	1967
6	John Lennon	1940	100	1970
7	Paul McCartney	1942	100	1970
8	George Michael	1963	120	1987
9	Prince	1958	100	1978
10	Stevie Wonder	1950	100	1962
11	Bob Dylan	1941	125	1962
12	Bruce Springsteen	1949	140	1973
13	Mick Jagger	1943	N/D	1985
14	Bono	1960	N/D
15	Sting	1951	100	1985
16	Rod Stewart	1945	250	1969
17	Phil Collins	1951	150	1981
18	Lionel Richie	1949	100	1982
19	Billy Joel	1949	160	1971
20	Eric Clapton	1945	100	1970
21	Frank Sinatra	1915	150	1946
22	Nat King Cole	1919	N/D	1944
23	Louis Armstrong	1901	N/D
24	Ray Charles	1930	75	1957
25	James Brown	1933	100	1958
26	Marvin Gaye	1939	25	1961
27	Sam Cooke	1931	N/D	1958
28	Otis Redding	1941	N/D	1964
29	Barry White	1944	100	1973
30	Luther Vandross	1951	35	1981
31	Justin Bieber	1994	150	2010
32	Justin Timberlake	1981	88	2002
33	Bruno Mars	1985	150	2010
34	The Weeknd	1990	100	2013
35	Ed Sheeran	1991	150	2011
36	Harry Styles	1994	30	2017
37	Shawn Mendes	1998	25	2015
38	Charlie Puth	1991	15	2016
39	Sam Smith	1992	30	2014
40	Adam Levine	1979	N/D
41	Chris Martin	1977	N/D
42	James Blunt	1974	20	2004
43	Robbie Williams	1974	75	1997
44	Enrique Iglesias	1975	70	1995
45	Ricky Martin	1971	70	1991
46	Luis Miguel	1970	60	1982
47	Julio Iglesias	1943	300	1969
48	Alejandro Sanz	1968	25	1991
49	Marc Anthony	1968	30	1991
50	Bad Bunny	1994	N/D	2018
51	Daddy Yankee	1976	N/D	1995
52	Maluma	1994	N/D	2012
53	J Balvin	1985	N/D	2010
54	Ozuna	1992	N/D	2017
55	Rauw Alejandro	1993	N/D	2020
56	Post Malone	1995	80	2016
57	Eminem	1972	220	1996
58	Drake	1986	170	2010
59	Kanye West	1977	160	2004
60	Jay-Z	1969	100	1996
61	Kendrick Lamar	1987	40	2011
62	Snoop Dogg	1971	35	1993
63	50 Cent	1975	30	2003
64	Pitbull	1981	25	2004
65	Akon	1973	35	2004
66	Chris Brown	1989	50	2005
67	Usher	1978	80	1994
68	Ne-Yo	1979	15	2006
69	John Legend	1978	15	2004
70	Michael Bublé	1975	75	2003
71	Andrea Bocelli	1958	90	1994
72	Luciano Pavarotti	1935	100	1979
73	Plácido Domingo	1941	50	1968
74	Axl Rose	1962	N/D
75	Kurt Cobain	1967	N/D
76	Chris Cornell	1964	N/D	1999
77	Eddie Vedder	1964	N/D	2007
78	Robert Plant	1948	100	1982
79	Ozzy Osbourne	1948	100	1980
80	James Hetfield	1963	N/D
81	Dave Grohl	1969	N/D	1995
82	Liam Gallagher	1972	N/D	2017
83	Noel Gallagher	1967	N/D	2011
84	Morrissey	1959	N/D	1988
85	Thom Yorke	1968	N/D	2006
86	Steven Tyler	1948	N/D
87	Jon Bon Jovi	1962	130	1990
88	Bryan Adams	1959	100	1980
"""

MALE_BR = """
89	Roberto Carlos	1941	140	1961
90	Caetano Veloso	1942	N/D	1967
91	Gilberto Gil	1942	N/D	1967
92	Chico Buarque	1944	N/D	1966
93	Milton Nascimento	1942	N/D	1967
94	Djavan	1949	N/D	1976
95	Ney Matogrosso	1941	N/D	1975
96	Jorge Ben Jor	1939	N/D	1963
97	Tim Maia	1942	N/D	1970
98	Erasmo Carlos	1941	N/D	1965
99	Raul Seixas	1945	N/D	1968
100	Cazuza	1958	N/D	1985
101	Renato Russo	1960	N/D	1994
102	Lulu Santos	1953	N/D	1982
103	Fábio Jr.	1953	N/D	1975
104	Zeca Pagodinho	1959	N/D	1986
105	Martinho da Vila	1938	N/D	1969
106	Paulinho da Viola	1942	N/D	1968
107	Zé Ramalho	1949	N/D	1978
108	Alceu Valença	1946	N/D	1972
109	Geraldo Azevedo	1945	N/D	1972
110	Belchior	1946	N/D	1974
111	Seu Jorge	1970	N/D	2001
112	Alexandre Pires	1976	N/D	2001
113	Belo	1974	N/D	2000
114	Thiaguinho	1983	N/D	2012
115	Péricles	1969	N/D	2012
116	Dilsinho	1992	N/D	2014
117	Ferrugem	1988	N/D	2015
118	Luan Santana	1991	N/D	2009
119	Gusttavo Lima	1989	N/D	2009
120	Michel Teló	1981	N/D	2009
121	Zezé Di Camargo	1962	N/D	1991
122	Luciano	1973	N/D	1991
123	Leonardo	1963	N/D	1995
124	Daniel	1968	N/D	1998
125	Chitãozinho	1954	N/D	1970
126	Xororó	1957	N/D	1970
127	Bruno (Bruno & Marrone)	1969	N/D	1994
128	Marrone	1964	N/D	1994
129	Eduardo Costa	1979	N/D	2003
130	Cristiano Araújo	1986	N/D	2011
131	Jorge (Jorge & Mateus)	1982	N/D	2007
132	Mateus (Jorge & Mateus)	1986	N/D	2007
133	Wesley Safadão	1988	N/D	2015
134	Gusttavo Mioto	1997	N/D	2012
135	Zé Neto	1990	N/D	2012
136	Cristiano (Zé Neto & Cristiano)	1988	N/D	2012
137	Henrique (Henrique & Juliano)	1989	N/D	2012
138	Juliano (Henrique & Juliano)	1990	N/D	2012
139	Alok	1991	N/D	2008
140	MC Kevinho	1998	N/D
141	MC Livinho	1994	N/D
142	MC Hariel	1997	N/D
143	MC Ryan SP	2001	N/D
144	Emicida	1985	N/D	2009
145	Criolo	1975	N/D	2006
146	Mano Brown	1970	N/D	2016
147	Gabriel o Pensador	1974	N/D	1993
148	Projota	1986	N/D	2014
149	Seu Jorge	1970	N/D	2001
150	Fagner	1949	N/D	1973
"""

FEMALE_INTL = """
1	Madonna	1958	—	300	1983
2	Beyoncé	1981	Destiny's Child	200	2003
3	Taylor Swift	1989	—	200	2006
4	Rihanna	1988	—	250	2005
5	Lady Gaga	1986	—	170	2008
6	Adele	1988	—	120	2008
7	Whitney Houston	1963	—	200	1985
8	Mariah Carey	1969	—	200	1990
9	Celine Dion	1968	—	200	1981
10	Britney Spears	1981	—	100	1999
11	Christina Aguilera	1980	—	75	1999
12	Shakira	1977	—	95	1991
13	Jennifer Lopez	1969	—	80	1999
14	Alicia Keys	1981	—	65	2001
15	Amy Winehouse	1983	—	30	2003
16	Tina Turner	1939	—	100	1974
17	Aretha Franklin	1942	—	75	1961
18	Diana Ross	1944	The Supremes	100	1970
19	Cher	1946	—	100	1965
20	Barbra Streisand	1942	—	150	1963
21	Dolly Parton	1946	—	100	1967
22	Lana Del Rey	1985	—	25	2010
23	Miley Cyrus	1992	—	55	2007
24	Ariana Grande	1993	—	80	2013
25	Selena Gomez	1992	Selena Gomez & the Scene	30	2009
26	Demi Lovato	1992	—	25	2008
27	Katy Perry	1984	—	100	2001
28	Billie Eilish	2001	—	35	2019
29	Olivia Rodrigo	2003	—	20	2021
30	Dua Lipa	1995	—	40	2017
31	Sabrina Carpenter	1999	—	15	2015
32	Sia	1975	—	25	1997
33	P!nk	1979	—	90	2000
34	Avril Lavigne	1984	—	40	2002
35	Gwen Stefani	1969	No Doubt	60	2004
36	Alanis Morissette	1974	—	75	1991
37	Sheryl Crow	1962	—	35	1993
38	Norah Jones	1979	—	50	2002
39	Etta James	1938	—	30	1960
40	Nina Simone	1933	—	20	1959
41	Ella Fitzgerald	1917	—	40	1956
42	Billie Holiday	1915	—	25	1952
43	Sarah Vaughan	1924	—	20	1950
44	Diana Krall	1964	—	15	1993
45	Jennifer Hudson	1981	—	5	2008
46	Kelly Clarkson	1982	—	30	2003
47	Leona Lewis	1985	—	20	2007
48	Jessie J	1988	—	15	2011
49	Florence Welch	1986	Florence + The Machine	20	2009
50	Björk	1965	—	20	1977
51	Enya	1961	—	80	1987
52	Kylie Minogue	1968	—	80	1988
53	Annie Lennox	1954	Eurythmics	80	1992
54	Cyndi Lauper	1953	—	50	1983
55	Gloria Estefan	1957	Miami Sound Machine	100	1977
56	Camila Cabello	1997	—	20	2018
57	Karol G	1991	—	20	2017
58	Rosalía	1992	—	10	2017
59	Becky G	1997	—	10	2013
60	Natti Natasha	1986	—	5	2012
"""

FEMALE_BR = """
61	Anitta	1993	—	15	2013
62	Ludmilla	1995	—	5	2014
63	Ivete Sangalo	1972	—	20	1999
64	Claudia Leitte	1980	Babado Novo	10	2003
65	Daniela Mercury	1965	—	15	1991
66	Marisa Monte	1967	—	10	1989
67	Elis Regina	1945	—	N/D	1961
68	Gal Costa	1945	—	N/D	1969
69	Maria Bethânia	1946	—	N/D	1965
70	Rita Lee	1947	Os Mutantes	N/D	1970
71	Elza Soares	1930	—	N/D	1960
72	Alcione	1947	—	N/D	1975
73	Beth Carvalho	1946	—	N/D	1965
74	Clara Nunes	1942	—	N/D	1966
75	Elba Ramalho	1951	—	N/D	1979
76	Fafá de Belém	1956	—	N/D	1976
77	Simone	1949	—	N/D	1973
78	Zizi Possi	1956	—	N/D	1978
79	Adriana Calcanhotto	1965	—	N/D	1990
80	Vanessa da Mata	1976	—	N/D	2002
81	Ana Carolina	1974	—	N/D	1999
82	Cássia Eller	1962	—	N/D	1990
83	Pitty	1977	—	N/D	2003
84	Paula Toller	1962	Kid Abelha	N/D	1984
85	Fernanda Abreu	1961	Blitz	N/D	1990
86	Sandy	1983	Sandy & Junior	N/D	2010
87	Wanessa Camargo	1982	—	N/D	2000
88	Kelly Key	1983	—	N/D	2001
89	Paula Fernandes	1984	—	N/D	2006
90	Marília Mendonça	1995	—	N/D	2015
91	Maiara	1987	Maiara & Maraisa	N/D	2015
92	Maraisa	1987	Maiara & Maraisa	N/D	2015
93	Simone Mendes	1984	Simone & Simaria	N/D	2012
94	Naiara Azevedo	1989	—	N/D	2016
95	Lauana Prado	1989	—	N/D	2018
96	Roberta Miranda	1956	—	N/D	1986
97	Iza	1990	—	N/D	2018
98	Gloria Groove	1995	—	N/D	2017
99	Pabllo Vittar	1994	—	N/D	2017
100	Liniker	1995	Liniker e os Caramelows	N/D	2016
101	Marina Sena	1996	—	N/D	2021
102	Duda Beat	1987	—	N/D	2018
103	Pocah	1994	—	N/D
104	Lexa	1995	—	N/D	2015
105	MC Carol	1993	—	N/D
106	MC Rebecca	1998	—	N/D
107	Tati Quebra Barraco	1979	—	N/D
108	Gaby Amarantos	1978	—	N/D	2012
109	Joelma	1974	Calypso	N/D	1999
110	Solange Almeida	1974	Aviões do Forró	N/D	2016
111	Maria Gadú	1986	—	N/D	2009
112	Tiê	1980	—	N/D	2009
113	Tulipa Ruiz	1978	—	N/D	2010
114	Céu	1980	—	N/D	2005
115	Mallu Magalhães	1992	—	N/D	2008
116	Roberta Sá	1980	—	N/D	2005
117	Teresa Cristina	1968	—	N/D	2002
118	Luedji Luna	1987	—	N/D	2017
119	Maria Rita	1977	—	N/D	2003
120	Mônica Salmaso	1971	—	N/D	1995
121	Mariene de Castro	1978	—	N/D	2004
122	Sandra de Sá	1955	—	N/D	1980
123	Baby do Brasil	1952	Novos Baianos	N/D	1978
124	Marina Lima	1955	—	N/D	1979
125	Angela Ro Ro	1949	—	N/D	1979
126	Wanderléa	1946	—	N/D	1963
127	Gretchen	1959	—	N/D	1978
128	Perlla	1988	—	N/D	2006
129	Melody	2007	—	N/D
130	Luísa Sonza	1998	—	N/D	2019
131	Manu Gavassi	1993	—	N/D	2010
132	Priscilla	1996	—	N/D	2008
133	Giulia Be	1999	—	N/D	2022
134	Carol Biazin	1997	—	N/D	2021
135	Danni Carlos	1975	—	N/D	2003
136	Aline Barros	1976	—	N/D	1995
137	Cassiane	1973	—	N/D	1990
138	Fernanda Brum	1976	—	N/D	1993
139	Gabriela Rocha	1994	—	N/D	2012
140	Bruna Karla	1989	—	N/D	2001
"""

FEMALE_INTL_TAIL = """
141	Maren Morris	1990	—	N/D	2016
142	Kacey Musgraves	1988	—	N/D	2007
143	Carrie Underwood	1983	—	N/D	2005
144	Shania Twain	1965	—	100	1993
145	Faith Hill	1967	—	40	1993
146	Reba McEntire	1955	—	75	1977
147	Miranda Lambert	1983	—	N/D	2005
148	LeAnn Rimes	1982	—	40	1996
149	Joni Mitchell	1943	—	20	1968
150	Joan Baez	1941	—	10	1960
"""

EMPTY = {"", "—", "-", "–", "N/D", "N/A", "n/d"}


def parse_optional(token: str | None) -> int | None:
    if token is None:
        return None
    cleaned = token.strip()
    if cleaned in EMPTY:
        return None
    return int(cleaned)


def parse_group(token: str | None) -> str | None:
    if token is None:
        return None
    cleaned = token.strip()
    if cleaned in EMPTY:
        return None
    return cleaned


def wiki_default(name: str) -> str:
    return name.replace(" ", "_")


def rows_from_block(
    block: str,
    *,
    origin: str | None,
    with_group: bool,
) -> list[dict]:
    rows: list[dict] = []
    for line in block.strip().splitlines():
        parts = [part.strip() for part in line.split("\t")]
        if parts and parts[0].isdigit():
            parts = parts[1:]
        if len(parts) < 2 or not parts[0]:
            continue
        name = NAME_FIXES.get(parts[0], parts[0])
        birth_year = int(parts[1])
        if with_group:
            group = parse_group(parts[2] if len(parts) > 2 else None)
            worth = parse_optional(parts[3] if len(parts) > 3 else None)
            debut = parse_optional(parts[4] if len(parts) > 4 else None)
        else:
            group = None
            worth = parse_optional(parts[2] if len(parts) > 2 else None)
            debut = parse_optional(parts[3] if len(parts) > 3 else None)
        if name in BAND_FIXES:
            group, worth, debut = BAND_FIXES[name]
        rows.append(
            {
                "name": name,
                "birthYear": birth_year,
                "group": group,
                "netWorthMillions": worth,
                "debutYear": debut,
                "origin": origin,
            }
        )
    return rows


def build_singers() -> list[dict]:
    raw = (
        rows_from_block(MALE_INTL, origin=None, with_group=False)
        + rows_from_block(MALE_BR, origin="Brasil", with_group=False)
        + rows_from_block(FEMALE_INTL, origin=None, with_group=True)
        + rows_from_block(FEMALE_BR, origin="Brasil", with_group=True)
        + rows_from_block(FEMALE_INTL_TAIL, origin=None, with_group=True)
    )
    seen: set[str] = set()
    singers: list[dict] = []
    for row in raw:
        item_id = slugify(row["name"])
        if item_id in seen:
            continue
        seen.add(item_id)
        name = row["name"]
        en_title = WIKI_EN.get(name, wiki_default(name))
        item: dict = {
            "id": item_id,
            "name": name,
            "wikipediaTitle": en_title,
            "birthYear": row["birthYear"],
            "group": row["group"],
            "netWorthMillions": row["netWorthMillions"],
            "debutYear": row["debutYear"],
            "photo": f"{ASSET_PREFIX}/{item_id}.jpg",
            "photoSource": None,
            "photoOk": False,
        }
        if row["origin"]:
            item["origin"] = row["origin"]
            pt_title = WIKI_PT.get(name, wiki_default(name))
            item["wikiFallbacks"] = [["pt", pt_title]]
        singers.append(item)
    return singers


def opensearch_title(query: str, lang: str) -> str | None:
    params = urllib.parse.urlencode(
        {
            "action": "opensearch",
            "search": query,
            "limit": "1",
            "namespace": "0",
            "format": "json",
        }
    )
    url = f"https://{lang}.wikipedia.org/w/api.php?{params}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    if (
        isinstance(payload, list)
        and len(payload) > 1
        and isinstance(payload[1], list)
        and payload[1]
        and isinstance(payload[1][0], str)
    ):
        return payload[1][0].replace(" ", "_")
    return None


def backfill_missing(items: list[dict]) -> None:
    missing = [item for item in items if not item.get("photoOk")]
    if not missing:
        return
    print(f"Backfilling {len(missing)} photos")
    for item in missing:
        name = str(item["name"])
        bare = re.sub(r"\s*\([^)]*\)", "", name).strip()
        queries: list[tuple[str, str]] = []
        if item.get("origin") == "Brasil":
            queries.append((f"{bare} cantor", "pt"))
            queries.append((bare, "pt"))
        queries.append((bare, "en"))
        queries.append((name, "en"))
        dest = PHOTOS_DIR / f"{item['id']}.jpg"
        saved = False
        for query, lang in queries:
            title = opensearch_title(query, lang)
            time.sleep(0.35)
            if not title:
                continue
            source = fetch_thumbnail(title, lang)
            time.sleep(0.25)
            if source and download_photo(source, dest):
                item["photo"] = f"{ASSET_PREFIX}/{item['id']}.jpg"
                item["photoSource"] = source
                item["photoOk"] = True
                item["wikipediaTitle"] = title
                svg = PHOTOS_DIR / f"{item['id']}.svg"
                if svg.exists():
                    svg.unlink()
                saved = True
                print(f"  filled {name} via {lang}:{title}")
                break
        if not saved:
            print(f"  still missing {name}")


def write_readme() -> None:
    README_PATH.write_text(
        """# Cantores e cantoras

`singers.json` — pool único de cantores e cantoras para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth |
| `group` | Band or duo when the debut year is the group's; omitted for solo |
| `origin` | `Brasil` for the Brazilian pool |
| `netWorthMillions` | Approximate net worth in millions of USD; null when unknown |
| `debutYear` | Solo debut, or group debut when `group` is set; null when unknown |
| `photo` | Local path under `/assets/singers/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Honesty

Birth years, fortunes and debut years are the curated gameplay list. Fortunes are approximate millions of USD, not audited figures. Photos prefer Wikimedia. Seu Jorge was listed twice and is stored once. Gustavo Mioto corrects the list spelling Gusttavo Mioto.

Eight singers use the band row instead of the solo row: Freddie Mercury (Queen), Bono (U2), Mick Jagger (Rolling Stones), Axl Rose (Guns N' Roses), Kurt Cobain (Nirvana), Jon Bon Jovi (Bon Jovi), Adam Levine (Maroon 5), Chris Martin (Coldplay).

## Regenerate

```bash
python3 scripts/generate_singers_dataset.py
python3 scripts/generate_singers_dataset.py --sync-photos
python3 scripts/fill_missing_media.py --only=singers
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    singers = build_singers()
    print(f"Building {len(singers)} singers")
    enriched = enrich_photos(
        singers,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        sleep_summary=0.45,
        sleep_download=0.3,
        placeholder_colors={
            "top": "#3a1020",
            "bottom": "#14070c",
            "accent": "#f6d58a",
            "text": "#f8f1e6",
        },
    )
    backfill_missing(enriched)
    ok = sum(1 for singer in enriched if singer["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "birthYear": "Year of birth for ranking",
                "group": "Band or duo; omitted when the career ranked is solo",
                "origin": "Brasil for the Brazilian pool",
                "netWorthMillions": "Approximate net worth in millions of USD; null when unknown",
                "debutYear": "Solo or group debut year; null when unknown",
                "photoOk": "True when a usable JPG exists under photos/",
            },
            "singers": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} singers; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "singers")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
