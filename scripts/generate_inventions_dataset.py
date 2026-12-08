#!/usr/bin/env python3
"""Build the inventions catalog and fetch Wikipedia lead images.

Birth year is stored only when the credit is a single inventor with a year.
Teams, paired inventors, and credits without a year stay null so that metric
skips them.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, write_dataset  # noqa: E402

ASSET_ROOT = ROOT / "frontend" / "public" / "assets" / "inventions"
PHOTO_ROOT = ASSET_ROOT / "photos"
DATASET_PATH = ASSET_ROOT / "inventions.json"

# name, year, inventor, birth or None, invention wiki, inventor wiki
RAW: list[tuple[str, int, str, int | None, str, str]] = [
    ("Imprensa de tipos móveis", 1440, "Johannes Gutenberg", 1400, "Printing_press", "Johannes_Gutenberg"),
    ("Microscópio composto", 1590, "Zacharias Janssen", 1585, "Optical_microscope", "Zacharias_Janssen"),
    ("Telescópio", 1608, "Hans Lippershey", 1570, "Telescope", "Hans_Lippershey"),
    ("Régua de cálculo", 1622, "William Oughtred", 1574, "Slide_rule", "William_Oughtred"),
    ("Calculadora mecânica", 1642, "Blaise Pascal", 1623, "Pascal's_calculator", "Blaise_Pascal"),
    ("Barômetro", 1643, "Evangelista Torricelli", 1608, "Barometer", "Evangelista_Torricelli"),
    ("Bomba de vácuo", 1650, "Otto von Guericke", 1602, "Vacuum_pump", "Otto_von_Guericke"),
    ("Relógio de pêndulo", 1656, "Christiaan Huygens", 1629, "Pendulum_clock", "Christiaan_Huygens"),
    ("Máquina de calcular de Leibniz", 1673, "Gottfried Leibniz", 1646, "Stepped_reckoner", "Gottfried_Wilhelm_Leibniz"),
    ("Semear mecânico", 1701, "Jethro Tull", 1674, "Seed_drill", "Jethro_Tull_(agriculturist)"),
    ("Máquina a vapor de Newcomen", 1712, "Thomas Newcomen", 1664, "Newcomen_atmospheric_engine", "Thomas_Newcomen"),
    ("Piano", 1700, "Bartolomeo Cristofori", 1655, "Piano", "Bartolomeo_Cristofori"),
    ("Termômetro de mercúrio", 1714, "Daniel Fahrenheit", 1686, "Mercury-in-glass_thermometer", "Daniel_Gabriel_Fahrenheit"),
    ("Lançadeira volante", 1733, "John Kay", 1704, "Flying_shuttle", "John_Kay_(flying_shuttle)"),
    ("Fogão Franklin", 1742, "Benjamin Franklin", 1706, "Franklin_stove", "Benjamin_Franklin"),
    ("Garrafa de Leyden", 1745, "Ewald von Kleist", 1700, "Leyden_jar", "Ewald_Georg_von_Kleist"),
    ("Para-raios", 1752, "Benjamin Franklin", 1706, "Lightning_rod", "Benjamin_Franklin"),
    ("Spinning Jenny", 1764, "James Hargreaves", 1720, "Spinning_jenny", "James_Hargreaves"),
    ("Máquina a vapor de Watt", 1769, "James Watt", 1736, "Watt_steam_engine", "James_Watt"),
    ("Water Frame", 1769, "Richard Arkwright", 1732, "Water_frame", "Richard_Arkwright"),
    ("Automóvel a vapor", 1769, "Nicolas-Joseph Cugnot", 1725, "Nicolas-Joseph_Cugnot", "Fardier_à_vapeur"),
    ("Tear mecânico", 1785, "Edmund Cartwright", 1743, "Power_loom", "Edmund_Cartwright"),
    ("Balão de ar quente", 1783, "Irmãos Montgolfier", None, "Hot_air_balloon", "Montgolfier_brothers"),
    ("Paraquedas moderno", 1783, "Louis-Sébastien Lenormand", 1757, "Parachute", "Louis-Sébastien_Lenormand"),
    ("Barco a vapor", 1787, "John Fitch", 1743, "Steamboat", "John_Fitch_(inventor)"),
    ("Descaroçador de algodão", 1793, "Eli Whitney", 1765, "Cotton_gin", "Eli_Whitney"),
    ("Prensa hidráulica", 1795, "Joseph Bramah", 1748, "Hydraulic_press", "Joseph_Bramah"),
    ("Vacina contra varíola", 1796, "Edward Jenner", 1749, "Smallpox_vaccine", "Edward_Jenner"),
    ("Litografia", 1796, "Alois Senefelder", 1771, "Lithography", "Alois_Senefelder"),
    ("Bateria elétrica", 1800, "Alessandro Volta", 1745, "Voltaic_pile", "Alessandro_Volta"),
    ("Tear Jacquard", 1801, "Joseph Marie Jacquard", 1752, "Jacquard_machine", "Joseph_Marie_Jacquard"),
    ("Locomotiva a vapor", 1804, "Richard Trevithick", 1771, "Steam_locomotive", "Richard_Trevithick"),
    ("Barco a vapor comercial", 1807, "Robert Fulton", 1765, "North_River_Steamboat", "Robert_Fulton"),
    ("Lâmpada de segurança para minas", 1815, "Humphry Davy", 1778, "Davy_lamp", "Humphry_Davy"),
    ("Estetoscópio", 1816, "René Laennec", 1781, "Stethoscope", "René_Laennec"),
    ("Bicicleta de equilíbrio", 1817, "Karl von Drais", 1785, "Dandy_horse", "Karl_Drais"),
    ("Motor elétrico experimental", 1821, "Michael Faraday", 1791, "Homopolar_motor", "Michael_Faraday"),
    ("Eletroímã", 1825, "William Sturgeon", 1783, "Electromagnet", "William_Sturgeon"),
    ("Fósforo de fricção", 1826, "John Walker", 1781, "Match", "John_Walker_(inventor)"),
    ("Máquina de escrever inicial", 1829, "William Austin Burt", 1792, "Typographer_(typewriter)", "William_Austin_Burt"),
    ("Sistema Braille", 1829, "Louis Braille", 1809, "Braille", "Louis_Braille"),
    ("Máquina de costura", 1830, "Barthélemy Thimonnier", 1793, "Sewing_machine", "Barthélemy_Thimonnier"),
    ("Dínamo elétrico", 1831, "Michael Faraday", 1791, "Dynamo", "Michael_Faraday"),
    ("Telégrafo elétrico", 1837, "Samuel Morse", 1791, "Electrical_telegraph", "Samuel_Morse"),
    ("Código Morse", 1838, "Samuel Morse", 1791, "Morse_code", "Samuel_Morse"),
    ("Fotografia (daguerreótipo)", 1839, "Louis Daguerre", 1787, "Daguerreotype", "Louis_Daguerre"),
    ("Borracha vulcanizada", 1839, "Charles Goodyear", 1800, "Vulcanization", "Charles_Goodyear"),
    ("Colheitadeira mecânica", 1831, "Cyrus McCormick", 1809, "Reaper", "Cyrus_McCormick"),
    ("Pneus pneumáticos", 1845, "Robert William Thomson", 1822, "Tire", "Robert_William_Thomson"),
    ("Alfinete de segurança", 1849, "Walter Hunt", 1796, "Safety_pin", "Walter_Hunt_(inventor)"),
    ("Elevador com sistema de segurança", 1852, "Elisha Otis", 1811, "Elevator", "Elisha_Otis"),
    ("Giroscópio", 1852, "Léon Foucault", 1819, "Gyroscope", "Léon_Foucault"),
    ("Fósforo de segurança", 1855, "Johan Edvard Lundström", 1815, "Safety_match", "Johan_Edvard_Lundström"),
    ("Conversor Bessemer", 1856, "Henry Bessemer", 1813, "Bessemer_process", "Henry_Bessemer"),
    ("Antissepsia cirúrgica", 1865, "Joseph Lister", 1827, "Joseph_Lister", "Antiseptic"),
    ("Dinamite", 1867, "Alfred Nobel", 1833, "Dynamite", "Alfred_Nobel"),
    ("Máquina de escrever comercial", 1868, "Christopher Sholes", 1819, "Sholes_and_Glidden_typewriter", "Christopher_Latham_Sholes"),
    ("Freio a ar ferroviário", 1869, "George Westinghouse", 1846, "Railway_air_brake", "George_Westinghouse"),
    ("Telefone", 1876, "Alexander Graham Bell", 1847, "Telephone", "Alexander_Graham_Bell"),
    ("Fonógrafo", 1877, "Thomas Edison", 1847, "Phonograph", "Thomas_Edison"),
    ("Motor de combustão de quatro tempos", 1876, "Nikolaus Otto", 1832, "Otto_engine", "Nicolaus_Otto"),
    ("Lâmpada incandescente prática", 1879, "Thomas Edison", 1847, "Incandescent_light_bulb", "Thomas_Edison"),
    ("Automóvel a gasolina", 1885, "Karl Benz", 1844, "Benz_Patent-Motorwagen", "Karl_Benz"),
    ("Motocicleta", 1885, "Gottlieb Daimler", 1834, "Daimler_Reitwagen", "Gottlieb_Daimler"),
    ("Motor de corrente alternada", 1887, "Nikola Tesla", 1856, "Induction_motor", "Nikola_Tesla"),
    ("Câmera Kodak", 1888, "George Eastman", 1854, "Kodak", "George_Eastman"),
    ("Pneus de bicicleta", 1888, "John Boyd Dunlop", 1840, "John_Boyd_Dunlop", "Pneumatic_tire"),
    ("Cinema (cinetoscópio)", 1891, "Thomas Edison", 1847, "Kinetoscope", "Thomas_Edison"),
    ("Motor a diesel", 1893, "Rudolf Diesel", 1858, "Diesel_engine", "Rudolf_Diesel"),
    ("Rádio", 1895, "Guglielmo Marconi", 1874, "Guglielmo_Marconi", "History_of_radio"),
    ("Raio X", 1895, "Wilhelm Röntgen", 1845, "X-ray", "Wilhelm_Röntgen"),
    ("Aspirador de pó", 1901, "Hubert Cecil Booth", 1871, "Vacuum_cleaner", "Hubert_Cecil_Booth"),
    ("Avião motorizado", 1903, "Irmãos Wright", None, "Wright_Flyer", "Wright_brothers"),
    ("Ar-condicionado moderno", 1902, "Willis Carrier", 1876, "Air_conditioning", "Willis_Carrier"),
    ("Plástico Bakelite", 1907, "Leo Baekeland", 1863, "Bakelite", "Leo_Baekeland"),
    ("Helicóptero funcional", 1939, "Igor Sikorsky", 1889, "VS-300", "Igor_Sikorsky"),
    ("Televisão eletrônica", 1927, "Philo Farnsworth", 1906, "Philo_Farnsworth", "History_of_television"),
    ("Penicilina", 1928, "Alexander Fleming", 1881, "Penicillin", "Alexander_Fleming"),
    ("Nylon", 1935, "Wallace Carothers", 1896, "Nylon", "Wallace_Carothers"),
    ("Máquina de café expresso moderna", 1938, "Achille Gaggia", 1895, "Espresso_machine", "Achille_Gaggia"),
    ("Computador programável Z3", 1941, "Konrad Zuse", 1910, "Z3_(computer)", "Konrad_Zuse"),
    ("Primeiro reator nuclear", 1942, "Enrico Fermi", 1901, "Chicago_Pile-1", "Enrico_Fermi"),
    ("Computador eletrônico ENIAC", 1945, "J. Presper Eckert e John Mauchly", None, "ENIAC", "J._Presper_Eckert"),
    ("Forno de micro-ondas", 1945, "Percy Spencer", 1894, "Microwave_oven", "Percy_Spencer"),
    ("Transistor", 1947, "Bardeen, Brattain e Shockley", None, "Transistor", "John_Bardeen"),
    ("Cartão de crédito moderno", 1950, "Frank McNamara", 1895, "Diners_Club", "Credit_card"),
    ("Vacina contra poliomielite", 1955, "Jonas Salk", 1914, "Polio_vaccine", "Jonas_Salk"),
    ("Circuito integrado", 1958, "Jack Kilby", 1923, "Integrated_circuit", "Jack_Kilby"),
    ("Laser", 1960, "Theodore Maiman", 1927, "Laser", "Theodore_Maiman"),
    ("Mouse de computador", 1964, "Douglas Engelbart", 1925, "Computer_mouse", "Douglas_Engelbart"),
    ("Memória RAM dinâmica (DRAM)", 1966, "Robert Dennard", 1932, "Dynamic_random-access_memory", "Robert_H._Dennard"),
    ("Internet (ARPANET)", 1969, "Equipe liderada por Lawrence Roberts", None, "ARPANET", "Lawrence_Roberts_(scientist)"),
    ("Microprocessador", 1971, "Ted Hoff, Federico Faggin e Stanley Mazor", None, "Intel_4004", "Federico_Faggin"),
    ("E-mail em rede", 1971, "Ray Tomlinson", 1941, "Ray_Tomlinson", "Email"),
    ("Telefone celular portátil", 1973, "Martin Cooper", 1928, "Motorola_DynaTAC", "Martin_Cooper_(inventor)"),
    ("Computador pessoal Apple II", 1977, "Steve Wozniak", 1950, "Apple_II", "Steve_Wozniak"),
    ("World Wide Web", 1989, "Tim Berners-Lee", 1955, "World_Wide_Web", "Tim_Berners-Lee"),
    ("GPS operacional", 1993, "Projeto liderado pelo Departamento de Defesa dos EUA", None, "Global_Positioning_System", "GPS_satellite"),
    ("Impressora 3D por estereolitografia", 1984, "Chuck Hull", 1939, "Stereolithography", "Chuck_Hull"),
    ("ChatGPT", 2022, "OpenAI", None, "ChatGPT", "OpenAI"),
]


def build_items() -> list[dict]:
    items: list[dict] = []
    seen: set[str] = set()
    for name, year, inventor, birth, wiki, inventor_wiki in RAW:
        item_id = slugify(name)
        if item_id in seen:
            raise SystemExit(f"duplicate id: {item_id}")
        seen.add(item_id)
        fallbacks: list[list[str]] = []
        if inventor_wiki and inventor_wiki != wiki:
            fallbacks.append(["en", inventor_wiki])
        items.append(
            {
                "id": item_id,
                "name": name,
                "inventor": inventor,
                "inventionYear": year,
                "birthYear": birth,
                "wikipediaTitle": wiki,
                "wikiFallbacks": fallbacks,
                "photo": f"/assets/inventions/photos/{item_id}.jpg",
                "photoSource": None,
                "photoOk": False,
            }
        )
    if len(items) != 100:
        raise SystemExit(f"expected 100 inventions, got {len(items)}")
    return items


def main() -> None:
    items = build_items()
    print(f"Fetching photos for {len(items)} inventions…")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTO_ROOT,
        asset_prefix="/assets/inventions/photos",
        label_key="name",
        sleep_summary=0.35,
        sleep_download=0.2,
        placeholder_colors={
            "top": "#3a2414",
            "bottom": "#140e0a",
            "accent": "#c4783a",
            "text": "#f6f1e6",
        },
    )
    for item in enriched:
        item.pop("wikiFallbacks", None)
    ok = sum(1 for item in enriched if item.get("photoOk"))
    with_birth = sum(1 for item in enriched if isinstance(item.get("birthYear"), int))
    payload = {
        "version": 1,
        "count": len(enriched),
        "fields": {
            "inventor": "Credit shown under the name. Not a ranking metric.",
            "inventionYear": "Year the invention was created. Hidden until reveal.",
            "birthYear": "Birth year only when there is one inventor and a year. Hidden until reveal.",
            "photoOk": "True when a usable image exists under photos/",
        },
        "inventions": enriched,
    }
    write_dataset(DATASET_PATH, payload)
    print(f"Wrote {DATASET_PATH} photoOk={ok} birthYear={with_birth}")
    missing = [item["id"] for item in enriched if not item.get("photoOk")]
    if missing:
        print("missing photos:", ", ".join(missing))


if __name__ == "__main__":
    main()
