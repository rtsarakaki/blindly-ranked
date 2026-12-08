#!/usr/bin/env python3
"""Generate films catalog with posters, boxOffice USD, releaseYear."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402
from film_pt_titles import pt_title  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "films"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "films.json"
README_PATH = OUT_DIR / "README.md"
# 200 classics already published, plus 79 box-office titles that were missing.
TARGET_COUNT = 279
ASSET_PREFIX = "/assets/films/photos"

# original English title (stable id source), wikipediaTitle, boxOfficeUSD, releaseYear
# Display title/name uses Brazilian Portuguese via film_pt_titles.pt_title()
FILMS: list[tuple[str, str, int, int]] = [
    ("Avatar", "Avatar_(2009_film)", 2_923_000_000, 2009),
    ("Avengers: Endgame", "Avengers:_Endgame", 2_799_000_000, 2019),
    ("Avatar: The Way of Water", "Avatar:_The_Way_of_Water", 2_320_000_000, 2022),
    ("Titanic", "Titanic_(1997_film)", 2_264_000_000, 1997),
    ("Star Wars: The Force Awakens", "Star_Wars:_The_Force_Awakens", 2_071_000_000, 2015),
    ("Avengers: Infinity War", "Avengers:_Infinity_War", 2_052_000_000, 2018),
    ("Spider-Man: No Way Home", "Spider-Man:_No_Way_Home", 1_921_000_000, 2021),
    ("Jurassic World", "Jurassic_World", 1_671_000_000, 2015),
    ("The Lion King", "The_Lion_King_(2019_film)", 1_663_000_000, 2019),
    ("The Avengers", "The_Avengers_(2012_film)", 1_519_000_000, 2012),
    ("Furious 7", "Furious_7", 1_515_000_000, 2015),
    ("Top Gun: Maverick", "Top_Gun:_Maverick", 1_496_000_000, 2022),
    ("Frozen II", "Frozen_II", 1_450_000_000, 2019),
    ("Barbie", "Barbie_(film)", 1_446_000_000, 2023),
    ("Avengers: Age of Ultron", "Avengers:_Age_of_Ultron", 1_405_000_000, 2015),
    ("The Super Mario Bros. Movie", "The_Super_Mario_Bros._Movie", 1_361_000_000, 2023),
    ("Black Panther", "Black_Panther_(film)", 1_349_000_000, 2018),
    ("Harry Potter and the Deathly Hallows – Part 2", "Harry_Potter_and_the_Deathly_Hallows_–_Part_2", 1_342_000_000, 2011),
    ("Star Wars: The Last Jedi", "Star_Wars:_The_Last_Jedi", 1_333_000_000, 2017),
    ("Jurassic World: Fallen Kingdom", "Jurassic_World:_Fallen_Kingdom", 1_310_000_000, 2018),
    ("Frozen", "Frozen_(2013_film)", 1_290_000_000, 2013),
    ("Beauty and the Beast", "Beauty_and_the_Beast_(2017_film)", 1_264_000_000, 2017),
    ("Incredibles 2", "Incredibles_2", 1_243_000_000, 2018),
    ("The Fate of the Furious", "The_Fate_of_the_Furious", 1_236_000_000, 2017),
    ("Iron Man 3", "Iron_Man_3", 1_215_000_000, 2013),
    ("Minions", "Minions_(film)", 1_159_000_000, 2015),
    ("Captain America: Civil War", "Captain_America:_Civil_War", 1_153_000_000, 2016),
    ("Aquaman", "Aquaman_(film)", 1_152_000_000, 2018),
    ("The Lord of the Rings: The Return of the King", "The_Lord_of_the_Rings:_The_Return_of_the_King", 1_147_000_000, 2003),
    ("Spider-Man: Far From Home", "Spider-Man:_Far_From_Home", 1_132_000_000, 2019),
    ("Captain Marvel", "Captain_Marvel_(film)", 1_131_000_000, 2019),
    ("Transformers: Dark of the Moon", "Transformers:_Dark_of_the_Moon", 1_124_000_000, 2011),
    ("Skyfall", "Skyfall", 1_109_000_000, 2012),
    ("Transformers: Age of Extinction", "Transformers:_Age_of_Extinction", 1_104_000_000, 2014),
    ("The Dark Knight Rises", "The_Dark_Knight_Rises", 1_085_000_000, 2012),
    ("Joker", "Joker_(2019_film)", 1_079_000_000, 2019),
    ("Star Wars: Episode I – The Phantom Menace", "Star_Wars:_Episode_I_–_The_Phantom_Menace", 1_027_000_000, 1999),
    ("Pirates of the Caribbean: Dead Man's Chest", "Pirates_of_the_Caribbean:_Dead_Man's_Chest", 1_066_000_000, 2006),
    ("Despicable Me 3", "Despicable_Me_3", 1_035_000_000, 2017),
    ("Rogue One", "Rogue_One", 1_058_000_000, 2016),
    ("Finding Dory", "Finding_Dory", 1_029_000_000, 2016),
    ("Zootopia", "Zootopia", 1_025_000_000, 2016),
    ("The Dark Knight", "The_Dark_Knight", 1_006_000_000, 2008),
    ("The Jungle Book", "The_Jungle_Book_(2016_film)", 967_000_000, 2016),
    ("The Hunger Games: Catching Fire", "The_Hunger_Games:_Catching_Fire", 865_000_000, 2013),
    ("Inside Out", "Inside_Out_(2015_film)", 859_000_000, 2015),
    ("Inside Out 2", "Inside_Out_2", 1_699_000_000, 2024),
    ("Deadpool & Wolverine", "Deadpool_&_Wolverine", 1_338_000_000, 2024),
    ("Oppenheimer", "Oppenheimer_(film)", 976_000_000, 2023),
    ("Dune: Part Two", "Dune:_Part_Two", 715_000_000, 2024),
    ("Guardians of the Galaxy Vol. 3", "Guardians_of_the_Galaxy_Vol._3", 845_000_000, 2023),
    ("The Batman", "The_Batman_(film)", 772_000_000, 2022),
    ("No Time to Die", "No_Time_to_Die", 774_000_000, 2021),
    ("Doctor Strange in the Multiverse of Madness", "Doctor_Strange_in_the_Multiverse_of_Madness", 956_000_000, 2022),
    ("Thor: Love and Thunder", "Thor:_Love_and_Thunder", 761_000_000, 2022),
    ("Black Panther: Wakanda Forever", "Black_Panther:_Wakanda_Forever", 859_000_000, 2022),
    ("Spider-Man", "Spider-Man_(2002_film)", 825_000_000, 2002),
    ("Spider-Man 2", "Spider-Man_2", 789_000_000, 2004),
    ("Spider-Man 3", "Spider-Man_3", 895_000_000, 2007),
    ("The Amazing Spider-Man", "The_Amazing_Spider-Man_(film)", 758_000_000, 2012),
    ("Iron Man", "Iron_Man_(2008_film)", 585_000_000, 2008),
    ("Iron Man 2", "Iron_Man_2", 624_000_000, 2010),
    ("Thor", "Thor_(film)", 449_000_000, 2011),
    ("Thor: Ragnarok", "Thor:_Ragnarok", 854_000_000, 2017),
    ("Guardians of the Galaxy", "Guardians_of_the_Galaxy_(film)", 773_000_000, 2014),
    ("Guardians of the Galaxy Vol. 2", "Guardians_of_the_Galaxy_Vol._2", 864_000_000, 2017),
    ("Doctor Strange", "Doctor_Strange_(2016_film)", 678_000_000, 2016),
    ("Ant-Man", "Ant-Man_(film)", 519_000_000, 2015),
    ("Black Widow", "Black_Widow_(2021_film)", 380_000_000, 2021),
    ("Shang-Chi and the Legend of the Ten Rings", "Shang-Chi_and_the_Legend_of_the_Ten_Rings", 432_000_000, 2021),
    ("Eternals", "Eternals_(film)", 402_000_000, 2021),
    ("The Matrix", "The_Matrix", 467_000_000, 1999),
    ("The Matrix Reloaded", "The_Matrix_Reloaded", 742_000_000, 2003),
    ("Inception", "Inception", 839_000_000, 2010),
    ("Interstellar", "Interstellar_(film)", 773_000_000, 2014),
    ("The Prestige", "The_Prestige", 110_000_000, 2006),
    ("Dunkirk", "Dunkirk_(2017_film)", 527_000_000, 2017),
    ("Tenet", "Tenet_(film)", 365_000_000, 2020),
    ("Gladiator", "Gladiator_(2000_film)", 465_000_000, 2000),
    ("Gladiator II", "Gladiator_II", 460_000_000, 2024),
    ("Braveheart", "Braveheart", 213_000_000, 1995),
    ("Forrest Gump", "Forrest_Gump", 678_000_000, 1994),
    ("The Shawshank Redemption", "The_Shawshank_Redemption", 29_000_000, 1994),
    ("Pulp Fiction", "Pulp_Fiction", 214_000_000, 1994),
    ("Fight Club", "Fight_Club", 101_000_000, 1999),
    ("The Godfather", "The_Godfather", 250_000_000, 1972),
    ("The Godfather Part II", "The_Godfather_Part_II", 93_000_000, 1974),
    ("Goodfellas", "Goodfellas", 47_000_000, 1990),
    ("Scarface", "Scarface_(1983_film)", 66_000_000, 1983),
    ("Casino", "Casino_(1995_film)", 116_000_000, 1995),
    ("Schindler's List", "Schindler's_List", 322_000_000, 1993),
    ("Saving Private Ryan", "Saving_Private_Ryan", 482_000_000, 1998),
    ("Jurassic Park", "Jurassic_Park_(film)", 1_058_000_000, 1993),
    ("E.T. the Extra-Terrestrial", "E.T._the_Extra-Terrestrial", 793_000_000, 1982),
    ("Star Wars", "Star_Wars_(film)", 775_000_000, 1977),
    ("The Empire Strikes Back", "The_Empire_Strikes_Back", 538_000_000, 1980),
    ("Return of the Jedi", "Return_of_the_Jedi", 475_000_000, 1983),
    ("Raiders of the Lost Ark", "Raiders_of_the_Lost_Ark", 390_000_000, 1981),
    ("Indiana Jones and the Last Crusade", "Indiana_Jones_and_the_Last_Crusade", 474_000_000, 1989),
    ("Back to the Future", "Back_to_the_Future", 381_000_000, 1985),
    ("Back to the Future Part II", "Back_to_the_Future_Part_II", 332_000_000, 1989),
    ("Ghostbusters", "Ghostbusters", 295_000_000, 1984),
    ("Ghostbusters", "Ghostbusters_(2016_film)", 229_000_000, 2016),
    ("Alien", "Alien_(film)", 106_000_000, 1979),
    ("Aliens", "Aliens_(film)", 131_000_000, 1986),
    ("Terminator 2: Judgment Day", "Terminator_2:_Judgment_Day", 520_000_000, 1991),
    ("The Terminator", "The_Terminator", 78_000_000, 1984),
    ("Die Hard", "Die_Hard", 141_000_000, 1988),
    ("Die Hard with a Vengeance", "Die_Hard_with_a_Vengeance", 366_000_000, 1995),
    ("Mad Max: Fury Road", "Mad_Max:_Fury_Road", 380_000_000, 2015),
    ("John Wick", "John_Wick_(film)", 86_000_000, 2014),
    ("John Wick: Chapter 4", "John_Wick:_Chapter_4", 440_000_000, 2023),
    ("Mission: Impossible – Fallout", "Mission:_Impossible_–_Fallout", 791_000_000, 2018),
    ("Mission: Impossible – Dead Reckoning Part One", "Mission:_Impossible_–_Dead_Reckoning_Part_One", 568_000_000, 2023),
    ("Casino Royale", "Casino_Royale_(2006_film)", 599_000_000, 2006),
    ("Spectre", "Spectre_(2015_film)", 881_000_000, 2015),
    ("GoldenEye", "GoldenEye", 352_000_000, 1995),
    ("The Lord of the Rings: The Fellowship of the Ring", "The_Lord_of_the_Rings:_The_Fellowship_of_the_Ring", 888_000_000, 2001),
    ("The Lord of the Rings: The Two Towers", "The_Lord_of_the_Rings:_The_Two_Towers", 948_000_000, 2002),
    ("The Hobbit: An Unexpected Journey", "The_Hobbit:_An_Unexpected_Journey", 1_017_000_000, 2012),
    ("Harry Potter and the Philosopher's Stone", "Harry_Potter_and_the_Philosopher's_Stone_(film)", 1_024_000_000, 2001),
    ("Harry Potter and the Chamber of Secrets", "Harry_Potter_and_the_Chamber_of_Secrets_(film)", 882_000_000, 2002),
    ("Harry Potter and the Prisoner of Azkaban", "Harry_Potter_and_the_Prisoner_of_Azkaban_(film)", 797_000_000, 2004),
    ("Harry Potter and the Goblet of Fire", "Harry_Potter_and_the_Goblet_of_Fire_(film)", 897_000_000, 2005),
    ("Harry Potter and the Order of the Phoenix", "Harry_Potter_and_the_Order_of_the_Phoenix_(film)", 942_000_000, 2007),
    ("Harry Potter and the Half-Blood Prince", "Harry_Potter_and_the_Half-Blood_Prince_(film)", 935_000_000, 2009),
    ("Harry Potter and the Deathly Hallows – Part 1", "Harry_Potter_and_the_Deathly_Hallows_–_Part_1", 977_000_000, 2010),
    ("Fantastic Beasts and Where to Find Them", "Fantastic_Beasts_and_Where_to_Find_Them_(film)", 814_000_000, 2016),
    ("The Hunger Games", "The_Hunger_Games_(film)", 694_000_000, 2012),
    ("The Hunger Games: Mockingjay – Part 1", "The_Hunger_Games:_Mockingjay_–_Part_1", 755_000_000, 2014),
    ("Twilight", "Twilight_(2008_film)", 393_000_000, 2008),
    ("The Twilight Saga: New Moon", "The_Twilight_Saga:_New_Moon", 711_000_000, 2009),
    ("The Twilight Saga: Eclipse", "The_Twilight_Saga:_Eclipse", 698_000_000, 2010),
    ("The Twilight Saga: Breaking Dawn – Part 2", "The_Twilight_Saga:_Breaking_Dawn_–_Part_2", 830_000_000, 2012),
    ("Frozen", "Frozen_(2013_film)", 1_290_000_000, 2013),
    ("Moana", "Moana_(2016_film)", 643_000_000, 2016),
    ("Moana 2", "Moana_2", 1_059_000_000, 2024),
    ("Encanto", "Encanto", 257_000_000, 2021),
    ("Coco", "Coco_(2017_film)", 814_000_000, 2017),
    ("Toy Story", "Toy_Story", 373_000_000, 1995),
    ("Toy Story 2", "Toy_Story_2", 497_000_000, 1999),
    ("Toy Story 3", "Toy_Story_3", 1_067_000_000, 2010),
    ("Toy Story 4", "Toy_Story_4", 1_073_000_000, 2019),
    ("Finding Nemo", "Finding_Nemo", 941_000_000, 2003),
    ("Up", "Up_(2009_film)", 735_000_000, 2009),
    ("Wall-E", "WALL-E", 521_000_000, 2008),
    ("Ratatouille", "Ratatouille", 624_000_000, 2007),
    ("The Incredibles", "The_Incredibles", 632_000_000, 2004),
    ("Shrek", "Shrek", 484_000_000, 2001),
    ("Shrek 2", "Shrek_2", 929_000_000, 2004),
    ("Shrek the Third", "Shrek_the_Third", 813_000_000, 2007),
    ("Shrek Forever After", "Shrek_Forever_After", 753_000_000, 2010),
    ("Despicable Me", "Despicable_Me", 543_000_000, 2010),
    ("Despicable Me 2", "Despicable_Me_2", 971_000_000, 2013),
    ("Minions: The Rise of Gru", "Minions:_The_Rise_of_Gru", 940_000_000, 2022),
    ("Ice Age", "Ice_Age_(2002_film)", 383_000_000, 2002),
    ("Ice Age: Dawn of the Dinosaurs", "Ice_Age:_Dawn_of_the_Dinosaurs", 887_000_000, 2009),
    ("How to Train Your Dragon", "How_to_Train_Your_Dragon_(2010_film)", 495_000_000, 2010),
    ("How to Train Your Dragon 2", "How_to_Train_Your_Dragon_2", 622_000_000, 2014),
    ("Kung Fu Panda", "Kung_Fu_Panda", 632_000_000, 2008),
    ("Kung Fu Panda 2", "Kung_Fu_Panda_2", 665_000_000, 2011),
    ("Madagascar", "Madagascar_(2005_film)", 542_000_000, 2005),
    ("The Secret Life of Pets", "The_Secret_Life_of_Pets", 875_000_000, 2016),
    ("Aladdin", "Aladdin_(2019_film)", 1_051_000_000, 2019),
    ("The Little Mermaid", "The_Little_Mermaid_(2023_film)", 570_000_000, 2023),
    ("Pirates of the Caribbean: The Curse of the Black Pearl", "Pirates_of_the_Caribbean:_The_Curse_of_the_Black_Pearl", 654_000_000, 2003),
    ("Pirates of the Caribbean: At World's End", "Pirates_of_the_Caribbean:_At_World's_End", 961_000_000, 2007),
    ("Pirates of the Caribbean: On Stranger Tides", "Pirates_of_the_Caribbean:_On_Stranger_Tides", 1_046_000_000, 2011),
    ("Alice in Wonderland", "Alice_in_Wonderland_(2010_film)", 1_025_000_000, 2010),
    ("Maleficent", "Maleficent_(film)", 758_000_000, 2014),
    ("The Chronicles of Narnia: The Lion, the Witch and the Wardrobe", "The_Chronicles_of_Narnia:_The_Lion,_the_Witch_and_the_Wardrobe", 745_000_000, 2005),
    ("Twilight", "Twilight_(2008_film)", 393_000_000, 2008),
    ("La La Land", "La_La_Land_(film)", 447_000_000, 2016),
    ("A Star Is Born", "A_Star_Is_Born_(2018_film)", 436_000_000, 2018),
    ("Bohemian Rhapsody", "Bohemian_Rhapsody_(film)", 911_000_000, 2018),
    ("Elvis", "Elvis_(2022_film)", 289_000_000, 2022),
    ("The Greatest Showman", "The_Greatest_Showman", 435_000_000, 2017),
    ("Wicked", "Wicked_(2024_film)", 759_000_000, 2024),
    ("Wonka", "Wonka_(film)", 635_000_000, 2023),
    ("Dune", "Dune_(2021_film)", 402_000_000, 2021),
    ("Blade Runner 2049", "Blade_Runner_2049", 259_000_000, 2017),
    ("Arrival", "Arrival_(film)", 203_000_000, 2016),
    ("Gravity", "Gravity_(film)", 723_000_000, 2013),
    ("The Martian", "The_Martian_(film)", 630_000_000, 2015),
    ("Gravity", "Gravity_(film)", 723_000_000, 2013),
    ("Life of Pi", "Life_of_Pi_(film)", 609_000_000, 2012),
    ("Slumdog Millionaire", "Slumdog_Millionaire", 378_000_000, 2008),
    ("Parasite", "Parasite_(2019_film)", 263_000_000, 2019),
    ("Everything Everywhere All at Once", "Everything_Everywhere_All_at_Once", 143_000_000, 2022),
    ("Get Out", "Get_Out_(film)", 255_000_000, 2017),
    ("A Quiet Place", "A_Quiet_Place_(film)", 341_000_000, 2018),
    ("It", "It_(2017_film)", 701_000_000, 2017),
    ("It Chapter Two", "It_Chapter_Two", 473_000_000, 2019),
    ("The Conjuring", "The_Conjuring", 320_000_000, 2013),
    ("Jaws", "Jaws_(film)", 476_000_000, 1975),
    ("The Exorcist", "The_Exorcist", 441_000_000, 1973),
    ("Psycho", "Psycho_(1960_film)", 50_000_000, 1960),
    ("Gone with the Wind", "Gone_with_the_Wind_(film)", 402_000_000, 1939),
    ("Casablanca", "Casablanca_(film)", 11_000_000, 1942),
    ("Citizen Kane", "Citizen_Kane", 2_000_000, 1941),
    ("2001: A Space Odyssey", "2001:_A_Space_Odyssey", 146_000_000, 1968),
    ("The Sound of Music", "The_Sound_of_Music_(film)", 286_000_000, 1965),
    ("Ben-Hur", "Ben-Hur_(1959_film)", 147_000_000, 1959),
    # Missing from the published catalog (worldwide box office, USD).
    ("Spider-Man: Brand New Day", "Spider-Man:_Brand_New_Day", 2_533_100_000, 2026),
    ("Ne Zha 2", "Ne_Zha_2", 2_270_700_000, 2025),
    ("Zootopia 2", "Zootopia_2", 1_870_300_000, 2025),
    ("The Odyssey", "The_Odyssey_(2026_film)", 1_807_000_000, 2026),
    ("Avatar: Fire and Ash", "Avatar:_Fire_and_Ash", 1_486_000_000, 2025),
    ("Toy Story 5", "Toy_Story_5", 1_149_300_000, 2026),
    ("Star Wars: The Rise of Skywalker", "Star_Wars:_The_Rise_of_Skywalker", 1_077_000_000, 2019),
    ("Lilo & Stitch", "Lilo_&_Stitch_(2025_film)", 1_038_000_000, 2025),
    ("Michael", "Michael_(2026_film)", 1_028_700_000, 2026),
    ("The Super Mario Galaxy Movie", "The_Super_Mario_Galaxy_Movie", 1_012_600_000, 2026),
    ("Jurassic World: Dominion", "Jurassic_World_Dominion", 1_002_000_000, 2022),
    ("The Lion King", "The_Lion_King_(1994_film)", 979_200_000, 1994),
    ("Despicable Me 4", "Despicable_Me_4", 972_000_000, 2024),
    ("The Hobbit: The Battle of the Five Armies", "The_Hobbit:_The_Battle_of_the_Five_Armies", 962_700_000, 2014),
    ("Jumanji: Welcome to the Jungle", "Jumanji:_Welcome_to_the_Jungle", 962_500_000, 2017),
    ("A Minecraft Movie", "A_Minecraft_Movie", 960_400_000, 2025),
    ("The Hobbit: The Desolation of Smaug", "The_Hobbit:_The_Desolation_of_Smaug", 959_100_000, 2013),
    ("Star Wars: Episode III – Revenge of the Sith", "Star_Wars:_Episode_III_–_Revenge_of_the_Sith", 905_600_000, 2005),
    ("The Battle at Lake Changjin", "The_Battle_at_Lake_Changjin", 902_500_000, 2021),
    ("Spider-Man: Homecoming", "Spider-Man:_Homecoming", 881_000_000, 2017),
    ("Ice Age: Continental Drift", "Ice_Age:_Continental_Drift", 877_200_000, 2012),
    ("Batman v Superman: Dawn of Justice", "Batman_v_Superman:_Dawn_of_Justice", 874_400_000, 2016),
    ("Wolf Warrior 2", "Wolf_Warrior_2", 870_300_000, 2017),
    ("Jurassic World Rebirth", "Jurassic_World_Rebirth", 869_100_000, 2025),
    ("Venom", "Venom_(2018_film)", 856_100_000, 2018),
    ("Transformers: Revenge of the Fallen", "Transformers:_Revenge_of_the_Fallen", 836_300_000, 2009),
    ("Wonder Woman", "Wonder_Woman_(2017_film)", 824_000_000, 2017),
    ("Hi, Mom", "Hi,_Mom_(2021_film)", 822_000_000, 2021),
    ("Independence Day", "Independence_Day_(1996_film)", 817_400_000, 1996),
    ("Jumanji: The Next Level", "Jumanji:_The_Next_Level", 801_700_000, 2019),
    ("The Da Vinci Code", "The_Da_Vinci_Code_(film)", 801_300_000, 2006),
    ("Pirates of the Caribbean: Dead Men Tell No Tales", "Pirates_of_the_Caribbean:_Dead_Men_Tell_No_Tales", 795_900_000, 2017),
    ("Demon Slayer: Infinity Castle", "Demon_Slayer:_Kimetsu_no_Yaiba_–_The_Movie:_Infinity_Castle", 793_600_000, 2025),
    ("2012", "2012_(film)", 791_200_000, 2009),
    ("Fast & Furious 6", "Fast_&_Furious_6", 788_700_000, 2013),
    ("Indiana Jones and the Kingdom of the Crystal Skull", "Indiana_Jones_and_the_Kingdom_of_the_Crystal_Skull", 786_600_000, 2008),
    ("Deadpool 2", "Deadpool_2", 785_900_000, 2018),
    ("Deadpool", "Deadpool_(film)", 782_800_000, 2016),
    ("Fast & Furious Presents: Hobbs & Shaw", "Hobbs_&_Shaw", 760_700_000, 2019),
    ("Suicide Squad", "Suicide_Squad_(2016_film)", 749_200_000, 2016),
    ("Madagascar 3: Europe's Most Wanted", "Madagascar_3:_Europe's_Most_Wanted", 746_900_000, 2012),
    ("X-Men: Days of Future Past", "X-Men:_Days_of_Future_Past", 746_000_000, 2014),
    ("Monsters University", "Monsters_University", 743_600_000, 2013),
    ("The Twilight Saga: Breaking Dawn – Part 1", "The_Twilight_Saga:_Breaking_Dawn_–_Part_1", 732_000_000, 2011),
    ("The Amazing Spider-Man 2", "The_Amazing_Spider-Man_2", 728_200_000, 2014),
    ("F9: The Fast Saga", "F9_(film)", 726_200_000, 2021),
    ("Ne Zha", "Ne_Zha_(2019_film)", 726_100_000, 2019),
    ("Mufasa: The Lion King", "Mufasa:_The_Lion_King", 722_600_000, 2024),
    ("Captain America: The Winter Soldier", "Captain_America:_The_Winter_Soldier", 714_400_000, 2014),
    ("Mission: Impossible – Rogue Nation", "Mission:_Impossible_–_Rogue_Nation", 710_900_000, 2015),
    ("Dawn of the Planet of the Apes", "Dawn_of_the_Planet_of_the_Apes", 710_600_000, 2014),
    ("Transformers", "Transformers_(film)", 709_700_000, 2007),
    ("Mamma Mia!", "Mamma_Mia!_(film)", 708_200_000, 2008),
    ("Fast X", "Fast_X", 704_900_000, 2023),
    ("The Wandering Earth", "The_Wandering_Earth", 700_000_000, 2019),
    ("Mission: Impossible – Ghost Protocol", "Mission:_Impossible_–_Ghost_Protocol", 694_700_000, 2011),
    ("The Devil Wears Prada 2", "The_Devil_Wears_Prada_2", 693_500_000, 2026),
    ("Spider-Man: Across the Spider-Verse", "Spider-Man:_Across_the_Spider-Verse", 690_800_000, 2023),
    ("Detective Chinatown 3", "Detective_Chinatown_3", 686_300_000, 2021),
    ("Project Hail Mary", "Project_Hail_Mary_(film)", 685_200_000, 2026),
    ("The Hunger Games: Mockingjay – Part 2", "The_Hunger_Games:_Mockingjay_–_Part_2", 684_500_000, 2015),
    ("The Sixth Sense", "The_Sixth_Sense", 672_800_000, 1999),
    ("Big Hero 6", "Big_Hero_6_(film)", 672_100_000, 2014),
    ("Full River Red", "Full_River_Red", 670_500_000, 2023),
    ("Man of Steel", "Man_of_Steel_(film)", 670_100_000, 2013),
    ("Ice Age: The Meltdown", "Ice_Age:_The_Meltdown", 667_300_000, 2006),
    ("Justice League", "Justice_League_(film)", 661_300_000, 2017),
    ("Pegasus 3", "Pegasus_3_(film)", 656_500_000, 2026),
    ("Fantastic Beasts: The Crimes of Grindelwald", "Fantastic_Beasts:_The_Crimes_of_Grindelwald", 655_800_000, 2018),
    ("Sing", "Sing_(2016_American_film)", 654_500_000, 2016),
    ("Men in Black 3", "Men_in_Black_3", 654_200_000, 2012),
    ("Star Wars: Episode II – Attack of the Clones", "Star_Wars:_Episode_II_–_Attack_of_the_Clones", 653_800_000, 2002),
    ("Thor: The Dark World", "Thor:_The_Dark_World", 644_800_000, 2013),
    ("Fast Five", "Fast_Five", 644_400_000, 2011),
    ("How to Train Your Dragon", "How_to_Train_Your_Dragon_(2025_film)", 636_900_000, 2025),
    ("F1: The Movie", "F1_(film)", 634_100_000, 2025),
    ("Hancock", "Hancock_(film)", 629_400_000, 2008),
    ("Water Gate Bridge", "The_Battle_at_Lake_Changjin_II", 626_600_000, 2022),
    ("Ant-Man and the Wasp", "Ant-Man_and_the_Wasp", 622_700_000, 2018),
    ("Lawrence of Arabia", "Lawrence_of_Arabia_(film)", 70_000_000, 1962),
    ("The Wizard of Oz", "The_Wizard_of_Oz", 30_000_000, 1939),
    ("Singin' in the Rain", "Singin'_in_the_Rain", 7_000_000, 1952),
    ("West Side Story", "West_Side_Story_(1961_film)", 44_000_000, 1961),
    ("Grease", "Grease_(film)", 396_000_000, 1978),
    ("Dirty Dancing", "Dirty_Dancing", 214_000_000, 1987),
    ("Pretty Woman", "Pretty_Woman", 463_000_000, 1990),
    ("Home Alone", "Home_Alone", 477_000_000, 1990),
    ("Home Alone 2: Lost in New York", "Home_Alone_2:_Lost_in_New_York", 359_000_000, 1992),
    ("Mrs. Doubtfire", "Mrs._Doubtfire", 441_000_000, 1993),
    ("The Mask", "The_Mask_(1994_film)", 352_000_000, 1994),
    ("Ace Ventura: Pet Detective", "Ace_Ventura:_Pet_Detective", 72_000_000, 1994),
    ("Dumb and Dumber", "Dumb_and_Dumber", 247_000_000, 1994),
    ("There's Something About Mary", "There's_Something_About_Mary", 370_000_000, 1998),
    ("Meet the Parents", "Meet_the_Parents", 330_000_000, 2000),
    ("The Hangover", "The_Hangover", 469_000_000, 2009),
    ("The Hangover Part II", "The_Hangover_Part_II", 587_000_000, 2011),
    ("Bridesmaids", "Bridesmaids_(2011_film)", 288_000_000, 2011),
    ("Superbad", "Superbad", 170_000_000, 2007),
    ("Knocked Up", "Knocked_Up", 219_000_000, 2007),
    ("Ted", "Ted_(film)", 549_000_000, 2012),
    ("Deadpool", "Deadpool_(film)", 783_000_000, 2016),
    ("Deadpool 2", "Deadpool_2", 786_000_000, 2018),
    ("Logan", "Logan_(film)", 619_000_000, 2017),
    ("X-Men: Days of Future Past", "X-Men:_Days_of_Future_Past", 748_000_000, 2014),
    ("The Wolverine", "The_Wolverine_(film)", 711_000_000, 2013),
    ("Venom", "Venom_(2018_film)", 856_000_000, 2018),
    ("Venom: Let There Be Carnage", "Venom:_Let_There_Be_Carnage", 507_000_000, 2021),
    ("Jumanji: Welcome to the Jungle", "Jumanji:_Welcome_to_the_Jungle", 962_000_000, 2017),
    ("Jumanji: The Next Level", "Jumanji:_The_Next_Level", 800_000_000, 2019),
    ("Kong: Skull Island", "Kong:_Skull_Island", 569_000_000, 2017),
    ("Godzilla vs. Kong", "Godzilla_vs._Kong", 470_000_000, 2021),
    ("Pacific Rim", "Pacific_Rim_(film)", 411_000_000, 2013),
    ("Transformers", "Transformers_(film)", 709_000_000, 2007),
    ("Transformers: Revenge of the Fallen", "Transformers:_Revenge_of_the_Fallen", 836_000_000, 2009),
    ("Bumblebee", "Bumblebee_(film)", 468_000_000, 2018),
    ("World War Z", "World_War_Z_(film)", 540_000_000, 2013),
    ("I Am Legend", "I_Am_Legend_(film)", 585_000_000, 2007),
    ("The Day After Tomorrow", "The_Day_After_Tomorrow", 552_000_000, 2004),
    ("2012", "2012_(film)", 791_000_000, 2009),
    ("Independence Day", "Independence_Day_(1996_film)", 817_000_000, 1996),
    ("Armageddon", "Armageddon_(1998_film)", 554_000_000, 1998),
    ("Twister", "Twister_(1996_film)", 494_000_000, 1996),
    ("Twisters", "Twisters_(film)", 372_000_000, 2024),
]


def build_films() -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for original, wiki, box_office, year in FILMS:
        key = slugify(f"{original}-{year}")
        wiki_key = wiki.lower()
        if key in seen or wiki_key in seen:
            continue
        seen.add(key)
        seen.add(wiki_key)
        display = pt_title(original, year)
        out.append(
            {
                "id": key,
                "title": display,
                "name": display,
                "originalTitle": original,
                "wikipediaTitle": wiki,
                "boxOffice": box_office,
                "releaseYear": year,
                "photo": f"{ASSET_PREFIX}/{key}.jpg",
                "photoSource": None,
                "photoOk": False,
            }
        )
        if len(out) >= TARGET_COUNT:
            break
    return out


def write_readme() -> None:
    README_PATH.write_text(
        """# Film assets

`films.json` — famous films pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `title` / `name` | Display title in **Brazilian Portuguese** (common theatrical name) |
| `originalTitle` | English original title (reference; ids stay based on this) |
| `boxOffice` | Approximate worldwide box office in USD |
| `releaseYear` | Year of theatrical release |
| `photo` | Local poster/thumb under `/assets/films/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Titles

Display names use the usual BR release title (e.g. *O Poderoso Chefão*, *Interestelar*).  
Stable photo ids keep the English slug (`the-godfather-1972.jpg`). Mapping lives in `scripts/film_pt_titles.py`.

## Honesty

Box-office figures are approximate (rounded, often cited worldwide totals) for gameplay — not audited financial data. PT titles are the common Brazilian market names, not a legal localization audit.

## Regenerate

```bash
python3 scripts/generate_films_dataset.py
python3 scripts/generate_films_dataset.py --sync-photos
python3 scripts/apply_film_pt_titles.py
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_films()
    print(f"Building {len(items)} films")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        label_key="title",
        placeholder_colors={
            "top": "#1a1a2e",
            "bottom": "#0f0f14",
            "accent": "#e94560",
            "text": "#f5f0e8",
        },
    )
    ok = sum(1 for f in enriched if f["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "title": "Brazilian Portuguese display title",
                "originalTitle": "English original title (id source)",
                "boxOffice": "Approximate worldwide box office USD",
                "releaseYear": "Theatrical release year",
                "photoOk": "True when a usable JPG poster exists",
            },
            "films": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} films; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "films")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()

