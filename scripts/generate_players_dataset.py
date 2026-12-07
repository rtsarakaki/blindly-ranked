#!/usr/bin/env python3
"""Generate 500 famous football players dataset with stats and Wikipedia photos."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "frontend" / "public" / "assets" / "players"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "players.json"
README_PATH = OUT_DIR / "README.md"

USER_AGENT = "BlindlyRankedBot/1.0 (educational project; local dataset build)"

TARGET_COUNT = 500
MIN_JPG_BYTES = 1000


def slugify(name: str) -> str:
    s = name.lower()
    s = s.replace("'", "").replace(".", "")
    s = re.sub(r"[àáâãäå]", "a", s)
    s = re.sub(r"[èéêë]", "e", s)
    s = re.sub(r"[ìíîï]", "i", s)
    s = re.sub(r"[òóôõö]", "o", s)
    s = re.sub(r"[ùúûü]", "u", s)
    s = re.sub(r"[ñ]", "n", s)
    s = re.sub(r"[ç]", "c", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def build_players() -> list[dict]:
    # Curated famous players (deduped later, then truncated to TARGET_COUNT)
    data: list[tuple[str, str, str, str, int, int, int | None]] = [
        # GK
        ("Lev Yashin", "Lev_Yashin", "GK", "Russia", 0, 812, 270),
        ("Gianluigi Buffon", "Gianluigi_Buffon", "GK", "Italy", 0, 1124, 480),
        ("Iker Casillas", "Iker_Casillas", "GK", "Spain", 0, 975, 420),
        ("Manuel Neuer", "Manuel_Neuer", "GK", "Germany", 0, 780, 310),
        ("Peter Schmeichel", "Peter_Schmeichel", "GK", "Denmark", 1, 756, 290),
        ("Oliver Kahn", "Oliver_Kahn", "GK", "Germany", 0, 735, 280),
        ("Dino Zoff", "Dino_Zoff", "GK", "Italy", 0, 795, 300),
        ("Edwin van der Sar", "Edwin_van_der_Sar", "GK", "Netherlands", 1, 902, 350),
        ("Petr Čech", "Petr_Čech", "GK", "Czech Republic", 0, 830, 340),
        ("Thibaut Courtois", "Thibaut_Courtois", "GK", "Belgium", 0, 620, 230),
        ("Alisson", "Alisson_Becker", "GK", "Brazil", 1, 450, 180),
        ("Keylor Navas", "Keylor_Navas", "GK", "Costa Rica", 0, 620, 210),
        ("Jan Oblak", "Jan_Oblak", "GK", "Slovenia", 0, 480, 200),
        ("Marc-André ter Stegen", "Marc-André_ter_Stegen", "GK", "Germany", 0, 520, 190),
        ("Hugo Lloris", "Hugo_Lloris", "GK", "France", 0, 750, 250),
        ("David de Gea", "David_de_Gea", "GK", "Spain", 0, 620, 200),
        ("Gianluigi Donnarumma", "Gianluigi_Donnarumma", "GK", "Italy", 0, 380, 130),
        ("Emiliano Martínez", "Emiliano_Martínez", "GK", "Argentina", 0, 360, 140),
        ("Cláudio Taffarel", "Cláudio_Taffarel", "GK", "Brazil", 0, 550, 180),
        ("Rogério Ceni", "Rogério_Ceni", "GK", "Brazil", 131, 1237, 380),
        ("José Luis Chilavert", "José_Luis_Chilavert", "GK", "Paraguay", 67, 720, 250),
        ("René Higuita", "René_Higuita", "GK", "Colombia", 41, 580, 160),
        ("Fabien Barthez", "Fabien_Barthez", "GK", "France", 0, 620, 210),
        ("Sergio Romero", "Sergio_Romero", "GK", "Argentina", 0, 520, 170),
        ("Pepe Reina", "Pepe_Reina", "GK", "Spain", 0, 850, 280),
        ("Joe Hart", "Joe_Hart", "GK", "England", 0, 620, 180),
        ("David Seaman", "David_Seaman", "GK", "England", 0, 740, 260),
        ("Gordon Banks", "Gordon_Banks", "GK", "England", 0, 590, 220),
        ("Sepp Maier", "Sepp_Maier", "GK", "Germany", 0, 710, 250),
        ("Jean-Marie Pfaff", "Jean-Marie_Pfaff", "GK", "Belgium", 0, 620, 200),
        ("Michel Preud'homme", "Michel_Preud'homme", "GK", "Belgium", 0, 580, 190),
        ("Andrés Palop", "Andrés_Palop", "GK", "Spain", 0, 420, 140),
        ("Santiago Cañizares", "Santiago_Cañizares", "GK", "Spain", 0, 560, 180),
        ("Vítor Baía", "Vítor_Baía", "GK", "Portugal", 0, 700, 240),
        ("Rui Patrício", "Rui_Patrício", "GK", "Portugal", 0, 700, 220),
        ("Wojciech Szczęsny", "Wojciech_Szczęsny", "GK", "Poland", 0, 520, 180),
        ("Samir Handanović", "Samir_Handanović", "GK", "Slovenia", 0, 680, 230),
        ("Walter Zenga", "Walter_Zenga", "GK", "Italy", 0, 580, 190),
        ("Gianluca Pagliuca", "Gianluca_Pagliuca", "GK", "Italy", 0, 650, 200),
        ("Francesco Toldo", "Francesco_Toldo", "GK", "Italy", 0, 560, 180),
        ("Júlio César", "Júlio_César_(footballer,_born_1979)", "GK", "Brazil", 0, 650, 220),
        ("Dida", "Dida_(footballer)", "GK", "Brazil", 0, 620, 200),
        ("Cássio", "Cássio_(footballer,_born_1987)", "GK", "Brazil", 0, 650, 250),
        ("Ederson", "Ederson_(footballer,_born_1993)", "GK", "Brazil", 1, 420, 160),
        ("Nick Pope", "Nick_Pope_(footballer)", "GK", "England", 0, 320, 110),
        ("Jordan Pickford", "Jordan_Pickford", "GK", "England", 0, 380, 120),
        ("Unai Simón", "Unai_Simón", "GK", "Spain", 0, 280, 100),
        ("Yann Sommer", "Yann_Sommer", "GK", "Switzerland", 0, 620, 200),
        ("Gregor Kobel", "Gregor_Kobel", "GK", "Switzerland", 0, 280, 100),
        ("Mike Maignan", "Mike_Maignan", "GK", "France", 0, 300, 110),
        # Defenders
        ("Paolo Maldini", "Paolo_Maldini", "DF", "Italy", 40, 1025, None),
        ("Franco Baresi", "Franco_Baresi", "DF", "Italy", 16, 719, None),
        ("Franz Beckenbauer", "Franz_Beckenbauer", "DF", "Germany", 108, 754, None),
        ("Bobby Moore", "Bobby_Moore", "DF", "England", 27, 800, None),
        ("Cafu", "Cafu", "DF", "Brazil", 60, 850, None),
        ("Roberto Carlos", "Roberto_Carlos", "DF", "Brazil", 113, 1100, None),
        ("Carlos Alberto Torres", "Carlos_Alberto_Torres", "DF", "Brazil", 40, 550, None),
        ("Nesta", "Alessandro_Nesta", "DF", "Italy", 12, 620, None),
        ("Fabio Cannavaro", "Fabio_Cannavaro", "DF", "Italy", 15, 750, None),
        ("Sergio Ramos", "Sergio_Ramos", "DF", "Spain", 140, 950, None),
        ("Carles Puyol", "Carles_Puyol", "DF", "Spain", 20, 620, None),
        ("Gerard Piqué", "Gerard_Piqué", "DF", "Spain", 53, 680, None),
        ("Dani Alves", "Dani_Alves", "DF", "Brazil", 55, 900, None),
        ("Philipp Lahm", "Philipp_Lahm", "DF", "Germany", 20, 650, None),
        ("Mats Hummels", "Mats_Hummels", "DF", "Germany", 35, 650, None),
        ("Jérôme Boateng", "Jérôme_Boateng", "DF", "Germany", 15, 550, None),
        ("Marcel Desailly", "Marcel_Desailly", "DF", "France", 30, 700, None),
        ("Lilian Thuram", "Lilian_Thuram", "DF", "France", 15, 680, None),
        ("Bixente Lizarazu", "Bixente_Lizarazu", "DF", "France", 20, 620, None),
        ("Laurent Blanc", "Laurent_Blanc", "DF", "France", 55, 700, None),
        ("Rio Ferdinand", "Rio_Ferdinand", "DF", "England", 20, 700, None),
        ("John Terry", "John_Terry", "DF", "England", 67, 750, None),
        ("Ashley Cole", "Ashley_Cole", "DF", "England", 15, 700, None),
        ("Sol Campbell", "Sol_Campbell", "DF", "England", 20, 680, None),
        ("Nemanja Vidić", "Nemanja_Vidić", "DF", "Serbia", 25, 450, None),
        ("Jaap Stam", "Jaap_Stam", "DF", "Netherlands", 15, 520, None),
        ("Ronald Koeman", "Ronald_Koeman", "DF", "Netherlands", 253, 685, None),
        ("Frank Rijkaard", "Frank_Rijkaard", "DF", "Netherlands", 80, 550, None),
        ("Virgil van Dijk", "Virgil_van_Dijk", "DF", "Netherlands", 50, 520, None),
        ("Ruud Krol", "Ruud_Krol", "DF", "Netherlands", 30, 550, None),
        ("Giorgio Chiellini", "Giorgio_Chiellini", "DF", "Italy", 30, 700, None),
        ("Leonardo Bonucci", "Leonardo_Bonucci", "DF", "Italy", 40, 700, None),
        ("Andrea Barzagli", "Andrea_Barzagli", "DF", "Italy", 5, 550, None),
        ("Thiago Silva", "Thiago_Silva", "DF", "Brazil", 40, 750, None),
        ("Marquinhos", "Marquinhos", "DF", "Brazil", 40, 520, None),
        ("Lucio", "Lúcio", "DF", "Brazil", 40, 650, None),
        ("Juan", "Juan_(footballer,_born_1979)", "DF", "Brazil", 20, 550, None),
        ("Maicon", "Maicon_(footballer,_born_1981)", "DF", "Brazil", 35, 600, None),
        ("Marcelo", "Marcelo_(footballer,_born_1988)", "DF", "Brazil", 50, 650, None),
        ("Dani Carvajal", "Dani_Carvajal", "DF", "Spain", 15, 450, None),
        ("Jordi Alba", "Jordi_Alba", "DF", "Spain", 30, 600, None),
        ("Raphaël Varane", "Raphaël_Varane", "DF", "France", 20, 550, None),
        ("Samuel Umtiti", "Samuel_Umtiti", "DF", "France", 10, 350, None),
        ("Antonio Rüdiger", "Antonio_Rüdiger", "DF", "Germany", 20, 450, None),
        ("Joshua Kimmich", "Joshua_Kimmich", "DF", "Germany", 45, 450, None),
        ("Trent Alexander-Arnold", "Trent_Alexander-Arnold", "DF", "England", 25, 350, None),
        ("Andrew Robertson", "Andrew_Robertson_(footballer)", "DF", "Scotland", 20, 400, None),
        ("Kyle Walker", "Kyle_Walker", "DF", "England", 15, 550, None),
        ("Kalidou Koulibaly", "Kalidou_Koulibaly", "DF", "Senegal", 20, 450, None),
        ("Achraf Hakimi", "Achraf_Hakimi", "DF", "Morocco", 40, 350, None),
        ("João Cancelo", "João_Cancelo", "DF", "Portugal", 25, 400, None),
        ("Pepe", "Pepe_(footballer,_born_1983)", "DF", "Portugal", 40, 750, None),
        ("Ricardo Carvalho", "Ricardo_Carvalho", "DF", "Portugal", 15, 550, None),
        ("Nuno Mendes", "Nuno_Mendes_(footballer,_born_2002)", "DF", "Portugal", 5, 180, None),
        ("Sergio Busquets", "Sergio_Busquets", "MF", "Spain", 20, 850, None),
        # Midfielders
        ("Zinedine Zidane", "Zinedine_Zidane", "MF", "France", 125, 800, None),
        ("Andrea Pirlo", "Andrea_Pirlo", "MF", "Italy", 80, 750, None),
        ("Xavi", "Xavi", "MF", "Spain", 110, 900, None),
        ("Andrés Iniesta", "Andrés_Iniesta", "MF", "Spain", 80, 850, None),
        ("Luka Modrić", "Luka_Modrić", "MF", "Croatia", 100, 850, None),
        ("Toni Kroos", "Toni_Kroos", "MF", "Germany", 90, 750, None),
        ("Kevin De Bruyne", "Kevin_De_Bruyne", "MF", "Belgium", 160, 650, None),
        ("Paul Scholes", "Paul_Scholes", "MF", "England", 155, 750, None),
        ("Steven Gerrard", "Steven_Gerrard", "MF", "England", 185, 750, None),
        ("Frank Lampard", "Frank_Lampard", "MF", "England", 274, 860, None),
        ("Patrick Vieira", "Patrick_Vieira", "MF", "France", 55, 650, None),
        ("Claude Makélélé", "Claude_Makélélé", "MF", "France", 20, 700, None),
        ("Michael Essien", "Michael_Essien", "MF", "Ghana", 50, 550, None),
        ("Yaya Touré", "Yaya_Touré", "MF", "Ivory Coast", 100, 600, None),
        ("N'Golo Kanté", "N'Golo_Kanté", "MF", "France", 25, 450, None),
        ("Claude Anelka", "Nicolas_Anelka", "FW", "France", 190, 700, None),
        ("Lothar Matthäus", "Lothar_Matthäus", "MF", "Germany", 200, 850, None),
        ("Michael Ballack", "Michael_Ballack", "MF", "Germany", 140, 650, None),
        ("Bastian Schweinsteiger", "Bastian_Schweinsteiger", "MF", "Germany", 80, 700, None),
        ("Günter Netzer", "Günter_Netzer", "MF", "Germany", 150, 500, None),
        ("Johan Cruyff", "Johan_Cruyff", "MF", "Netherlands", 392, 710, None),
        ("Ruud Gullit", "Ruud_Gullit", "MF", "Netherlands", 235, 600, None),
        ("Marco van Basten", "Marco_van_Basten", "FW", "Netherlands", 301, 465, None),
        ("Clarence Seedorf", "Clarence_Seedorf", "MF", "Netherlands", 120, 750, None),
        ("Wesley Sneijder", "Wesley_Sneijder", "MF", "Netherlands", 150, 700, None),
        ("Arjen Robben", "Arjen_Robben", "MF", "Netherlands", 200, 650, None),
        ("Dirk Kuyt", "Dirk_Kuyt", "MF", "Netherlands", 180, 700, None),
        ("Edgar Davids", "Edgar_Davids", "MF", "Netherlands", 50, 600, None),
        ("Roberto Baggio", "Roberto_Baggio", "MF", "Italy", 318, 700, None),
        ("Francesco Totti", "Francesco_Totti", "MF", "Italy", 307, 785, None),
        ("Alessandro Del Piero", "Alessandro_Del_Piero", "FW", "Italy", 316, 777, None),
        ("Andrea Pirlo", "Andrea_Pirlo", "MF", "Italy", 80, 750, None),
        ("Gennaro Gattuso", "Gennaro_Gattuso", "MF", "Italy", 20, 550, None),
        ("Daniele De Rossi", "Daniele_De_Rossi", "MF", "Italy", 50, 650, None),
        ("Marco Verratti", "Marco_Verratti", "MF", "Italy", 20, 450, None),
        ("Jorginho", "Jorginho_(footballer,_born_1991)", "MF", "Italy", 30, 450, None),
        ("Michel Platini", "Michel_Platini", "MF", "France", 353, 600, None),
        ("Raymond Kopa", "Raymond_Kopa", "MF", "France", 150, 550, None),
        ("Jean Tigana", "Jean_Tigana", "MF", "France", 50, 550, None),
        ("Didier Deschamps", "Didier_Deschamps", "MF", "France", 20, 600, None),
        ("Paul Pogba", "Paul_Pogba", "MF", "France", 80, 500, None),
        ("Blaise Matuidi", "Blaise_Matuidi", "MF", "France", 40, 600, None),
        ("Frenkie de Jong", "Frenkie_de_Jong", "MF", "Netherlands", 25, 350, None),
        ("Pedri", "Pedri", "MF", "Spain", 20, 200, None),
        ("Gavi", "Gavi_(footballer)", "MF", "Spain", 10, 150, None),
        ("Rodri", "Rodri_(footballer,_born_1996)", "MF", "Spain", 30, 350, None),
        ("Ilkay Gündoğan", "İlkay_Gündoğan", "MF", "Germany", 90, 550, None),
        ("Mesut Özil", "Mesut_Özil", "MF", "Germany", 100, 650, None),
        ("Thomas Müller", "Thomas_Müller", "MF", "Germany", 250, 750, None),
        ("David Silva", "David_Silva", "MF", "Spain", 100, 750, None),
        ("Cesc Fàbregas", "Cesc_Fàbregas", "MF", "Spain", 130, 750, None),
        ("Xabi Alonso", "Xabi_Alonso", "MF", "Spain", 50, 700, None),
        ("Marcos Llorente", "Marcos_Llorente", "MF", "Spain", 40, 350, None),
        ("Bruno Fernandes", "Bruno_Fernandes", "MF", "Portugal", 150, 450, None),
        ("Bernardo Silva", "Bernardo_Silva", "MF", "Portugal", 80, 450, None),
        ("João Moutinho", "João_Moutinho", "MF", "Portugal", 60, 800, None),
        ("Deco", "Deco", "MF", "Portugal", 100, 550, None),
        ("Rui Costa", "Rui_Costa", "MF", "Portugal", 100, 600, None),
        ("Paulo Futre", "Paulo_Futre", "MF", "Portugal", 120, 450, None),
        ("Socrates", "Sócrates", "MF", "Brazil", 140, 450, None),
        ("Zico", "Zico", "MF", "Brazil", 523, 800, None),
        ("Rivellino", "Rivellino", "MF", "Brazil", 200, 550, None),
        ("Falcão", "Paulo_Roberto_Falcão", "MF", "Brazil", 80, 450, None),
        ("Kaká", "Kaká", "MF", "Brazil", 161, 550, None),
        ("Ronaldinho", "Ronaldinho", "MF", "Brazil", 280, 650, None),
        ("Rivaldo", "Rivaldo", "MF", "Brazil", 325, 700, None),
        ("Neymar", "Neymar", "MF", "Brazil", 450, 700, None),
        ("Philippe Coutinho", "Philippe_Coutinho", "MF", "Brazil", 120, 500, None),
        ("Oscar", "Oscar_(footballer,_born_1991)", "MF", "Brazil", 100, 450, None),
        ("Casemiro", "Casemiro", "MF", "Brazil", 60, 550, None),
        ("Fabinho", "Fabinho_(footballer,_born_1993)", "MF", "Brazil", 25, 400, None),
        ("Arthur Melo", "Arthur_Melo", "MF", "Brazil", 10, 250, None),
        ("Diego", "Diego_(footballer,_born_1985)", "MF", "Brazil", 120, 550, None),
        ("Juninho Pernambucano", "Juninho_Pernambucano", "MF", "Brazil", 150, 600, None),
        ("Alex", "Alex_(footballer,_born_1977)", "MF", "Brazil", 180, 550, None),
        ("Riquelme", "Juan_Román_Riquelme", "MF", "Argentina", 150, 550, None),
        ("Fernando Redondo", "Fernando_Redondo", "MF", "Argentina", 15, 400, None),
        ("Esteban Cambiasso", "Esteban_Cambiasso", "MF", "Argentina", 50, 650, None),
        ("Javier Mascherano", "Javier_Mascherano", "MF", "Argentina", 20, 700, None),
        ("Diego Simeone", "Diego_Simeone", "MF", "Argentina", 150, 700, None),
        ("Éver Banega", "Éver_Banega", "MF", "Argentina", 50, 550, None),
        ("Giovani Lo Celso", "Giovani_Lo_Celso", "MF", "Argentina", 40, 300, None),
        ("Alexis Mac Allister", "Alexis_Mac_Allister", "MF", "Argentina", 40, 250, None),
        ("Enzo Fernández", "Enzo_Fernández", "MF", "Argentina", 20, 180, None),
        ("Ángel Di María", "Ángel_Di_María", "MF", "Argentina", 200, 800, None),
        ("Pablo Aimar", "Pablo_Aimar", "MF", "Argentina", 80, 450, None),
        ("Ariel Ortega", "Ariel_Ortega", "MF", "Argentina", 100, 500, None),
        ("Diego Maradona", "Diego_Maradona", "MF", "Argentina", 345, 680, None),
        ("Gareth Bale", "Gareth_Bale", "MF", "Wales", 225, 550, None),
        ("Ryan Giggs", "Ryan_Giggs", "MF", "Wales", 168, 963, None),
        ("George Best", "George_Best", "MF", "Northern Ireland", 179, 580, None),
        ("Roy Keane", "Roy_Keane", "MF", "Ireland", 50, 600, None),
        ("Paul McGrath", "Paul_McGrath_(footballer)", "DF", "Ireland", 20, 550, None),
        ("Park Ji-sung", "Park_Ji-sung", "MF", "South Korea", 50, 450, None),
        ("Son Heung-min", "Son_Heung-min", "FW", "South Korea", 250, 550, None),
        ("Hidetoshi Nakata", "Hidetoshi_Nakata", "MF", "Japan", 60, 400, None),
        ("Shinji Kagawa", "Shinji_Kagawa", "MF", "Japan", 100, 450, None),
        ("Keisuke Honda", "Keisuke_Honda", "MF", "Japan", 80, 450, None),
        ("Sadio Mané", "Sadio_Mané", "FW", "Senegal", 250, 550, None),
        ("Mohamed Salah", "Mohamed_Salah", "FW", "Egypt", 320, 650, None),
        ("Riyad Mahrez", "Riyad_Mahrez", "MF", "Algeria", 140, 500, None),
        ("Hakim Ziyech", "Hakim_Ziyech", "MF", "Morocco", 100, 400, None),
        ("Sofyan Amrabat", "Sofyan_Amrabat", "MF", "Morocco", 15, 300, None),
        # Forwards
        ("Pelé", "Pelé", "FW", "Brazil", 1283, 1363, None),
        ("Lionel Messi", "Lionel_Messi", "FW", "Argentina", 850, 1100, None),
        ("Cristiano Ronaldo", "Cristiano_Ronaldo", "FW", "Portugal", 900, 1200, None),
        ("Ronaldo", "Ronaldo_(Brazilian_footballer)", "FW", "Brazil", 414, 616, None),
        ("Romário", "Romário", "FW", "Brazil", 780, 980, None),
        ("Garrincha", "Garrincha", "FW", "Brazil", 232, 600, None),
        ("Ferenc Puskás", "Ferenc_Puskás", "FW", "Hungary", 746, 754, None),
        ("Gerd Müller", "Gerd_Müller", "FW", "Germany", 735, 793, None),
        ("Eusébio", "Eusébio", "FW", "Portugal", 623, 614, None),
        ("Alfredo Di Stéfano", "Alfredo_Di_Stéfano", "FW", "Argentina", 509, 704, None),
        ("Thierry Henry", "Thierry_Henry", "FW", "France", 411, 894, None),
        ("Robert Lewandowski", "Robert_Lewandowski", "FW", "Poland", 650, 850, None),
        ("Luis Suárez", "Luis_Suárez", "FW", "Uruguay", 550, 850, None),
        ("Zlatan Ibrahimović", "Zlatan_Ibrahimović", "FW", "Sweden", 570, 870, None),
        ("Karim Benzema", "Karim_Benzema", "FW", "France", 450, 850, None),
        ("Kylian Mbappé", "Kylian_Mbappé", "FW", "France", 340, 450, None),
        ("Erling Haaland", "Erling_Haaland", "FW", "Norway", 280, 320, None),
        ("Harry Kane", "Harry_Kane", "FW", "England", 400, 600, None),
        ("Wayne Rooney", "Wayne_Rooney", "FW", "England", 366, 800, None),
        ("Alan Shearer", "Alan_Shearer", "FW", "England", 283, 559, None),
        ("Robbie Fowler", "Robbie_Fowler", "FW", "England", 243, 550, None),
        ("Michael Owen", "Michael_Owen", "FW", "England", 222, 480, None),
        ("Gary Lineker", "Gary_Lineker", "FW", "England", 330, 550, None),
        ("Bobby Charlton", "Bobby_Charlton", "MF", "England", 249, 758, None),
        ("David Beckham", "David_Beckham", "MF", "England", 108, 800, None),
        ("Raúl", "Raúl_(footballer)", "FW", "Spain", 400, 950, None),
        ("Fernando Torres", "Fernando_Torres", "FW", "Spain", 280, 650, None),
        ("David Villa", "David_Villa", "FW", "Spain", 420, 750, None),
        ("Fernando Morientes", "Fernando_Morientes", "FW", "Spain", 200, 550, None),
        ("Samuel Eto'o", "Samuel_Eto'o", "FW", "Cameroon", 370, 750, None),
        ("Didier Drogba", "Didier_Drogba", "FW", "Ivory Coast", 300, 650, None),
        ("George Weah", "George_Weah", "FW", "Liberia", 200, 450, None),
        ("Nwankwo Kanu", "Nwankwo_Kanu", "FW", "Nigeria", 100, 450, None),
        ("Jay-Jay Okocha", "Jay-Jay_Okocha", "MF", "Nigeria", 100, 500, None),
        ("Abedi Pele", "Abedi_Pele", "MF", "Ghana", 150, 500, None),
        ("Asamoah Gyan", "Asamoah_Gyan", "FW", "Ghana", 180, 500, None),
        ("Pierre-Emerick Aubameyang", "Pierre-Emerick_Aubameyang", "FW", "Gabon", 370, 700, None),
        ("Andriy Shevchenko", "Andriy_Shevchenko", "FW", "Ukraine", 342, 700, None),
        ("Andriy Yarmolenko", "Andriy_Yarmolenko", "FW", "Ukraine", 150, 500, None),
        ("Hakan Şükür", "Hakan_Şükür", "FW", "Turkey", 327, 700, None),
        ("Arda Turan", "Arda_Turan", "MF", "Turkey", 80, 450, None),
        ("Henrik Larsson", "Henrik_Larsson", "FW", "Sweden", 335, 600, None),
        ("Gabriel Batistuta", "Gabriel_Batistuta", "FW", "Argentina", 350, 550, None),
        ("Hernán Crespo", "Hernán_Crespo", "FW", "Argentina", 300, 550, None),
        ("Sergio Agüero", "Sergio_Agüero", "FW", "Argentina", 385, 680, None),
        ("Gonzalo Higuaín", "Gonzalo_Higuaín", "FW", "Argentina", 335, 700, None),
        ("Carlos Tevez", "Carlos_Tevez", "FW", "Argentina", 250, 650, None),
        ("Diego Forlán", "Diego_Forlán", "FW", "Uruguay", 300, 650, None),
        ("Edinson Cavani", "Edinson_Cavani", "FW", "Uruguay", 400, 700, None),
        ("Darwin Núñez", "Darwin_Núñez", "FW", "Uruguay", 100, 250, None),
        ("Enzo Francescoli", "Enzo_Francescoli", "FW", "Uruguay", 200, 500, None),
        ("Hugo Sánchez", "Hugo_Sánchez", "FW", "Mexico", 450, 700, None),
        ("Cuauhtémoc Blanco", "Cuauhtémoc_Blanco", "FW", "Mexico", 200, 550, None),
        ("Javier Hernández", "Javier_Hernández", "FW", "Mexico", 250, 550, None),
        ("Raúl Jiménez", "Raúl_Jiménez", "FW", "Mexico", 180, 450, None),
        ("James Rodríguez", "James_Rodríguez", "MF", "Colombia", 120, 450, None),
        ("Radamel Falcao", "Radamel_Falcao", "FW", "Colombia", 320, 600, None),
        ("Carlos Valderrama", "Carlos_Valderrama", "MF", "Colombia", 50, 500, None),
        ("Faustino Asprilla", "Faustino_Asprilla", "FW", "Colombia", 150, 400, None),
        ("Alexis Sánchez", "Alexis_Sánchez", "FW", "Chile", 250, 700, None),
        ("Eduardo Vargas", "Eduardo_Vargas", "FW", "Chile", 150, 450, None),
        ("Iván Zamorano", "Iván_Zamorano", "FW", "Chile", 250, 500, None),
        ("Marcelo Salas", "Marcelo_Salas", "FW", "Chile", 250, 450, None),
        ("Paolo Guerrero", "Paolo_Guerrero", "FW", "Peru", 200, 500, None),
        ("Claudio Pizarro", "Claudio_Pizarro", "FW", "Peru", 250, 700, None),
        ("Teófilo Cubillas", "Teófilo_Cubillas", "FW", "Peru", 250, 450, None),
        ("Jefferson Farfán", "Jefferson_Farfán", "FW", "Peru", 150, 500, None),
        ("Antonio Valencia", "Antonio_Valencia", "MF", "Ecuador", 50, 550, None),
        ("Enner Valencia", "Enner_Valencia", "FW", "Ecuador", 150, 400, None),
        ("Carlos Alberto", "Carlos_Alberto_Torres", "DF", "Brazil", 40, 550, None),
        ("Bebeto", "Bebeto", "FW", "Brazil", 300, 600, None),
        ("Careca", "Careca", "FW", "Brazil", 300, 500, None),
        ("Tostão", "Tostão", "FW", "Brazil", 200, 400, None),
        ("Vavá", "Vavá", "FW", "Brazil", 150, 350, None),
        ("Jairzinho", "Jairzinho", "FW", "Brazil", 200, 450, None),
        ("Adriano", "Adriano_(footballer,_born_1982)", "FW", "Brazil", 200, 400, None),
        ("Robinho", "Robinho", "FW", "Brazil", 200, 550, None),
        ("Hulk", "Hulk_(footballer)", "FW", "Brazil", 300, 650, None),
        ("Gabriel Jesus", "Gabriel_Jesus", "FW", "Brazil", 150, 350, None),
        ("Vinícius Júnior", "Vinícius_Júnior", "FW", "Brazil", 120, 300, None),
        ("Rodrygo", "Rodrygo", "FW", "Brazil", 80, 250, None),
        ("Richarlison", "Richarlison", "FW", "Brazil", 100, 300, None),
        ("Raphinha", "Raphinha", "FW", "Brazil", 80, 280, None),
        ("Antony", "Antony_(footballer,_born_2000)", "FW", "Brazil", 40, 180, None),
        ("Endrick", "Endrick_(footballer,_born_2006)", "FW", "Brazil", 30, 80, None),
        ("Roberto Firmino", "Roberto_Firmino", "FW", "Brazil", 150, 450, None),
        ("Lucas Moura", "Lucas_Moura", "FW", "Brazil", 100, 450, None),
        ("Willian", "Willian_(footballer,_born_1988)", "MF", "Brazil", 100, 600, None),
        ("Fred", "Fred_(footballer,_born_1983)", "FW", "Brazil", 300, 600, None),
        ("Luis Fabiano", "Luís_Fabiano", "FW", "Brazil", 300, 550, None),
        ("Diego Costa", "Diego_Costa", "FW", "Spain", 200, 450, None),
        ("Álvaro Morata", "Álvaro_Morata", "FW", "Spain", 200, 500, None),
        ("Iago Aspas", "Iago_Aspas", "FW", "Spain", 200, 450, None),
        ("Antoine Griezmann", "Antoine_Griezmann", "FW", "France", 300, 700, None),
        ("Olivier Giroud", "Olivier_Giroud", "FW", "France", 300, 700, None),
        ("Alexandre Lacazette", "Alexandre_Lacazette", "FW", "France", 250, 500, None),
        ("Wissam Ben Yedder", "Wissam_Ben_Yedder", "FW", "France", 250, 450, None),
        ("Eric Cantona", "Eric_Cantona", "FW", "France", 165, 430, None),
        ("Jean-Pierre Papin", "Jean-Pierre_Papin", "FW", "France", 300, 500, None),
        ("Just Fontaine", "Just_Fontaine", "FW", "France", 165, 200, None),
        ("David Trezeguet", "David_Trezeguet", "FW", "France", 300, 550, None),
        ("Sylvain Wiltord", "Sylvain_Wiltord", "FW", "France", 150, 550, None),
        ("Robert Pires", "Robert_Pirès", "MF", "France", 100, 550, None),
        ("Franck Ribéry", "Franck_Ribéry", "MF", "France", 150, 650, None),
        ("Ousmane Dembélé", "Ousmane_Dembélé", "FW", "France", 100, 350, None),
        ("Anthony Martial", "Anthony_Martial", "FW", "France", 120, 350, None),
        ("Kingsley Coman", "Kingsley_Coman", "FW", "France", 80, 350, None),
        ("Marcus Thuram", "Marcus_Thuram", "FW", "France", 100, 300, None),
        ("Randal Kolo Muani", "Randal_Kolo_Muani", "FW", "France", 80, 200, None),
        ("Paulo Dybala", "Paulo_Dybala", "FW", "Argentina", 200, 450, None),
        ("Lautaro Martínez", "Lautaro_Martínez", "FW", "Argentina", 200, 350, None),
        ("Julián Álvarez", "Julián_Álvarez", "FW", "Argentina", 100, 220, None),
        ("Mauro Icardi", "Mauro_Icardi", "FW", "Argentina", 250, 450, None),
        ("Angel Correa", "Ángel_Correa", "FW", "Argentina", 100, 400, None),
        ("Lionel Scaloni", "Lionel_Scaloni", "DF", "Argentina", 15, 450, None),
        ("Javier Zanetti", "Javier_Zanetti", "DF", "Argentina", 40, 1100, None),
        ("Walter Samuel", "Walter_Samuel", "DF", "Argentina", 20, 600, None),
        ("Roberto Ayala", "Roberto_Ayala", "DF", "Argentina", 20, 550, None),
        ("Daniel Passarella", "Daniel_Passarella", "DF", "Argentina", 170, 550, None),
        ("Oscar Ruggeri", "Óscar_Ruggeri", "DF", "Argentina", 30, 500, None),
        ("Mario Kempes", "Mario_Kempes", "FW", "Argentina", 300, 550, None),
        ("Omar Sívori", "Omar_Sívori", "FW", "Argentina", 250, 400, None),
        ("Guillermo Stábile", "Guillermo_Stábile", "FW", "Argentina", 100, 150, None),
        ("Dennis Bergkamp", "Dennis_Bergkamp", "FW", "Netherlands", 237, 700, None),
        ("Patrick Kluivert", "Patrick_Kluivert", "FW", "Netherlands", 240, 500, None),
        ("Ruud van Nistelrooy", "Ruud_van_Nistelrooy", "FW", "Netherlands", 347, 560, None),
        ("Robin van Persie", "Robin_van_Persie", "FW", "Netherlands", 300, 600, None),
        ("Memphis Depay", "Memphis_Depay", "FW", "Netherlands", 200, 450, None),
        ("Cody Gakpo", "Cody_Gakpo", "FW", "Netherlands", 80, 250, None),
        ("Virgil van Dijk", "Virgil_van_Dijk", "DF", "Netherlands", 50, 520, None),
        ("Matthijs de Ligt", "Matthijs_de_Ligt", "DF", "Netherlands", 20, 300, None),
        ("Nathan Aké", "Nathan_Aké", "DF", "Netherlands", 20, 350, None),
        ("Daley Blind", "Daley_Blind", "DF", "Netherlands", 20, 500, None),
        ("Christian Eriksen", "Christian_Eriksen", "MF", "Denmark", 100, 550, None),
        ("Michael Laudrup", "Michael_Laudrup", "MF", "Denmark", 150, 600, None),
        ("Brian Laudrup", "Brian_Laudrup", "FW", "Denmark", 100, 450, None),
        ("Jon Dahl Tomasson", "Jon_Dahl_Tomasson", "FW", "Denmark", 200, 500, None),
        ("Kaspar Schmeichel", "Kasper_Schmeichel", "GK", "Denmark", 0, 650, 220),
        ("Robert Lewandowski", "Robert_Lewandowski", "FW", "Poland", 650, 850, None),
        ("Jakub Błaszczykowski", "Jakub_Błaszczykowski", "MF", "Poland", 50, 450, None),
        ("Grzegorz Lato", "Grzegorz_Lato", "FW", "Poland", 100, 400, None),
        ("Zbigniew Boniek", "Zbigniew_Boniek", "MF", "Poland", 100, 450, None),
        ("Pavel Nedvěd", "Pavel_Nedvěd", "MF", "Czech Republic", 120, 600, None),
        ("Tomáš Rosický", "Tomáš_Rosický", "MF", "Czech Republic", 80, 500, None),
        ("Josef Bican", "Josef_Bican", "FW", "Czech Republic", 805, 530, None),
        ("Antonín Panenka", "Antonín_Panenka", "MF", "Czech Republic", 80, 400, None),
        ("Luka Modrić", "Luka_Modrić", "MF", "Croatia", 100, 850, None),
        ("Ivan Rakitić", "Ivan_Rakitić", "MF", "Croatia", 100, 700, None),
        ("Mario Mandžukić", "Mario_Mandžukić", "FW", "Croatia", 200, 550, None),
        ("Davor Šuker", "Davor_Šuker", "FW", "Croatia", 300, 500, None),
        ("Zlatko Dalić", "Zlatko_Dalić", "MF", "Croatia", 20, 300, None),
        ("Hristo Stoichkov", "Hristo_Stoichkov", "FW", "Bulgaria", 300, 550, None),
        ("Dimitar Berbatov", "Dimitar_Berbatov", "FW", "Bulgaria", 250, 550, None),
        ("Gheorghe Hagi", "Gheorghe_Hagi", "MF", "Romania", 200, 600, None),
        ("Adrian Mutu", "Adrian_Mutu", "FW", "Romania", 200, 450, None),
        ("Cristian Chivu", "Cristian_Chivu", "DF", "Romania", 20, 450, None),
        ("Andriy Shevchenko", "Andriy_Shevchenko", "FW", "Ukraine", 342, 700, None),
        ("Oleh Blokhin", "Oleh_Blokhin", "FW", "Ukraine", 266, 580, None),
        ("Igor Belanov", "Igor_Belanov", "FW", "Ukraine", 100, 350, None),
        ("Lev Yashin", "Lev_Yashin", "GK", "Russia", 0, 812, 270),
        ("Rinat Dasayev", "Rinat_Dasayev", "GK", "Russia", 0, 550, 180),
        ("Andrei Arshavin", "Andrei_Arshavin", "MF", "Russia", 100, 450, None),
        ("Aleksandr Kerzhakov", "Aleksandr_Kerzhakov", "FW", "Russia", 250, 550, None),
        ("Igor Akinfeev", "Igor_Akinfeev", "GK", "Russia", 0, 750, 280),
        ("Paolo Rossi", "Paolo_Rossi", "FW", "Italy", 150, 350, None),
        ("Christian Vieri", "Christian_Vieri", "FW", "Italy", 250, 500, None),
        ("Filippo Inzaghi", "Filippo_Inzaghi", "FW", "Italy", 288, 500, None),
        ("Alessandro Nesta", "Alessandro_Nesta", "DF", "Italy", 12, 620, None),
        ("Giuseppe Meazza", "Giuseppe_Meazza", "FW", "Italy", 338, 500, None),
        ("Silvio Piola", "Silvio_Piola", "FW", "Italy", 364, 600, None),
        ("Luigi Riva", "Luigi_Riva", "FW", "Italy", 221, 455, None),
        ("Gianni Rivera", "Gianni_Rivera", "MF", "Italy", 160, 600, None),
        ("Valentino Mazzola", "Valentino_Mazzola", "MF", "Italy", 150, 300, None),
        ("Roberto Donadoni", "Roberto_Donadoni", "MF", "Italy", 50, 550, None),
        ("Antonio Cassano", "Antonio_Cassano", "FW", "Italy", 150, 450, None),
        ("Fabio Quagliarella", "Fabio_Quagliarella", "FW", "Italy", 200, 550, None),
        ("Ciro Immobile", "Ciro_Immobile", "FW", "Italy", 300, 550, None),
        ("Federico Chiesa", "Federico_Chiesa", "FW", "Italy", 80, 280, None),
        ("Nicolò Barella", "Nicolò_Barella", "MF", "Italy", 30, 350, None),
        ("Sandro Tonali", "Sandro_Tonali", "MF", "Italy", 20, 250, None),
        ("Gianluca Vialli", "Gianluca_Vialli", "FW", "Italy", 200, 500, None),
        ("Roberto Mancini", "Roberto_Mancini", "FW", "Italy", 200, 550, None),
        ("Alessandro Costacurta", "Alessandro_Costacurta", "DF", "Italy", 10, 650, None),
        ("Billy Wright", "Billy_Wright_(footballer,_born_1924)", "DF", "England", 20, 500, None),
        ("Tom Finney", "Tom_Finney", "FW", "England", 210, 450, None),
        ("Stanley Matthews", "Stanley_Matthews", "FW", "England", 100, 700, None),
        ("Kenny Dalglish", "Kenny_Dalglish", "FW", "Scotland", 336, 700, None),
        ("Denis Law", "Denis_Law", "FW", "Scotland", 300, 500, None),
        ("Jimmy Johnstone", "Jimmy_Johnstone", "FW", "Scotland", 100, 400, None),
        ("John Greig", "John_Greig", "DF", "Scotland", 30, 500, None),
        ("Billy Bremner", "Billy_Bremner", "MF", "Scotland", 50, 550, None),
        ("Ian Rush", "Ian_Rush", "FW", "Wales", 346, 660, None),
        ("John Charles", "John_Charles", "FW", "Wales", 250, 450, None),
        ("Mark Hughes", "Mark_Hughes", "FW", "Wales", 180, 600, None),
        ("Aaron Ramsey", "Aaron_Ramsey", "MF", "Wales", 80, 450, None),
        ("Roy Makaay", "Roy_Makaay", "FW", "Netherlands", 313, 650, None),
        ("Pierre Littbarski", "Pierre_Littbarski", "MF", "Germany", 150, 550, None),
        ("Karl-Heinz Rummenigge", "Karl-Heinz_Rummenigge", "FW", "Germany", 260, 500, None),
        ("Jürgen Klinsmann", "Jürgen_Klinsmann", "FW", "Germany", 200, 500, None),
        ("Miroslav Klose", "Miroslav_Klose", "FW", "Germany", 225, 650, None),
        ("Uwe Seeler", "Uwe_Seeler", "FW", "Germany", 500, 550, None),
        ("Fritz Walter", "Fritz_Walter", "MF", "Germany", 150, 400, None),
        ("Helmut Rahn", "Helmut_Rahn", "FW", "Germany", 100, 300, None),
        ("Oliver Bierhoff", "Oliver_Bierhoff", "FW", "Germany", 200, 450, None),
        ("Mario Gómez", "Mario_Gómez", "FW", "Germany", 300, 550, None),
        ("Mario Götze", "Mario_Götze", "MF", "Germany", 100, 450, None),
        ("Julian Brandt", "Julian_Brandt", "MF", "Germany", 80, 400, None),
        ("Kai Havertz", "Kai_Havertz", "FW", "Germany", 100, 350, None),
        ("Jamals Musiala", "Jamal_Musiala", "MF", "Germany", 50, 200, None),
        ("Florian Wirtz", "Florian_Wirtz", "MF", "Germany", 50, 180, None),
        ("Leroy Sané", "Leroy_Sané", "FW", "Germany", 120, 400, None),
        ("Serge Gnabry", "Serge_Gnabry", "FW", "Germany", 150, 400, None),
        ("Toni Kroos", "Toni_Kroos", "MF", "Germany", 90, 750, None),
        ("Sami Khedira", "Sami_Khedira", "MF", "Germany", 40, 500, None),
        ("Per Mertesacker", "Per_Mertesacker", "DF", "Germany", 15, 450, None),
        ("Benedikt Höwedes", "Benedikt_Höwedes", "DF", "Germany", 20, 450, None),
        ("Philipp Lahm", "Philipp_Lahm", "DF", "Germany", 20, 650, None),
        ("Lothar Matthäus", "Lothar_Matthäus", "MF", "Germany", 200, 850, None),
        ("Franz Beckenbauer", "Franz_Beckenbauer", "DF", "Germany", 108, 754, None),
        ("Gerd Müller", "Gerd_Müller", "FW", "Germany", 735, 793, None),
        ("Sepp Herberger", "Sepp_Herberger", "MF", "Germany", 20, 200, None),
        ("Luis Figo", "Luís_Figo", "MF", "Portugal", 127, 700, None),
        ("Eusébio", "Eusébio", "FW", "Portugal", 623, 614, None),
        ("Cristiano Ronaldo", "Cristiano_Ronaldo", "FW", "Portugal", 900, 1200, None),
        ("Nuno Gomes", "Nuno_Gomes", "FW", "Portugal", 200, 500, None),
        ("Pauleta", "Pauleta", "FW", "Portugal", 250, 500, None),
        ("Simão", "Simão_Sabrosa", "MF", "Portugal", 120, 550, None),
        ("Nani", "Nani_(footballer)", "MF", "Portugal", 100, 550, None),
        ("Ricardo Quaresma", "Ricardo_Quaresma", "MF", "Portugal", 100, 550, None),
        ("João Félix", "João_Félix", "FW", "Portugal", 100, 300, None),
        ("Rafael Leão", "Rafael_Leão", "FW", "Portugal", 100, 300, None),
        ("Gonçalo Ramos", "Gonçalo_Ramos", "FW", "Portugal", 80, 200, None),
        ("Diogo Jota", "Diogo_Jota", "FW", "Portugal", 100, 300, None),
        ("William Carvalho", "William_Carvalho", "MF", "Portugal", 20, 450, None),
        ("João Palhinha", "João_Palhinha", "MF", "Portugal", 20, 300, None),
        ("Rúben Dias", "Rúben_Dias", "DF", "Portugal", 10, 350, None),
        ("Pepe", "Pepe_(footballer,_born_1983)", "DF", "Portugal", 40, 750, None),
        ("Fernando Hierro", "Fernando_Hierro", "DF", "Spain", 127, 700, None),
        ("Fernando Hierro", "Fernando_Hierro", "DF", "Spain", 127, 700, None),
        ("Emilio Butragueño", "Emilio_Butragueño", "FW", "Spain", 170, 450, None),
        ("Hugo Sánchez", "Hugo_Sánchez", "FW", "Mexico", 450, 700, None),
        ("Amancio", "Amancio_Amaro", "FW", "Spain", 150, 450, None),
        ("Santillana", "Santillana_(footballer)", "FW", "Spain", 290, 600, None),
        ("Pirri", "Pirri", "MF", "Spain", 170, 550, None),
        ("Luis Enrique", "Luis_Enrique", "MF", "Spain", 120, 500, None),
        ("Raúl González", "Raúl_(footballer)", "FW", "Spain", 400, 950, None),
        ("Iker Casillas", "Iker_Casillas", "GK", "Spain", 0, 975, 420),
        ("Xavi Hernández", "Xavi", "MF", "Spain", 110, 900, None),
        ("Andrés Iniesta", "Andrés_Iniesta", "MF", "Spain", 80, 850, None),
        ("Sergio Ramos", "Sergio_Ramos", "DF", "Spain", 140, 950, None),
        ("Carles Puyol", "Carles_Puyol", "DF", "Spain", 20, 620, None),
        ("David Villa", "David_Villa", "FW", "Spain", 420, 750, None),
        ("Fernando Torres", "Fernando_Torres", "FW", "Spain", 280, 650, None),
        ("Pedro", "Pedro_(footballer,_born_1987)", "FW", "Spain", 150, 550, None),
        ("Juan Mata", "Juan_Mata", "MF", "Spain", 100, 550, None),
        ("Santi Cazorla", "Santi_Cazorla", "MF", "Spain", 100, 600, None),
        ("Isco", "Isco", "MF", "Spain", 80, 450, None),
        ("Marco Asensio", "Marco_Asensio", "MF", "Spain", 80, 350, None),
        ("Ferran Torres", "Ferran_Torres", "FW", "Spain", 80, 280, None),
        ("Ansu Fati", "Ansu_Fati", "FW", "Spain", 40, 150, None),
        ("Lamine Yamal", "Lamine_Yamal", "FW", "Spain", 30, 100, None),
        ("Nico Williams", "Nico_Williams", "FW", "Spain", 40, 150, None),
        ("Dani Olmo", "Dani_Olmo", "MF", "Spain", 50, 250, None),
        ("Mikel Oyarzabal", "Mikel_Oyarzabal", "FW", "Spain", 100, 350, None),
        ("Aymeric Laporte", "Aymeric_Laporte", "DF", "Spain", 15, 400, None),
        ("Robin Le Normand", "Robin_Le_Normand", "DF", "Spain", 10, 250, None),
        ("Jules Koundé", "Jules_Koundé", "DF", "France", 10, 280, None),
        ("Dayot Upamecano", "Dayot_Upamecano", "DF", "France", 10, 300, None),
        ("Lucas Hernández", "Lucas_Hernández", "DF", "France", 10, 300, None),
        ("Theo Hernández", "Theo_Hernández", "DF", "France", 30, 300, None),
        ("Benjamin Pavard", "Benjamin_Pavard", "DF", "France", 15, 350, None),
        ("Presnel Kimpembe", "Presnel_Kimpembe", "DF", "France", 5, 250, None),
        ("Adrien Rabiot", "Adrien_Rabiot", "MF", "France", 40, 450, None),
        ("Aurélien Tchouaméni", "Aurélien_Tchouaméni", "MF", "France", 20, 250, None),
        ("Eduardo Camavinga", "Eduardo_Camavinga", "MF", "France", 15, 200, None),
        ("Warren Zaïre-Emery", "Warren_Zaïre-Emery", "MF", "France", 10, 120, None),
        ("Christopher Nkunku", "Christopher_Nkunku", "FW", "France", 100, 300, None),
        ("Bradley Barcola", "Bradley_Barcola", "FW", "France", 40, 120, None),
        ("Bukayo Saka", "Bukayo_Saka", "FW", "England", 80, 250, None),
        ("Phil Foden", "Phil_Foden", "MF", "England", 80, 280, None),
        ("Jude Bellingham", "Jude_Bellingham", "MF", "England", 60, 220, None),
        ("Declan Rice", "Declan_Rice", "MF", "England", 20, 300, None),
        ("Harry Maguire", "Harry_Maguire", "DF", "England", 20, 400, None),
        ("John Stones", "John_Stones", "DF", "England", 10, 400, None),
        ("Marcus Rashford", "Marcus_Rashford", "FW", "England", 130, 400, None),
        ("Jadon Sancho", "Jadon_Sancho", "FW", "England", 70, 300, None),
        ("Raheem Sterling", "Raheem_Sterling", "FW", "England", 180, 550, None),
        ("Jack Grealish", "Jack_Grealish", "MF", "England", 50, 350, None),
        ("James Maddison", "James_Maddison", "MF", "England", 80, 300, None),
        ("Cole Palmer", "Cole_Palmer", "MF", "England", 50, 150, None),
        ("Ollie Watkins", "Ollie_Watkins", "FW", "England", 100, 300, None),
        ("Ivan Toney", "Ivan_Toney", "FW", "England", 100, 280, None),
        ("Steven Bergwijn", "Steven_Bergwijn", "FW", "Netherlands", 80, 350, None),
        ("Dusan Vlahovic", "Dušan_Vlahović", "FW", "Serbia", 120, 250, None),
        ("Aleksandar Mitrović", "Aleksandar_Mitrović", "FW", "Serbia", 250, 450, None),
        ("Nemanja Matić", "Nemanja_Matić", "MF", "Serbia", 30, 500, None),
        ("Sergej Milinković-Savić", "Sergej_Milinković-Savić", "MF", "Serbia", 80, 400, None),
        ("Dejan Stanković", "Dejan_Stanković", "MF", "Serbia", 80, 600, None),
        ("Dragan Stojković", "Dragan_Stojković", "MF", "Serbia", 100, 450, None),
        ("Siniša Mihajlović", "Siniša_Mihajlović", "DF", "Serbia", 80, 500, None),
        ("Robert Prosinečki", "Robert_Prosinečki", "MF", "Croatia", 80, 500, None),
        ("Zvonimir Boban", "Zvonimir_Boban", "MF", "Croatia", 80, 450, None),
        ("Alen Bokšić", "Alen_Bokšić", "FW", "Croatia", 150, 400, None),
        ("Pierre Aubameyang", "Pierre-Emerick_Aubameyang", "FW", "Gabon", 370, 700, None),
        ("Victor Osimhen", "Victor_Osimhen", "FW", "Nigeria", 120, 250, None),
        ("Nwankwo Kanu", "Nwankwo_Kanu", "FW", "Nigeria", 100, 450, None),
        ("Rashidi Yekini", "Rashidi_Yekini", "FW", "Nigeria", 200, 400, None),
        ("Jay-Jay Okocha", "Jay-Jay_Okocha", "MF", "Nigeria", 100, 500, None),
        ("Austin Okocha", "Jay-Jay_Okocha", "MF", "Nigeria", 100, 500, None),
        ("Samuel Chukwueze", "Samuel_Chukwueze", "FW", "Nigeria", 50, 250, None),
        ("Wilfred Ndidi", "Wilfred_Ndidi", "MF", "Nigeria", 20, 350, None),
        ("Kalidou Koulibaly", "Kalidou_Koulibaly", "DF", "Senegal", 20, 450, None),
        ("Sadio Mané", "Sadio_Mané", "FW", "Senegal", 250, 550, None),
        ("Édouard Mendy", "Édouard_Mendy", "GK", "Senegal", 0, 280, 110),
        ("Ismaïla Sarr", "Ismaïla_Sarr", "FW", "Senegal", 80, 300, None),
        ("Mohamed Salah", "Mohamed_Salah", "FW", "Egypt", 320, 650, None),
        ("Mohamed Elneny", "Mohamed_Elneny", "MF", "Egypt", 20, 400, None),
        ("Mahmoud Hassan", "Trézéguet_(Egyptian_footballer)", "MF", "Egypt", 50, 350, None),
        ("Riyad Mahrez", "Riyad_Mahrez", "MF", "Algeria", 140, 500, None),
        ("Islam Slimani", "Islam_Slimani", "FW", "Algeria", 150, 400, None),
        ("Rabah Madjer", "Rabah_Madjer", "FW", "Algeria", 150, 400, None),
        ("Achraf Hakimi", "Achraf_Hakimi", "DF", "Morocco", 40, 350, None),
        ("Hakim Ziyech", "Hakim_Ziyech", "MF", "Morocco", 100, 400, None),
        ("Youssef En-Nesyri", "Youssef_En-Nesyri", "FW", "Morocco", 120, 350, None),
        ("Sofiane Boufal", "Sofiane_Boufal", "MF", "Morocco", 50, 300, None),
        ("Son Heung-min", "Son_Heung-min", "FW", "South Korea", 250, 550, None),
        ("Park Ji-sung", "Park_Ji-sung", "MF", "South Korea", 50, 450, None),
        ("Cha Bum-kun", "Cha_Bum-kun", "FW", "South Korea", 150, 450, None),
        ("Lee Kang-in", "Lee_Kang-in", "MF", "South Korea", 40, 200, None),
        ("Kim Min-jae", "Kim_Min-jae", "DF", "South Korea", 10, 250, None),
        ("Hidetoshi Nakata", "Hidetoshi_Nakata", "MF", "Japan", 60, 400, None),
        ("Shinji Kagawa", "Shinji_Kagawa", "MF", "Japan", 100, 450, None),
        ("Keisuke Honda", "Keisuke_Honda", "MF", "Japan", 80, 450, None),
        ("Shinji Okazaki", "Shinji_Okazaki", "FW", "Japan", 150, 500, None),
        ("Takumi Minamino", "Takumi_Minamino", "FW", "Japan", 80, 350, None),
        ("Kaoru Mitoma", "Kaoru_Mitoma", "FW", "Japan", 50, 180, None),
        ("Wataru Endo", "Wataru_Endo", "MF", "Japan", 20, 400, None),
        ("Tim Cahill", "Tim_Cahill", "FW", "Australia", 100, 500, None),
        ("Harry Kewell", "Harry_Kewell", "MF", "Australia", 80, 450, None),
        ("Mark Viduka", "Mark_Viduka", "FW", "Australia", 150, 400, None),
        ("Mile Jedinak", "Mile_Jedinak", "MF", "Australia", 20, 400, None),
        ("Salah Mejri", "Salah_Mejri", "DF", "Tunisia", 10, 300, None),
        ("Wahbi Khazri", "Wahbi_Khazri", "FW", "Tunisia", 100, 400, None),
        ("Youssef Msakni", "Youssef_Msakni", "FW", "Tunisia", 100, 400, None),
        ("André Onana", "André_Onana", "GK", "Cameroon", 0, 350, 120),
        ("Samuel Eto'o", "Samuel_Eto'o", "FW", "Cameroon", 370, 750, None),
        ("Roger Milla", "Roger_Milla", "FW", "Cameroon", 200, 450, None),
        ("Rigobert Song", "Rigobert_Song", "DF", "Cameroon", 10, 500, None),
        ("Patrick Mboma", "Patrick_Mboma", "FW", "Cameroon", 100, 350, None),
        ("Didier Drogba", "Didier_Drogba", "FW", "Ivory Coast", 300, 650, None),
        ("Yaya Touré", "Yaya_Touré", "MF", "Ivory Coast", 100, 600, None),
        ("Kolo Touré", "Kolo_Touré", "DF", "Ivory Coast", 20, 600, None),
        ("Salomon Kalou", "Salomon_Kalou", "FW", "Ivory Coast", 150, 550, None),
        ("Gervinho", "Gervinho", "FW", "Ivory Coast", 120, 450, None),
        ("Wilfried Zaha", "Wilfried_Zaha", "FW", "Ivory Coast", 100, 450, None),
        ("Nicolas Pépé", "Nicolas_Pépé", "FW", "Ivory Coast", 80, 350, None),
        ("Sébastien Haller", "Sébastien_Haller", "FW", "Ivory Coast", 120, 350, None),
        ("Michael Essien", "Michael_Essien", "MF", "Ghana", 50, 550, None),
        ("Abedi Pele", "Abedi_Pele", "MF", "Ghana", 150, 500, None),
        ("Asamoah Gyan", "Asamoah_Gyan", "FW", "Ghana", 180, 500, None),
        ("Thomas Partey", "Thomas_Partey", "MF", "Ghana", 20, 350, None),
        ("Mohammed Kudus", "Mohammed_Kudus", "MF", "Ghana", 50, 200, None),
        ("Jordan Ayew", "Jordan_Ayew", "FW", "Ghana", 100, 450, None),
        ("André Ayew", "André_Ayew", "FW", "Ghana", 100, 500, None),
        ("Tony Yeboah", "Tony_Yeboah", "FW", "Ghana", 150, 400, None),
        ("George Weah", "George_Weah", "FW", "Liberia", 200, 450, None),
        ("Freddy Rincón", "Freddy_Rincón", "MF", "Colombia", 50, 450, None),
        ("James Rodríguez", "James_Rodríguez", "MF", "Colombia", 120, 450, None),
        ("Juan Cuadrado", "Juan_Cuadrado", "MF", "Colombia", 80, 550, None),
        ("David Ospina", "David_Ospina", "GK", "Colombia", 0, 500, 160),
        ("Carlos Bacca", "Carlos_Bacca", "FW", "Colombia", 200, 450, None),
        ("Luis Díaz", "Luis_Díaz_(footballer,_born_1997)", "FW", "Colombia", 80, 250, None),
        ("Jhon Córdoba", "Jhon_Córdoba", "FW", "Colombia", 100, 350, None),
        ("Arturo Vidal", "Arturo_Vidal", "MF", "Chile", 80, 700, None),
        ("Gary Medel", "Gary_Medel", "DF", "Chile", 20, 550, None),
        ("Claudio Bravo", "Claudio_Bravo", "GK", "Chile", 0, 650, 220),
        ("Alexis Sánchez", "Alexis_Sánchez", "FW", "Chile", 250, 700, None),
        ("Eduardo Vargas", "Eduardo_Vargas", "FW", "Chile", 150, 450, None),
        ("Charles Aránguiz", "Charles_Aránguiz", "MF", "Chile", 40, 450, None),
        ("Jean Beausejour", "Jean_Beausejour", "DF", "Chile", 20, 450, None),
        ("Enzo Francescoli", "Enzo_Francescoli", "FW", "Uruguay", 200, 500, None),
        ("Diego Forlán", "Diego_Forlán", "FW", "Uruguay", 300, 650, None),
        ("Luis Suárez", "Luis_Suárez", "FW", "Uruguay", 550, 850, None),
        ("Edinson Cavani", "Edinson_Cavani", "FW", "Uruguay", 400, 700, None),
        ("Diego Godín", "Diego_Godín", "DF", "Uruguay", 30, 700, None),
        ("José María Giménez", "José_María_Giménez", "DF", "Uruguay", 15, 350, None),
        ("Federico Valverde", "Federico_Valverde", "MF", "Uruguay", 40, 300, None),
        ("Rodrigo Bentancur", "Rodrigo_Bentancur", "MF", "Uruguay", 20, 350, None),
        ("Obdulio Varela", "Obdulio_Varela", "MF", "Uruguay", 20, 300, None),
        ("Juan Alberto Schiaffino", "Juan_Alberto_Schiaffino", "MF", "Uruguay", 80, 300, None),
        ("Alcides Ghiggia", "Alcides_Ghiggia", "FW", "Uruguay", 50, 250, None),
        ("Diego Maradona", "Diego_Maradona", "MF", "Argentina", 345, 680, None),
        ("Lionel Messi", "Lionel_Messi", "FW", "Argentina", 850, 1100, None),
        ("Gabriel Batistuta", "Gabriel_Batistuta", "FW", "Argentina", 350, 550, None),
        ("Mario Kempes", "Mario_Kempes", "FW", "Argentina", 300, 550, None),
        ("Alfredo Di Stéfano", "Alfredo_Di_Stéfano", "FW", "Argentina", 509, 704, None),
        ("Omar Sívori", "Omar_Sívori", "FW", "Argentina", 250, 400, None),
        ("Antonio Carbajal", "Antonio_Carbajal", "GK", "Mexico", 0, 500, 150),
        ("Jorge Campos", "Jorge_Campos", "GK", "Mexico", 0, 450, 120),
        ("Rafael Márquez", "Rafael_Márquez", "DF", "Mexico", 30, 650, None),
        ("Guillermo Ochoa", "Guillermo_Ochoa", "GK", "Mexico", 0, 700, 220),
        ("Hirving Lozano", "Hirving_Lozano", "FW", "Mexico", 100, 350, None),
        ("Chicharito", "Javier_Hernández", "FW", "Mexico", 250, 550, None),
        ("Cuauhtémoc Blanco", "Cuauhtémoc_Blanco", "FW", "Mexico", 200, 550, None),
        ("Hugo Sánchez", "Hugo_Sánchez", "FW", "Mexico", 450, 700, None),
        ("Andrés Guardado", "Andrés_Guardado", "MF", "Mexico", 40, 700, None),
        ("Héctor Herrera", "Héctor_Herrera", "MF", "Mexico", 40, 550, None),
        ("Carlos Vela", "Carlos_Vela", "FW", "Mexico", 200, 500, None),
        ("Giovani dos Santos", "Giovani_dos_Santos", "FW", "Mexico", 100, 400, None),
        ("Miguel Layún", "Miguel_Layún", "DF", "Mexico", 30, 450, None),
        ("Sunil Chhetri", "Sunil_Chhetri", "FW", "India", 90, 400, None),
        ("Baichung Bhutia", "Baichung_Bhutia", "FW", "India", 40, 250, None),
        ("Ali Daei", "Ali_Daei", "FW", "Iran", 109, 150, None),
        ("Ali Karimi", "Ali_Karimi", "MF", "Iran", 50, 350, None),
        ("Sardar Azmoun", "Sardar_Azmoun", "FW", "Iran", 100, 300, None),
        ("Mehdi Taremi", "Mehdi_Taremi", "FW", "Iran", 150, 400, None),
        ("Yassine Bounou", "Yassine_Bounou", "GK", "Morocco", 0, 350, 130),
        ("Romelu Lukaku", "Romelu_Lukaku", "FW", "Belgium", 320, 650, None),
        ("Eden Hazard", "Eden_Hazard", "FW", "Belgium", 170, 550, None),
        ("Kevin De Bruyne", "Kevin_De_Bruyne", "MF", "Belgium", 160, 650, None),
        ("Vincent Kompany", "Vincent_Kompany", "DF", "Belgium", 30, 550, None),
        ("Thibaut Courtois", "Thibaut_Courtois", "GK", "Belgium", 0, 620, 230),
        ("Jan Vertonghen", "Jan_Vertonghen", "DF", "Belgium", 30, 700, None),
        ("Toby Alderweireld", "Toby_Alderweireld", "DF", "Belgium", 20, 650, None),
        ("Dries Mertens", "Dries_Mertens", "FW", "Belgium", 200, 600, None),
        ("Axel Witsel", "Axel_Witsel", "MF", "Belgium", 50, 650, None),
        ("Youri Tielemans", "Youri_Tielemans", "MF", "Belgium", 60, 400, None),
        ("Jeremy Doku", "Jérémy_Doku", "FW", "Belgium", 40, 200, None),
        ("Loïs Openda", "Loïs_Openda", "FW", "Belgium", 100, 250, None),
        ("Christian Pulisic", "Christian_Pulisic", "MF", "United States", 80, 350, None),
        ("Landon Donovan", "Landon_Donovan", "FW", "United States", 180, 500, None),
        ("Clint Dempsey", "Clint_Dempsey", "FW", "United States", 150, 500, None),
        ("Tim Howard", "Tim_Howard", "GK", "United States", 0, 650, 200),
        ("Brian McBride", "Brian_McBride", "FW", "United States", 100, 400, None),
        ("Weston McKennie", "Weston_McKennie", "MF", "United States", 30, 300, None),
        ("Tyler Adams", "Tyler_Adams", "MF", "United States", 10, 250, None),
        ("Gio Reyna", "Giovanni_Reyna", "MF", "United States", 30, 180, None),
        ("Folarin Balogun", "Folarin_Balogun", "FW", "United States", 50, 150, None),
        ("Alphonso Davies", "Alphonso_Davies", "DF", "Canada", 20, 250, None),
        ("Jonathan David", "Jonathan_David", "FW", "Canada", 100, 250, None),
        ("Atiba Hutchinson", "Atiba_Hutchinson", "MF", "Canada", 20, 600, None),
        ("Craig Forrest", "Craig_Forrest", "GK", "Canada", 0, 300, 80),
        ("Keylor Navas", "Keylor_Navas", "GK", "Costa Rica", 0, 620, 210),
        ("Bryan Ruiz", "Bryan_Ruiz", "MF", "Costa Rica", 50, 500, None),
        ("Joel Campbell", "Joel_Campbell", "FW", "Costa Rica", 50, 350, None),
        ("Paulo Wanchope", "Paulo_Wanchope", "FW", "Costa Rica", 100, 400, None),
        ("Carlos Ruiz", "Carlos_Ruiz_(Guatemalan_footballer)", "FW", "Guatemala", 80, 350, None),
        ("Blas Pérez", "Blas_Pérez", "FW", "Panama", 50, 350, None),
        ("Román Torres", "Román_Torres", "DF", "Panama", 10, 400, None),
        ("Luis Chávez", "Luis_Chávez_(Mexican_footballer)", "MF", "Mexico", 20, 250, None),
        ("Santiago Giménez", "Santiago_Giménez", "FW", "Mexico", 80, 200, None),
        ("Edson Álvarez", "Edson_Álvarez", "MF", "Mexico", 20, 300, None),
        ("César Azpilicueta", "César_Azpilicueta", "DF", "Spain", 20, 650, None),
        ("Koke", "Koke_(footballer,_born_1992)", "MF", "Spain", 50, 600, None),
        ("Saúl Ñíguez", "Saúl_Ñíguez", "MF", "Spain", 50, 450, None),
        ("Marcos Llorente", "Marcos_Llorente", "MF", "Spain", 40, 350, None),
        ("Mikel Merino", "Mikel_Merino", "MF", "Spain", 40, 350, None),
        ("Fabián Ruiz", "Fabián_Ruiz", "MF", "Spain", 30, 350, None),
        ("Pau Torres", "Pau_Torres", "DF", "Spain", 10, 300, None),
        ("Eric García", "Eric_García_(footballer,_born_2001)", "DF", "Spain", 5, 200, None),
        ("Íñigo Martínez", "Íñigo_Martínez", "DF", "Spain", 20, 450, None),
        ("Dani Parejo", "Dani_Parejo", "MF", "Spain", 50, 600, None),
        ("José Gayà", "José_Gayà", "DF", "Spain", 15, 400, None),
        ("Gerard Moreno", "Gerard_Moreno", "FW", "Spain", 150, 400, None),
        ("Joselu", "Joselu", "FW", "Spain", 150, 450, None),
        ("Borja Iglesias", "Borja_Iglesias", "FW", "Spain", 150, 400, None),
        ("Iñaki Williams", "Iñaki_Williams", "FW", "Spain", 120, 450, None),
        ("Yeremy Pino", "Yeremy_Pino", "FW", "Spain", 40, 180, None),
        ("Álex Baena", "Álex_Baena", "MF", "Spain", 40, 200, None),
        ("Fermín López", "Fermín_López", "MF", "Spain", 20, 100, None),
        ("Pablo Gavi", "Gavi_(footballer)", "MF", "Spain", 10, 150, None),
        ("Alejandro Balde", "Alejandro_Balde", "DF", "Spain", 5, 150, None),
        ("Ronald Araújo", "Ronald_Araújo", "DF", "Uruguay", 10, 200, None),
        ("Manuel Ugarte", "Manuel_Ugarte", "MF", "Uruguay", 10, 200, None),
        ("Maxi Gómez", "Maxi_Gómez", "FW", "Uruguay", 100, 350, None),
        ("Cristian Olivera", "Cristian_Olivera", "FW", "Uruguay", 30, 150, None),
        ("Nahuel Molina", "Nahuel_Molina", "DF", "Argentina", 10, 250, None),
        ("Cristian Romero", "Cristian_Romero_(footballer,_born_1998)", "DF", "Argentina", 10, 250, None),
        ("Nicolás Otamendi", "Nicolás_Otamendi", "DF", "Argentina", 20, 550, None),
        ("Lisandro Martínez", "Lisandro_Martínez", "DF", "Argentina", 10, 250, None),
        ("Marcos Acuña", "Marcos_Acuña", "DF", "Argentina", 15, 400, None),
        ("Nicolás Tagliafico", "Nicolás_Tagliafico", "DF", "Argentina", 15, 400, None),
        ("Leandro Paredes", "Leandro_Paredes", "MF", "Argentina", 20, 400, None),
        ("Rodrigo De Paul", "Rodrigo_De_Paul", "MF", "Argentina", 40, 450, None),
        ("Exequiel Palacios", "Exequiel_Palacios", "MF", "Argentina", 20, 250, None),
        ("Thiago Almada", "Thiago_Almada", "MF", "Argentina", 40, 200, None),
        ("Valentín Carboni", "Valentín_Carboni", "MF", "Argentina", 10, 80, None),
        ("Alejandro Garnacho", "Alejandro_Garnacho", "FW", "Argentina", 40, 120, None),
        ("Facundo Pellistri", "Facundo_Pellistri", "FW", "Argentina", 20, 120, None),
        ("Giuliano Simeone", "Giuliano_Simeone", "FW", "Argentina", 20, 100, None),
        ("Evanilson", "Evanilson_(footballer,_born_1999)", "FW", "Brazil", 80, 200, None),
        ("Savinho", "Sávio_(footballer,_born_2004)", "FW", "Brazil", 30, 100, None),
        ("Estêvão", "Estêvão_(footballer)", "FW", "Brazil", 20, 60, None),
        ("Andreas Pereira", "Andreas_Pereira", "MF", "Brazil", 40, 350, None),
        ("Bruno Guimarães", "Bruno_Guimarães", "MF", "Brazil", 30, 300, None),
        ("Joelinton", "Joelinton", "MF", "Brazil", 50, 350, None),
        ("Lucas Paquetá", "Lucas_Paquetá", "MF", "Brazil", 50, 300, None),
        ("Éder Militão", "Éder_Militão", "DF", "Brazil", 15, 250, None),
        ("Danilo", "Danilo_(footballer,_born_1991)", "DF", "Brazil", 20, 500, None),
        ("Alex Sandro", "Alex_Sandro", "DF", "Brazil", 20, 550, None),
        ("Bremer", "Bremer_(footballer)", "DF", "Brazil", 15, 250, None),
        ("Gabriel Magalhães", "Gabriel_Magalhães", "DF", "Brazil", 15, 250, None),
        ("Murillo", "Murillo_(footballer,_born_2002)", "DF", "Brazil", 5, 100, None),
        ("Weverton", "Weverton_(footballer,_born_1987)", "GK", "Brazil", 0, 450, 160),
        ("Bento", "Bento_(footballer)", "GK", "Brazil", 0, 150, 50),
        ("John Kennedy", "John_Kennedy_(Brazilian_footballer)", "FW", "Brazil", 40, 120, None),
        ("Pedro", "Pedro_(footballer,_born_1997)", "FW", "Brazil", 120, 250, None),
        ("Gabigol", "Gabriel_Barbosa", "FW", "Brazil", 200, 400, None),
        ("Arrascaeta", "Giorgian_de_Arrascaeta", "MF", "Uruguay", 100, 400, None),
        ("Germán Cano", "Germán_Cano", "FW", "Argentina", 300, 550, None),
        ("Tiquinho Soares", "Tiquinho_Soares", "FW", "Brazil", 150, 400, None),
        ("Luis Advíncula", "Luis_Advíncula", "DF", "Peru", 15, 450, None),
        ("Yoshimar Yotún", "Yoshimar_Yotún", "MF", "Peru", 20, 450, None),
        ("André Carrillo", "André_Carrillo", "FW", "Peru", 50, 450, None),
        ("Christian Cueva", "Christian_Cueva", "MF", "Peru", 40, 400, None),
        ("Pedro Gallese", "Pedro_Gallese", "GK", "Peru", 0, 400, 120),
        ("Miguel Trauco", "Miguel_Trauco", "DF", "Peru", 10, 350, None),
        ("Renato Tapia", "Renato_Tapia", "MF", "Peru", 15, 350, None),
        ("Edison Flores", "Edison_Flores", "FW", "Peru", 50, 350, None),
        ("Raúl Ruidíaz", "Raúl_Ruidíaz", "FW", "Peru", 150, 400, None),
        ("Salvador Cabañas", "Salvador_Cabañas", "FW", "Paraguay", 150, 350, None),
        ("Roque Santa Cruz", "Roque_Santa_Cruz", "FW", "Paraguay", 200, 550, None),
        ("José Luis Chilavert", "José_Luis_Chilavert", "GK", "Paraguay", 67, 720, 250),
        ("Antolín Alcaraz", "Antolín_Alcaraz", "DF", "Paraguay", 10, 400, None),
        ("Miguel Almirón", "Miguel_Almirón", "MF", "Paraguay", 60, 350, None),
        ("Julio Enciso", "Julio_Enciso", "FW", "Paraguay", 30, 120, None),
        ("Antonio Sanabria", "Antonio_Sanabria", "FW", "Paraguay", 80, 300, None),
        ("Óscar Cardozo", "Óscar_Cardozo", "FW", "Paraguay", 350, 700, None),
        ("José Giménez", "José_María_Giménez", "DF", "Uruguay", 15, 350, None),
        ("Carlos Sánchez", "Carlos_Sánchez_(Uruguayan_footballer)", "MF", "Uruguay", 40, 500, None),
        ("Cristian Rodríguez", "Cristian_Rodríguez", "MF", "Uruguay", 50, 550, None),
        ("Diego Lugano", "Diego_Lugano", "DF", "Uruguay", 20, 500, None),
        ("Diego Pérez", "Diego_Pérez_(footballer)", "MF", "Uruguay", 10, 450, None),
        ("Sebastián Abreu", "Sebastián_Abreu", "FW", "Uruguay", 400, 800, None),
        ("Álvaro Recoba", "Álvaro_Recoba", "FW", "Uruguay", 100, 400, None),
        ("Nicolás de la Cruz", "Nicolás_de_la_Cruz", "MF", "Uruguay", 40, 300, None),
        ("Facundo Pellistri", "Facundo_Pellistri", "FW", "Argentina", 20, 120, None),
        ("Matías Vecino", "Matías_Vecino", "MF", "Uruguay", 30, 400, None),
        ("Lucas Torreira", "Lucas_Torreira", "MF", "Uruguay", 20, 350, None),
        ("Giorgian de Arrascaeta", "Giorgian_de_Arrascaeta", "MF", "Uruguay", 100, 400, None),
        ("Brian Rodríguez", "Brian_Rodríguez", "FW", "Uruguay", 40, 200, None),
        ("Agustín Canobbio", "Agustín_Canobbio", "FW", "Uruguay", 40, 200, None),
        ("Maxi Pereira", "Maxi_Pereira", "DF", "Uruguay", 20, 700, None),
        ("Egidio Arévalo Ríos", "Egidio_Arévalo_Ríos", "MF", "Uruguay", 10, 500, None),
        ("Diego Alonso", "Diego_Alonso", "FW", "Uruguay", 100, 400, None),
        ("Abel Hernández", "Abel_Hernández", "FW", "Uruguay", 150, 400, None),
        ("Cristhian Stuani", "Cristhian_Stuani", "FW", "Uruguay", 200, 500, None),
        ("Edinson Cavani", "Edinson_Cavani", "FW", "Uruguay", 400, 700, None),
        ("Luis Suárez Díaz", "Luis_Suárez", "FW", "Uruguay", 550, 850, None),
        ("Martin Caceres", "Martín_Cáceres", "DF", "Uruguay", 15, 550, None),
        ("Fernando Muslera", "Fernando_Muslera", "GK", "Uruguay", 0, 700, 240),
        ("Sergio Rochet", "Sergio_Rochet", "GK", "Uruguay", 0, 250, 80),
        ("Guillermo Varela", "Guillermo_Varela", "DF", "Uruguay", 5, 250, None),
        ("Mathías Olivera", "Mathías_Olivera", "DF", "Uruguay", 10, 250, None),
        ("Sebastian Coates", "Sebastián_Coates", "DF", "Uruguay", 25, 500, None),
        ("Bruno Fornaroli", "Bruno_Fornaroli", "FW", "Uruguay", 150, 400, None),
        ("Jonathan Rodriguez", "Jonathan_Rodríguez_(footballer,_born_1993)", "FW", "Uruguay", 120, 400, None),
        ("Diego Rossi", "Diego_Rossi", "FW", "Uruguay", 100, 300, None),
        ("Facundo Torres", "Facundo_Torres", "FW", "Uruguay", 60, 200, None),
        ("Brian Ocampo", "Brian_Ocampo", "FW", "Uruguay", 20, 150, None),
        ("Thiago Silva", "Thiago_Silva", "DF", "Brazil", 40, 750, None),
        ("Marquinhos", "Marquinhos", "DF", "Brazil", 40, 520, None),
        ("Casemiro", "Casemiro", "MF", "Brazil", 60, 550, None),
        ("Neymar Jr", "Neymar", "MF", "Brazil", 450, 700, None),
        ("Vinicius Jr", "Vinícius_Júnior", "FW", "Brazil", 120, 300, None),
        ("Rodrygo Goes", "Rodrygo", "FW", "Brazil", 80, 250, None),
        ("Raphinha Dias", "Raphinha", "FW", "Brazil", 80, 280, None),
        ("Gabriel Martinelli", "Gabriel_Martinelli", "FW", "Brazil", 70, 220, None),
        ("Bruno Guimaraes", "Bruno_Guimarães", "MF", "Brazil", 30, 300, None),
        ("Andre", "André_(footballer,_born_2001)", "MF", "Brazil", 10, 150, None),
        ("Joao Gomes", "João_Gomes_(footballer)", "MF", "Brazil", 10, 150, None),
        ("Douglas Luiz", "Douglas_Luiz", "MF", "Brazil", 20, 300, None),
        ("Fred Midfielder", "Fred_(footballer,_born_1993)", "MF", "Brazil", 30, 400, None),
        ("Richarlison de Andrade", "Richarlison", "FW", "Brazil", 100, 300, None),
        ("Matheus Cunha", "Matheus_Cunha", "FW", "Brazil", 80, 250, None),
        ("Igor Jesus", "Igor_Jesus", "FW", "Brazil", 40, 120, None),
        ("Vitor Roque", "Vitor_Roque", "FW", "Brazil", 40, 120, None),
        ("Kaio Jorge", "Kaio_Jorge", "FW", "Brazil", 30, 100, None),
        ("Paulinho", "Paulinho_(footballer,_born_1988)", "MF", "Brazil", 80, 600, None),
        ("Fernandinho", "Fernandinho", "MF", "Brazil", 50, 750, None),
        ("Miranda", "Miranda_(footballer,_born_1984)", "DF", "Brazil", 20, 600, None),
        ("David Luiz", "David_Luiz", "DF", "Brazil", 40, 650, None),
        ("Dani Alves", "Dani_Alves", "DF", "Brazil", 55, 900, None),
        ("Maicon Sisenando", "Maicon_(footballer,_born_1981)", "DF", "Brazil", 35, 600, None),
        ("Filipe Luís", "Filipe_Luís", "DF", "Brazil", 20, 650, None),
        ("Marcelo Vieira", "Marcelo_(footballer,_born_1988)", "DF", "Brazil", 50, 650, None),
        ("Alex Sandro Lobo", "Alex_Sandro", "DF", "Brazil", 20, 550, None),
        ("Renan Lodi", "Renan_Lodi", "DF", "Brazil", 15, 300, None),
        ("Emerson Royal", "Emerson_Royal", "DF", "Brazil", 10, 250, None),
        ("Yan Couto", "Yan_Couto", "DF", "Brazil", 5, 150, None),
        ("Vanderson", "Vanderson_(footballer)", "DF", "Brazil", 10, 150, None),
        ("Guilherme Arana", "Guilherme_Arana", "DF", "Brazil", 15, 300, None),
        ("Carlos Augusto", "Carlos_Augusto", "DF", "Brazil", 15, 200, None),
        ("Nino", "Nino_(footballer,_born_1997)", "DF", "Brazil", 15, 250, None),
        ("Robert Renan", "Robert_Renan", "DF", "Brazil", 5, 80, None),
        ("Gerson", "Gerson_(footballer,_born_1997)", "MF", "Brazil", 50, 350, None),
        ("Everton Ribeiro", "Éverton_Ribeiro", "MF", "Brazil", 80, 600, None),
        ("Arrascaeta Mid", "Giorgian_de_Arrascaeta", "MF", "Uruguay", 100, 400, None),
        ("Allan", "Allan_(footballer,_born_1991)", "MF", "Brazil", 20, 450, None),
        ("Thiago Motta", "Thiago_Motta", "MF", "Italy", 30, 500, None),
        ("Jorginho Frello", "Jorginho_(footballer,_born_1991)", "MF", "Italy", 30, 450, None),
        ("Emerson Palmieri", "Emerson_Palmieri", "DF", "Italy", 10, 350, None),
        ("Rafael Tolói", "Rafael_Tolói", "DF", "Italy", 15, 400, None),
        ("Roger Ibañez", "Roger_Ibañez", "DF", "Brazil", 15, 250, None),
        ("Bremer Silva", "Bremer_(footballer)", "DF", "Brazil", 15, 250, None),
        ("Gleison Bremer", "Bremer_(footballer)", "DF", "Brazil", 15, 250, None),
        ("Lucas Beraldo", "Lucas_Beraldo", "DF", "Brazil", 5, 80, None),
        ("Jean Lucas", "Jean_Lucas", "MF", "Brazil", 20, 250, None),
        ("Andreas Pereira Mid", "Andreas_Pereira", "MF", "Brazil", 40, 350, None),
        ("Matheus França", "Matheus_França", "MF", "Brazil", 20, 100, None),
        ("Marquinhos Gabriel", "Marquinhos_Gabriel", "MF", "Brazil", 50, 400, None),
        ("Diego Ribas", "Diego_(footballer,_born_1985)", "MF", "Brazil", 120, 550, None),
        ("Oscar dos Santos", "Oscar_(footballer,_born_1991)", "MF", "Brazil", 100, 450, None),
        ("Philippe Coutinho Mid", "Philippe_Coutinho", "MF", "Brazil", 120, 500, None),
        ("Lucas Moura Fwd", "Lucas_Moura", "FW", "Brazil", 100, 450, None),
        ("Willian Borges", "Willian_(footballer,_born_1988)", "MF", "Brazil", 100, 600, None),
        ("Hulk Givanildo", "Hulk_(footballer)", "FW", "Brazil", 300, 650, None),
        ("Diego Tardelli", "Diego_Tardelli", "FW", "Brazil", 200, 500, None),
        ("Alexandre Pato", "Alexandre_Pato", "FW", "Brazil", 150, 400, None),
        ("Nilmar", "Nilmar", "FW", "Brazil", 150, 400, None),
        ("Vágner Love", "Vágner_Love", "FW", "Brazil", 350, 700, None),
        ("Keirrison", "Keirrison", "FW", "Brazil", 80, 200, None),
        ("Dentinho", "Dentinho", "FW", "Brazil", 80, 350, None),
        ("Rafael Sóbis", "Rafael_Sóbis", "FW", "Brazil", 150, 450, None),
        ("Alecsandro", "Alecsandro", "FW", "Brazil", 150, 450, None),
        ("Borges", "Borges_(footballer)", "FW", "Brazil", 150, 400, None),
        ("Obina", "Obina", "FW", "Brazil", 120, 350, None),
        ("Dodô", "Dodô_(footballer,_born_1998)", "DF", "Brazil", 10, 200, None),
        ("Kenedy", "Kenedy_(footballer)", "MF", "Brazil", 30, 250, None),
        ("Malcom", "Malcom_(footballer)", "FW", "Brazil", 100, 350, None),
        ("David Neres", "David_Neres", "FW", "Brazil", 80, 300, None),
        ("Taison", "Taison", "MF", "Brazil", 100, 500, None),
        ("Douglas Costa", "Douglas_Costa", "FW", "Brazil", 80, 450, None),
        ("Bernard", "Bernard_(footballer)", "MF", "Brazil", 60, 400, None),
        ("Everton Cebolinha", "Everton_Soares", "FW", "Brazil", 100, 400, None),
        ("Gabriel Barbosa", "Gabriel_Barbosa", "FW", "Brazil", 200, 400, None),
        ("Bruno Henrique", "Bruno_Henrique_(footballer,_born_1990)", "FW", "Brazil", 150, 350, None),
        ("Giorgian Arrascaeta", "Giorgian_de_Arrascaeta", "MF", "Uruguay", 100, 400, None),
        ("Pedro Guilherme", "Pedro_(footballer,_born_1997)", "FW", "Brazil", 120, 250, None),
        ("Gerson Santos", "Gerson_(footballer,_born_1997)", "MF", "Brazil", 50, 350, None),
        ("Ayrton Lucas", "Ayrton_Lucas", "DF", "Brazil", 15, 250, None),
        ("Fabrício Bruno", "Fabrício_Bruno", "DF", "Brazil", 15, 200, None),
        ("Léo Ortiz", "Léo_Ortiz", "DF", "Brazil", 15, 250, None),
        ("Wesley", "Wesley_(footballer,_born_2005)", "FW", "Brazil", 20, 60, None),
        ("Luiz Henrique", "Luiz_Henrique_(footballer,_born_2001)", "FW", "Brazil", 40, 180, None),
        ("Igor Paixão", "Igor_Paixão", "FW", "Brazil", 40, 150, None),
        ("Marcos Leonardo", "Marcos_Leonardo", "FW", "Brazil", 50, 150, None),
        ("Ângelo Gabriel", "Ângelo_Gabriel", "FW", "Brazil", 20, 100, None),
        ("Andrey Santos", "Andrey_Santos", "MF", "Brazil", 10, 100, None),
        ("Gordon Banks", "Gordon_Banks", "GK", "England", 0, 590, 220),
        ("Peter Shilton", "Peter_Shilton", "GK", "England", 1, 1250, 450),
        ("Ray Clemence", "Ray_Clemence", "GK", "England", 0, 1100, 400),
        ("Pat Jennings", "Pat_Jennings", "GK", "Northern Ireland", 0, 1100, 380),
        ("Neville Southall", "Neville_Southall", "GK", "Wales", 0, 800, 280),
        ("Packie Bonner", "Packie_Bonner", "GK", "Ireland", 0, 700, 220),
        ("Bruce Grobbelaar", "Bruce_Grobbelaar", "GK", "Zimbabwe", 0, 750, 250),
        ("Hans Tilkowski", "Hans_Tilkowski", "GK", "Germany", 0, 500, 160),
        ("Harald Schumacher", "Harald_Schumacher", "GK", "Germany", 0, 550, 180),
        ("Andreas Köpke", "Andreas_Köpke", "GK", "Germany", 0, 550, 180),
        ("Jens Lehmann", "Jens_Lehmann", "GK", "Germany", 0, 650, 210),
        ("Rene Adler", "René_Adler", "GK", "Germany", 0, 350, 110),
        ("Roman Weidenfeller", "Roman_Weidenfeller", "GK", "Germany", 0, 450, 150),
        ("Bernd Leno", "Bernd_Leno", "GK", "Germany", 0, 450, 140),
        ("Kevin Trapp", "Kevin_Trapp", "GK", "Germany", 0, 400, 130),
        ("Sven Ulreich", "Sven_Ulreich", "GK", "Germany", 0, 350, 110),
        ("Diego Alves", "Diego_Alves", "GK", "Brazil", 0, 450, 140),
        ("Victor", "Victor_(footballer,_born_1983)", "GK", "Brazil", 0, 500, 160),
        ("Fábio", "Fábio_(footballer,_born_1980)", "GK", "Brazil", 0, 900, 320),
        ("Diego Costa GK", "Diego_Costa", "FW", "Spain", 200, 450, None),
    ]

    seen: set[str] = set()
    players: list[dict] = []
    for name, wiki, position, nationality, goals, appearances, clean_sheets in data:
        key = slugify(name)
        wiki_key = wiki.lower()
        if key in seen or wiki_key in seen:
            continue
        seen.add(key)
        seen.add(wiki_key)
        player = {
            "id": key,
            "name": name,
            "wikipediaTitle": wiki,
            "position": position,
            "nationality": nationality,
            "goals": goals,
            "appearances": appearances,
            "cleanSheets": clean_sheets if position == "GK" else None,
            "birthYear": None,
            "nationalTeams": [nationality],
            "photo": f"/assets/players/photos/{key}.jpg",
            "photoSource": None,
            "photoOk": False,
        }
        players.append(player)
        if len(players) >= TARGET_COUNT:
            break

    return players


def fetch_thumbnail(title: str) -> str | None:
    url = (
        "https://en.wikipedia.org/api/rest_v1/page/summary/"
        + urllib.parse.quote(title)
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    thumb = payload.get("thumbnail") or {}
    source = thumb.get("source")
    if isinstance(source, str) and source:
        return source.split("?")[0]
    return None


def download_photo(url: str, dest: Path) -> bool:
    # Keep Wikipedia thumbnail size as returned (rewriting px size triggers 400).
    cleaned = url.split("?")[0]
    req = urllib.request.Request(
        cleaned,
        headers={
            "User-Agent": USER_AGENT,
            "Referer": "https://en.wikipedia.org/",
            "Accept": "image/*,*/*",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return False
    if len(data) < 800:
        return False
    dest.write_bytes(data)
    return True


def is_usable_jpg(path: Path) -> bool:
    return path.exists() and path.stat().st_size > MIN_JPG_BYTES


def apply_photo_status(player: dict) -> dict:
    """Set photo path + photoOk from files on disk (JPG ok, SVG placeholder not)."""
    pid = player["id"]
    jpg_path = PHOTOS_DIR / f"{pid}.jpg"
    svg_path = PHOTOS_DIR / f"{pid}.svg"
    if is_usable_jpg(jpg_path):
        player["photo"] = f"/assets/players/photos/{pid}.jpg"
        player["photoOk"] = True
    else:
        if svg_path.exists():
            player["photo"] = f"/assets/players/photos/{pid}.svg"
        player["photoOk"] = False
    return player


def sync_photo_ok_from_disk() -> tuple[int, int]:
    """Update players.json photoOk/photo paths from the photos directory."""
    if not META_PATH.exists():
        raise FileNotFoundError(f"Missing dataset: {META_PATH}")
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    ok = 0
    for player in data["players"]:
        apply_photo_status(player)
        if player["photoOk"]:
            ok += 1
    data["count"] = len(data["players"])
    META_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return ok, len(data["players"]) - ok


def write_placeholder(dest: Path, name: str) -> None:
    initials = "".join(part[0] for part in name.split()[:2]).upper() or "?"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="500" viewBox="0 0 500 500">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1b4332"/>
      <stop offset="100%" stop-color="#081c15"/>
    </linearGradient>
  </defs>
  <rect width="500" height="500" fill="url(#g)"/>
  <circle cx="250" cy="190" r="90" fill="#40916c"/>
  <text x="250" y="210" text-anchor="middle" font-family="Georgia, serif" font-size="72" fill="#d8f3dc">{initials}</text>
  <text x="250" y="360" text-anchor="middle" font-family="Georgia, serif" font-size="28" fill="#d8f3dc">{name[:22]}</text>
</svg>
"""
    dest.with_suffix(".svg").write_text(svg, encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)

    players = build_players()
    print(f"Unique players before fill: {len(players)}")

    # If under 500, we still proceed with what we have; pad from extras if needed.
    # Dedup already applied; report count.
    enriched: list[dict] = []
    for i, player in enumerate(players, start=1):
        photo_path = PHOTOS_DIR / f"{player['id']}.jpg"
        svg_path = PHOTOS_DIR / f"{player['id']}.svg"
        source = None
        if is_usable_jpg(photo_path):
            player["photo"] = f"/assets/players/photos/{player['id']}.jpg"
            player["photoSource"] = "cached"
            player["photoOk"] = True
        else:
            source = fetch_thumbnail(player["wikipediaTitle"])
            time.sleep(0.35)
            if source and download_photo(source, photo_path):
                player["photo"] = f"/assets/players/photos/{player['id']}.jpg"
                player["photoSource"] = source
                player["photoOk"] = True
                if svg_path.exists():
                    svg_path.unlink()
                time.sleep(0.25)
            else:
                write_placeholder(svg_path, player["name"])
                player["photo"] = f"/assets/players/photos/{player['id']}.svg"
                player["photoSource"] = source
                player["photoOk"] = False
        enriched.append(player)
        if i % 25 == 0:
            print(f"Processed {i}/{len(players)}")

    photo_ok_count = sum(1 for player in enriched if player["photoOk"])
    META_PATH.write_text(
        json.dumps(
            {
                "version": 1,
                "count": len(enriched),
                "fields": {
                    "goals": "Approximate career goals (club + international when commonly cited)",
                    "appearances": "Approximate career matches played",
                    "cleanSheets": "For goalkeepers only: approximate matches without conceding",
                    "birthYear": "Approximate year of birth when known; null excluded from birthYear rankings",
                    "nationalTeams": "Senior national teams represented (e.g. [\"Brazil\"])",
                    "photoOk": "True when a usable JPG exists under photos/; SVG placeholders are false",
                },
                "players": enriched,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    README_PATH.write_text(
        """# Player assets

`players.json` holds the famous-players pool used by Blindly Ranked.

- Photos are downloaded from Wikipedia page thumbnails when available.
- Missing photos fall back to a generated SVG placeholder.
- `photoOk` is true only for usable JPG files (SVG placeholders are false).
- Match draws only include players with `photoOk: true`.
- Goals, appearances and clean sheets are approximate career totals for gameplay.

Regenerate with:

```bash
python3 scripts/generate_players_dataset.py
```

Re-sync `photoOk` from files on disk (e.g. after a background download):

```bash
python3 scripts/generate_players_dataset.py --sync-photos
```

Enrich `birthYear` from Wikidata (P569):

```bash
python3 scripts/enrich_birth_years.py
```

Strengthen Brazilian / national-team coverage (`nationalTeams`):

```bash
python3 scripts/enrich_selecao_players.py
```
""",
        encoding="utf-8",
    )
    print(f"Wrote {len(enriched)} players to {META_PATH}")
    print(f"photoOk=true: {photo_ok_count}; photoOk=false: {len(enriched) - photo_ok_count}")


if __name__ == "__main__":
    import sys

    if "--sync-photos" in sys.argv:
        ok_count, bad_count = sync_photo_ok_from_disk()
        print(f"Synced photoOk from disk: true={ok_count} false={bad_count}")
    else:
        main()
