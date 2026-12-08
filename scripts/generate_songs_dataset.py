#!/usr/bin/env python3
"""Generate the songs catalog with streams, year, YouTube id, optional cover."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402
from songs_additions import EXTRA_SONGS  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "songs"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "songs.json"
README_PATH = OUT_DIR / "README.md"
YOUTUBE_CACHE_PATH = ROOT / "scripts" / "song_youtube_cache.json"
TARGET_COUNT = 2000
ASSET_PREFIX = "/assets/songs/photos"

# title, artist, wikipediaTitle (song or album page), releaseYear, spotifyStreams (approx), youtubeVideoId|None
SONGS: list[tuple[str, str, str, int, int, str | None]] = [
    ("Bohemian Rhapsody", "Queen", "Bohemian_Rhapsody", 1975, 2_400_000_000, "fJ9rUzIMcZQ"),
    ("Billie Jean", "Michael Jackson", "Billie_Jean", 1982, 1_800_000_000, "Zi_XLOBDo_Y"),
    ("Shape of You", "Ed Sheeran", "Shape_of_You", 2017, 3_800_000_000, "JGwWNGJdvx8"),
    ("Blinding Lights", "The Weeknd", "Blinding_Lights", 2019, 4_400_000_000, "4NRXx6U8ABQ"),
    ("Dance Monkey", "Tones and I", "Dance_Monkey", 2019, 3_000_000_000, "q0hyYWKXF0Q"),
    ("Someone You Loved", "Lewis Capaldi", "Someone_You_Loved", 2018, 3_200_000_000, "zABLecsR5UE"),
    ("Sunflower", "Post Malone & Swae Lee", "Sunflower_(Post_Malone_and_Swae_Lee_song)", 2018, 3_300_000_000, "ApXoWvfEYVU"),
    ("Starboy", "The Weeknd", "Starboy_(song)", 2016, 2_900_000_000, "34Na4j8AVgA"),
    ("One Dance", "Drake", "One_Dance", 2016, 3_100_000_000, "iAbnEUAneBI"),
    ("Closer", "The Chainsmokers", "Closer_(The_Chainsmokers_song)", 2016, 2_800_000_000, "PT2_F-1esPk"),
    ("Believer", "Imagine Dragons", "Believer_(Imagine_Dragons_song)", 2017, 2_700_000_000, "7wtfhZwyrcc"),
    ("Perfect", "Ed Sheeran", "Perfect_(Ed_Sheeran_song)", 2017, 3_100_000_000, "2Vv-BfVoq4g"),
    ("Despacito", "Luis Fonsi", "Despacito", 2017, 1_900_000_000, "kJQP7kiw5Fk"),
    ("Uptown Funk", "Mark Ronson ft. Bruno Mars", "Uptown_Funk", 2014, 2_200_000_000, "OPf0YbXqDm0"),
    ("Thinking Out Loud", "Ed Sheeran", "Thinking_Out_Loud", 2014, 2_500_000_000, "lp-EO5I60KA"),
    ("Happy", "Pharrell Williams", "Happy_(Pharrell_Williams_song)", 2013, 1_700_000_000, "ZbZSe6N_BXs"),
    ("Get Lucky", "Daft Punk", "Get_Lucky_(Daft_Punk_song)", 2013, 1_500_000_000, "5NV6Rdv1a3I"),
    ("Radioactive", "Imagine Dragons", "Radioactive_(Imagine_Dragons_song)", 2012, 2_000_000_000, "ktvTqknDobU"),
    ("Somebody That I Used to Know", "Gotye", "Somebody_That_I_Used_to_Know", 2011, 1_600_000_000, "8UVNT4wvIGY"),
    ("Rolling in the Deep", "Adele", "Rolling_in_the_Deep", 2010, 1_900_000_000, "rYEDA3JcQqw"),
    ("Someone Like You", "Adele", "Someone_Like_You_(Adele_song)", 2011, 2_100_000_000, "hLQl3WQQoQ0"),
    ("Hello", "Adele", "Hello_(Adele_song)", 2015, 2_000_000_000, "YQHsXMglC9A"),
    ("Easy on Me", "Adele", "Easy_on_Me", 2021, 1_800_000_000, "U3ASj1L6_sY"),
    ("Bad Guy", "Billie Eilish", "Bad_Guy_(Billie_Eilish_song)", 2019, 2_600_000_000, "DyDfgMOUjCI"),
    ("Levitating", "Dua Lipa", "Levitating_(song)", 2020, 2_500_000_000, "TUHcEI5zZ8k"),
    ("Don't Start Now", "Dua Lipa", "Don't_Start_Now", 2019, 2_400_000_000, "oygrmJFKYZY"),
    ("Watermelon Sugar", "Harry Styles", "Watermelon_Sugar", 2019, 2_300_000_000, "E07s5ZYygMg"),
    ("As It Was", "Harry Styles", "As_It_Was", 2022, 3_000_000_000, "H5v3kku4y6Q"),
    ("drivers license", "Olivia Rodrigo", "Drivers_License_(song)", 2021, 2_100_000_000, "ZmDzfNX1Du0"),
    ("good 4 u", "Olivia Rodrigo", "Good_4_U", 2021, 2_200_000_000, "gNi_6U5Pm_o"),
    ("Anti-Hero", "Taylor Swift", "Anti-Hero_(Taylor_Swift_song)", 2022, 2_400_000_000, "b1kbLwvqugk"),
    ("Shake It Off", "Taylor Swift", "Shake_It_Off", 2014, 1_800_000_000, "nfWlot6h_JM"),
    ("Blank Space", "Taylor Swift", "Blank_Space", 2014, 1_900_000_000, "e-ORhEE9VVg"),
    ("Love Story", "Taylor Swift", "Love_Story_(Taylor_Swift_song)", 2008, 1_500_000_000, "8xg3vE8Ie_E"),
    ("Cruel Summer", "Taylor Swift", "Cruel_Summer_(Taylor_Swift_song)", 2019, 2_300_000_000, "ic8j13piAhQ"),
    ("Flowers", "Miley Cyrus", "Flowers_(Miley_Cyrus_song)", 2023, 2_500_000_000, "G7KNmW9a75Y"),
    ("Stay", "The Kid Laroi & Justin Bieber", "Stay_(The_Kid_Laroi_and_Justin_Bieber_song)", 2021, 3_000_000_000, "kTJczUoc26U"),
    ("Peaches", "Justin Bieber", "Peaches_(Justin_Bieber_song)", 2021, 2_000_000_000, "tQ0yjYUFKzo"),
    ("Sorry", "Justin Bieber", "Sorry_(Justin_Bieber_song)", 2015, 2_100_000_000, "fRh_vgS2dFE"),
    ("Love Yourself", "Justin Bieber", "Love_Yourself", 2015, 2_000_000_000, "oyEuk8j8imI"),
    ("Baby", "Justin Bieber", "Baby_(Justin_Bieber_song)", 2010, 1_400_000_000, "kffacxfA7G4"),
    ("Roar", "Katy Perry", "Roar_(song)", 2013, 1_600_000_000, "CevxZvSJLk8"),
    ("Firework", "Katy Perry", "Firework_(song)", 2010, 1_500_000_000, "QGJuMBdaqIw"),
    ("Dark Horse", "Katy Perry", "Dark_Horse_(Katy_Perry_song)", 2013, 1_400_000_000, "0KSOMA3QBU0"),
    ("Call Me Maybe", "Carly Rae Jepsen", "Call_Me_Maybe", 2011, 1_300_000_000, "fWNaR-rxAic"),
    ("Gangnam Style", "Psy", "Gangnam_Style", 2012, 800_000_000, "9bZkp7q19f0"),
    ("See You Again", "Wiz Khalifa ft. Charlie Puth", "See_You_Again_(Wiz_Khalifa_song)", 2015, 1_900_000_000, "RgKAFK5djSk"),
    ("Counting Stars", "OneRepublic", "Counting_Stars", 2013, 2_000_000_000, "hT_nvWreIhg"),
    ("Demons", "Imagine Dragons", "Demons_(Imagine_Dragons_song)", 2012, 1_900_000_000, "mWRsgZuwf_8"),
    ("Thunder", "Imagine Dragons", "Thunder_(Imagine_Dragons_song)", 2017, 2_200_000_000, "fKopy74weus"),
    ("Sugar", "Maroon 5", "Sugar_(Maroon_5_song)", 2014, 1_800_000_000, "09R8_2nJtjg"),
    ("Moves Like Jagger", "Maroon 5", "Moves_Like_Jagger", 2011, 1_500_000_000, "iEPTlhBMF4A"),
    ("Payphone", "Maroon 5", "Payphone_(song)", 2012, 1_400_000_000, "KRaWyFfvM8A"),
    ("Viva La Vida", "Coldplay", "Viva_la_Vida", 2008, 1_900_000_000, "dvgZkm1xWPE"),
    ("Fix You", "Coldplay", "Fix_You", 2005, 1_400_000_000, "k4V3Mo61fJM"),
    ("Yellow", "Coldplay", "Yellow_(Coldplay_song)", 2000, 1_600_000_000, "yKNxeF4KMsY"),
    ("The Scientist", "Coldplay", "The_Scientist_(song)", 2002, 1_300_000_000, "RB-RcX5DS5A"),
    ("Adventure of a Lifetime", "Coldplay", "Adventure_of_a_Lifetime", 2015, 1_200_000_000, "QtXby3twqM0"),
    ("Hymn for the Weekend", "Coldplay", "Hymn_for_the_Weekend", 2015, 1_700_000_000, "YykjpeyL_U8"),
    ("Something Just Like This", "The Chainsmokers & Coldplay", "Something_Just_Like_This", 2017, 2_300_000_000, "FM7MFYoylVs"),
    ("Cheap Thrills", "Sia", "Cheap_Thrills_(song)", 2016, 1_900_000_000, "nYh-n7EOtMA"),
    ("Chandelier", "Sia", "Chandelier_(song)", 2014, 1_700_000_000, "2vjPBrBU-TM"),
    ("Elastic Heart", "Sia", "Elastic_Heart", 2013, 1_200_000_000, "KWZGAExj-es"),
    ("Stressed Out", "Twenty One Pilots", "Stressed_Out", 2015, 2_000_000_000, "pXRviuL6vMY"),
    ("Heathens", "Twenty One Pilots", "Heathens_(song)", 2016, 1_600_000_000, "Upr8d6k1Q7I"),
    ("Ride", "Twenty One Pilots", "Ride_(Twenty_One_Pilots_song)", 2015, 1_500_000_000, "Pw-0pbY9JeU"),
    ("Take Me to Church", "Hozier", "Take_Me_to_Church", 2013, 2_000_000_000, "PVjiKzfZpAc"),
    ("Ho Hey", "The Lumineers", "Ho_Hey", 2012, 1_400_000_000, "zvCBSWhosh8"),
    ("Riptide", "Vance Joy", "Riptide_(song)", 2013, 1_800_000_000, "u7K72X1aoH0"),
    ("Budapest", "George Ezra", "Budapest_(song)", 2013, 1_300_000_000, "VHg5mijVWSs"),
    ("Shotgun", "George Ezra", "Shotgun_(George_Ezra_song)", 2018, 1_500_000_000, "v_B3qkp8gAg"),
    ("Can't Stop the Feeling!", "Justin Timberlake", "Can't_Stop_the_Feeling!", 2016, 1_600_000_000, "ru0K8uYEZWw"),
    ("SexyBack", "Justin Timberlake", "SexyBack", 2006, 1_100_000_000, "3gOHvVP-4Pg"),
    ("Cry Me a River", "Justin Timberlake", "Cry_Me_a_River_(Justin_Timberlake_song)", 2002, 900_000_000, "DksSPZTZES0"),
    ("Umbrella", "Rihanna", "Umbrella_(song)", 2007, 1_500_000_000, "CvBfHwUxHIk"),
    ("Diamonds", "Rihanna", "Diamonds_(Rihanna_song)", 2012, 1_600_000_000, "lWA2pjMjpBs"),
    ("We Found Love", "Rihanna", "We_Found_Love", 2011, 1_400_000_000, "HBxt_v0WF6Y"),
    ("Only Girl (In the World)", "Rihanna", "Only_Girl_(In_the_World)", 2010, 1_200_000_000, "tuSdUQqY_0Y"),
    ("Work", "Rihanna", "Work_(Rihanna_song)", 2016, 1_300_000_000, "HL1UzIK-flA"),
    ("Single Ladies", "Beyoncé", "Single_Ladies_(Put_a_Ring_on_It)", 2008, 1_200_000_000, "4m1EFMoRFvY"),
    ("Crazy in Love", "Beyoncé", "Crazy_in_Love", 2003, 1_100_000_000, "ViwtNLUqkMY"),
    ("Halo", "Beyoncé", "Halo_(Beyoncé_song)", 2008, 1_400_000_000, "bnVUHWCynig"),
    ("Formation", "Beyoncé", "Formation_(song)", 2016, 700_000_000, "WDZJPJV__bQ"),
    ("Break My Soul", "Beyoncé", "Break_My_Soul", 2022, 900_000_000, "yjki-9EbqWc"),
    ("God's Plan", "Drake", "God's_Plan_(song)", 2018, 2_400_000_000, "xpVBvRWq6zY"),
    ("Hotline Bling", "Drake", "Hotline_Bling", 2015, 1_700_000_000, "uxpC-s5nYjY"),
    ("In My Feelings", "Drake", "In_My_Feelings", 2018, 1_500_000_000, "DRS_PpOrUZ4"),
    ("Nice for What", "Drake", "Nice_for_What", 2018, 1_300_000_000, "U9BwWKXjJvY"),
    ("Started From the Bottom", "Drake", "Started_from_the_Bottom", 2013, 1_000_000_000, "RubBzkZzpUA"),
    ("HUMBLE.", "Kendrick Lamar", "Humble_(song)", 2017, 2_000_000_000, "tvTRZJ-4EyI"),
    ("Alright", "Kendrick Lamar", "Alright_(Kendrick_Lamar_song)", 2015, 800_000_000, "Z-48u_uWMHY"),
    ("DNA.", "Kendrick Lamar", "DNA_(Kendrick_Lamar_song)", 2017, 1_100_000_000, "NLZRYQMLDNE"),
    ("Lose Yourself", "Eminem", "Lose_Yourself", 2002, 1_600_000_000, "_Yhyp-_hX2s"),
    ("The Real Slim Shady", "Eminem", "The_Real_Slim_Shady", 2000, 1_200_000_000, "eJO5HU_7_1w"),
    ("Without Me", "Eminem", "Without_Me_(Eminem_song)", 2002, 1_400_000_000, "YVkUvmDQ3d0"),
    ("Love the Way You Lie", "Eminem ft. Rihanna", "Love_the_Way_You_Lie", 2010, 1_500_000_000, "uelHwf8o7_U"),
    ("Rap God", "Eminem", "Rap_God", 2013, 1_000_000_000, "XbGs_qK2PQA"),
    ("Stronger", "Kanye West", "Stronger_(Kanye_West_song)", 2007, 1_300_000_000, "PsO6ZnUZI0g"),
    ("Gold Digger", "Kanye West", "Gold_Digger_(Kanye_West_song)", 2005, 1_100_000_000, "6vwNcNOTVzY"),
    ("Heartless", "Kanye West", "Heartless_(Kanye_West_song)", 2008, 1_000_000_000, "Co0tTeuUVhU"),
    ("Power", "Kanye West", "Power_(Kanye_West_song)", 2010, 800_000_000, "L53gjP-TtGE"),
    ("Runaway", "Kanye West", "Runaway_(Kanye_West_song)", 2010, 900_000_000, "Bm5iA4Zupek"),
    ("Old Town Road", "Lil Nas X", "Old_Town_Road", 2019, 2_000_000_000, "r7qovpFAGrQ"),
    ("Industry Baby", "Lil Nas X", "Industry_Baby", 2021, 1_800_000_000, "UTHLKHL_whs"),
    ("Montero (Call Me By Your Name)", "Lil Nas X", "Montero_(Call_Me_by_Your_Name)", 2021, 1_500_000_000, "6swmTBVI83k"),
    ("Sicko Mode", "Travis Scott", "Sicko_Mode", 2018, 2_100_000_000, "DWcJFNf70uE"),
    ("Goosebumps", "Travis Scott", "Goosebumps_(Travis_Scott_song)", 2016, 2_000_000_000, "Dst9gZkq1a8"),
    ("Butter", "BTS", "Butter_(song)", 2021, 1_400_000_000, "WMweEpGlu_U"),
    ("Dynamite", "BTS", "Dynamite_(BTS_song)", 2020, 1_700_000_000, "gdZLi9oWNZg"),
    ("Boy With Luv", "BTS", "Boy_with_Luv", 2019, 1_200_000_000, "XsX3ATc3FbA"),
    ("Gangsta's Paradise", "Coolio", "Gangsta's_Paradise", 1995, 1_300_000_000, "fPO76Jlnz6c"),
    ("Smells Like Teen Spirit", "Nirvana", "Smells_Like_Teen_Spirit", 1991, 1_700_000_000, "hTWKbfoikeg"),
    ("Come as You Are", "Nirvana", "Come_as_You_Are", 1991, 1_100_000_000, "vabnZ9-ex7o"),
    ("Lithium", "Nirvana", "Lithium_(Nirvana_song)", 1991, 700_000_000, "pkcJEvMzzQ0"),
    ("Wonderwall", "Oasis", "Wonderwall", 1995, 2_000_000_000, "bx1Bh8ZvH84"),
    ("Don't Look Back in Anger", "Oasis", "Don't_Look_Back_in_Anger", 1995, 900_000_000, "r8OipmKFDeM"),
    ("Creep", "Radiohead", "Creep_(Radiohead_song)", 1992, 1_500_000_000, "XFkzRNyygfk"),
    ("Karma Police", "Radiohead", "Karma_Police", 1997, 800_000_000, "1uYWYWPc9HU"),
    ("Mr. Brightside", "The Killers", "Mr._Brightside", 2003, 2_200_000_000, "gGdGFtwCNBE"),
    ("Somebody Told Me", "The Killers", "Somebody_Told_Me", 2004, 800_000_000, "Y5fPb8bXJbU"),
    ("Seven Nation Army", "The White Stripes", "Seven_Nation_Army", 2003, 1_600_000_000, "0J2QdDbelmY"),
    ("Take On Me", "a-ha", "Take_On_Me", 1984, 1_500_000_000, "djV11Xbc914"),
    ("Sweet Child o' Mine", "Guns N' Roses", "Sweet_Child_o'_Mine", 1987, 1_800_000_000, "1w7OgIMMRc4"),
    ("November Rain", "Guns N' Roses", "November_Rain", 1991, 1_200_000_000, "8SbUC-UaAxE"),
    ("Welcome to the Jungle", "Guns N' Roses", "Welcome_to_the_Jungle", 1987, 1_000_000_000, "o1tj2zJ2Wvg"),
    ("Hotel California", "Eagles", "Hotel_California", 1976, 1_700_000_000, "BciS5krYL80"),
    ("Stairway to Heaven", "Led Zeppelin", "Stairway_to_Heaven", 1971, 1_200_000_000, "iXQUuWj8-Ls"),
    ("Whole Lotta Love", "Led Zeppelin", "Whole_Lotta_Love", 1969, 800_000_000, "H0kMz8faIWc"),
    ("Imagine", "John Lennon", "Imagine_(John_Lennon_song)", 1971, 1_100_000_000, "YkgkThdzX-8"),
    ("Hey Jude", "The Beatles", "Hey_Jude", 1968, 900_000_000, "A_MjCqQoLLA"),
    ("Let It Be", "The Beatles", "Let_It_Be_(song)", 1970, 1_000_000_000, "QDYfEBY9NM4"),
    ("Yesterday", "The Beatles", "Yesterday_(song)", 1965, 800_000_000, "NCtzkaL2t_Y"),
    ("Come Together", "The Beatles", "Come_Together", 1969, 900_000_000, "45cYwDMibGo"),
    ("Here Comes the Sun", "The Beatles", "Here_Comes_the_Sun", 1969, 1_200_000_000, "KQetemT1sWc"),
    ("Like a Rolling Stone", "Bob Dylan", "Like_a_Rolling_Stone", 1965, 500_000_000, "aIXYCAcA8p0"),
    ("Blowin' in the Wind", "Bob Dylan", "Blowin'_in_the_Wind", 1963, 400_000_000, "vWwgrjjIMXA"),
    ("What's Going On", "Marvin Gaye", "What's_Going_On_(song)", 1971, 600_000_000, "H-kA3UtBnJU"),
    ("Superstition", "Stevie Wonder", "Superstition_(song)", 1972, 900_000_000, "0CFuCYNx-1g"),
    ("I Will Always Love You", "Whitney Houston", "I_Will_Always_Love_You", 1992, 1_200_000_000, "3JWTaaS7LdU"),
    ("I Wanna Dance with Somebody", "Whitney Houston", "I_Wanna_Dance_with_Somebody_(Who_Loves_Me)", 1987, 1_100_000_000, "eH3giaIzONA"),
    ("My Heart Will Go On", "Celine Dion", "My_Heart_Will_Go_On", 1997, 1_000_000_000, "3gK_2XdjOdY"),
    ("All I Want for Christmas Is You", "Mariah Carey", "All_I_Want_for_Christmas_Is_You", 1994, 1_800_000_000, "yXQViqx6GMY"),
    ("We Are the Champions", "Queen", "We_Are_the_Champions", 1977, 1_300_000_000, "04854XqcfCY"),
    ("Don't Stop Me Now", "Queen", "Don't_Stop_Me_Now", 1978, 1_800_000_000, "HgzGwKwLmgM"),
    ("Another One Bites the Dust", "Queen", "Another_One_Bites_the_Dust", 1980, 1_500_000_000, "rY0WxgSXdEE"),
    ("Under Pressure", "Queen & David Bowie", "Under_Pressure", 1981, 1_200_000_000, "a01EQAyQNZk"),
    ("Heroes", "David Bowie", "Heroes_(David_Bowie_song)", 1977, 700_000_000, "Tgcc5V9Hu3g"),
    ("Space Oddity", "David Bowie", "Space_Oddity", 1969, 800_000_000, "iYYRH4apXDo"),
    ("Let's Dance", "David Bowie", "Let's_Dance_(David_Bowie_song)", 1983, 600_000_000, "N4d7Wp9kKqo"),
    ("Thriller", "Michael Jackson", "Thriller_(song)", 1982, 1_000_000_000, "sOnqjkJTMaA"),
    ("Beat It", "Michael Jackson", "Beat_It", 1982, 1_100_000_000, "oRdxUFDoQe0"),
    ("Smooth Criminal", "Michael Jackson", "Smooth_Criminal", 1987, 1_000_000_000, "h_D3VFfhvs4"),
    ("Bad", "Michael Jackson", "Bad_(song)", 1987, 800_000_000, "dsUXAEzaC3Q"),
    ("Black or White", "Michael Jackson", "Black_or_White", 1991, 700_000_000, "F2AitTPI5U0"),
    ("Like a Prayer", "Madonna", "Like_a_Prayer_(song)", 1989, 700_000_000, "79fzeNac9-k"),
    ("Vogue", "Madonna", "Vogue_(Madonna_song)", 1990, 600_000_000, "GuJQT8jkn8U"),
    ("Material Girl", "Madonna", "Material_Girl", 1984, 500_000_000, "6p-lDYPR2P8"),
    ("Hung Up", "Madonna", "Hung_Up", 2005, 600_000_000, "EDwb9jOVRtU"),
    ("Toxic", "Britney Spears", "Toxic_(song)", 2003, 1_300_000_000, "LOZuxwVk7TU"),
    ("...Baby One More Time", "Britney Spears", "...Baby_One_More_Time_(song)", 1998, 1_100_000_000, "C-u5WLJ9Yk4"),
    ("Oops!... I Did It Again", "Britney Spears", "Oops!..._I_Did_It_Again_(song)", 2000, 900_000_000, "CduA0TULnow"),
    ("Genie in a Bottle", "Christina Aguilera", "Genie_in_a_Bottle", 1999, 700_000_000, "kIDWgqDBNXA"),
    ("Beautiful", "Christina Aguilera", "Beautiful_(Christina_Aguilera_song)", 2002, 800_000_000, "eAfyFTzZDMM"),
    ("Since U Been Gone", "Kelly Clarkson", "Since_U_Been_Gone", 2004, 800_000_000, "R7UrFYvl5-c"),
    ("Stronger (What Doesn't Kill You)", "Kelly Clarkson", "Stronger_(What_Doesn't_Kill_You)", 2011, 900_000_000, "Xn676-NlAgI"),
    ("Poker Face", "Lady Gaga", "Poker_Face_(Lady_Gaga_song)", 2008, 1_500_000_000, "bESGLojNYYY"),
    ("Bad Romance", "Lady Gaga", "Bad_Romance", 2009, 1_600_000_000, "qrO4YZeyl0I"),
    ("Born This Way", "Lady Gaga", "Born_This_Way_(song)", 2011, 900_000_000, "wV1FrqwZyKw"),
    ("Shallow", "Lady Gaga & Bradley Cooper", "Shallow_(Lady_Gaga_and_Bradley_Cooper_song)", 2018, 2_000_000_000, "bo_efYhYU2A"),
    ("Just Dance", "Lady Gaga", "Just_Dance_(song)", 2008, 1_200_000_000, "2Abk1HUE2g0"),
    ("Rolling in the Deep", "Adele", "Rolling_in_the_Deep", 2010, 1_900_000_000, "rYEDA3JcQqw"),
    ("Set Fire to the Rain", "Adele", "Set_Fire_to_the_Rain", 2011, 1_600_000_000, "Ri7-vnrJD3k"),
    ("Skyfall", "Adele", "Skyfall_(song)", 2012, 900_000_000, "DeumyOzKqgI"),
    ("Chasing Pavements", "Adele", "Chasing_Pavements", 2008, 700_000_000, "08DjMT-qR9g"),
    ("Stay With Me", "Sam Smith", "Stay_with_Me_(Sam_Smith_song)", 2014, 1_800_000_000, "pB-5XG-DbAA"),
    ("I'm Not the Only One", "Sam Smith", "I'm_Not_the_Only_One", 2014, 1_300_000_000, "nCkpzqqog4k"),
    ("Too Good at Goodbyes", "Sam Smith", "Too_Good_at_Goodbyes", 2017, 1_500_000_000, "J_ub7Etch2U"),
    ("Unholy", "Sam Smith & Kim Petras", "Unholy_(song)", 2022, 1_700_000_000, "Uq9gPaIzbe8"),
    ("Photograph", "Ed Sheeran", "Photograph_(Ed_Sheeran_song)", 2014, 2_200_000_000, "nscLF9pM4U0"),
    ("Castle on the Hill", "Ed Sheeran", "Castle_on_the_Hill", 2017, 1_500_000_000, "K0ibBPhiaG0"),
    ("Galway Girl", "Ed Sheeran", "Galway_Girl_(Ed_Sheeran_song)", 2017, 1_400_000_000, "87gWaABqGYs"),
    ("Bad Habits", "Ed Sheeran", "Bad_Habits_(Ed_Sheeran_song)", 2021, 1_900_000_000, "orJSJGHjBLI"),
    ("Shivers", "Ed Sheeran", "Shivers_(Ed_Sheeran_song)", 2021, 1_700_000_000, "Il0S8Ddzk6s"),
    ("Havana", "Camila Cabello", "Havana_(Camila_Cabello_song)", 2017, 2_100_000_000, "BQ0mxQXmLsk"),
    ("Señorita", "Shawn Mendes & Camila Cabello", "Señorita_(Shawn_Mendes_and_Camila_Cabello_song)", 2019, 2_400_000_000, "Pkh8UtuejGw"),
    ("Treat You Better", "Shawn Mendes", "Treat_You_Better", 2016, 1_700_000_000, "lY2yjAdbvdQ"),
    ("Stitches", "Shawn Mendes", "Stitches_(Shawn_Mendes_song)", 2015, 1_600_000_000, "VbfpW0pbvaU"),
    ("There's Nothing Holdin' Me Back", "Shawn Mendes", "There's_Nothing_Holdin'_Me_Back", 2017, 1_800_000_000, "dT2owtxkU8k"),
    ("7 Rings", "Ariana Grande", "7_Rings", 2019, 2_200_000_000, "QYh6mYIJG2Y"),
    ("thank u, next", "Ariana Grande", "Thank_U,_Next_(song)", 2018, 2_000_000_000, "gl1aHhXnN1k"),
    ("positions", "Ariana Grande", "Positions_(song)", 2020, 1_600_000_000, "tcYodQo0QjA"),
    ("Side to Side", "Ariana Grande", "Side_to_Side", 2016, 1_500_000_000, "SXiSVQZLje8"),
    ("Problem", "Ariana Grande", "Problem_(Ariana_Grande_song)", 2014, 1_300_000_000, "iGee6ykX8_I"),
    ("Wrecking Ball", "Miley Cyrus", "Wrecking_Ball_(Miley_Cyrus_song)", 2013, 1_200_000_000, "My2FRPA3Gf8"),
    ("Party in the U.S.A.", "Miley Cyrus", "Party_in_the_U.S.A.", 2009, 1_100_000_000, "M11SvDtPBhA"),
    ("We Can't Stop", "Miley Cyrus", "We_Can't_Stop", 2013, 900_000_000, "LrUvu1mlWco"),
    ("Can't Feel My Face", "The Weeknd", "Can't_Feel_My_Face", 2015, 1_700_000_000, "KEI4qSrkPAs"),
    ("The Hills", "The Weeknd", "The_Hills_(song)", 2015, 1_800_000_000, "yzTuBuRdAyA"),
    ("Save Your Tears", "The Weeknd", "Save_Your_Tears", 2020, 2_300_000_000, "XXYlFuWEuNI"),
    ("Die For You", "The Weeknd", "Die_for_You_(The_Weeknd_song)", 2016, 2_200_000_000, "4CK_6i8k0dE"),
    ("I Feel It Coming", "The Weeknd", "I_Feel_It_Coming", 2016, 1_600_000_000, "qFLhGq0060w"),
    ("Humble", "Kendrick Lamar", "Humble_(song)", 2017, 2_000_000_000, "tvTRZJ-4EyI"),
    ("Circles", "Post Malone", "Circles_(Post_Malone_song)", 2019, 2_400_000_000, "wXhTHyIgQ_U"),
    ("rockstar", "Post Malone", "Rockstar_(Post_Malone_song)", 2017, 2_300_000_000, "UceaB4D0jpo"),
    ("Congratulations", "Post Malone", "Congratulations_(Post_Malone_song)", 2016, 1_700_000_000, "SC4xMk98Pdc"),
    ("Wow.", "Post Malone", "Wow_(Post_Malone_song)", 2018, 1_500_000_000, "pFd28ssaqgw"),
    ("Better Now", "Post Malone", "Better_Now_(Post_Malone_song)", 2018, 1_800_000_000, "UYwF-jdcVjY"),
    ("Lucid Dreams", "Juice WRLD", "Lucid_Dreams_(Juice_Wrld_song)", 2018, 2_300_000_000, "mzB1VGEGcSU"),
    ("All Girls Are the Same", "Juice WRLD", "All_Girls_Are_the_Same", 2018, 1_400_000_000, "h3YRBZ8e7xQ"),
    ("Rockstar", "Nicki Minaj", "Rockstar_(Prima_vera_song)", 2011, 800_000_000, None),
    ("Anaconda", "Nicki Minaj", "Anaconda_(Nicki_Minaj_song)", 2014, 900_000_000, "LDZX4ooRsWs"),
    ("Super Bass", "Nicki Minaj", "Super_Bass", 2011, 1_000_000_000, "4JipHEz53sU"),
    ("Starships", "Nicki Minaj", "Starships_(song)", 2012, 900_000_000, "nQJAR6KxkUM"),
    ("WAP", "Cardi B", "WAP_(song)", 2020, 1_200_000_000, "hsm4jYKX9Ik"),
    ("Bodak Yellow", "Cardi B", "Bodak_Yellow", 2017, 1_000_000_000, "PEGmc4SuZZk"),
    ("I Like It", "Cardi B", "I_Like_It_(Cardi_B,_Bad_Bunny_and_J_Balvin_song)", 2018, 1_300_000_000, "XATB5qQ4_d0"),
    ("Mi Gente", "J Balvin & Willy William", "Mi_Gente_(J_Balvin_and_Willy_William_song)", 2017, 1_400_000_000, "wnWXeWzCSew"),
    ("Taki Taki", "DJ Snake", "Taki_Taki", 2018, 1_300_000_000, "ixkoVwKQaJg"),
    ("Con Calma", "Daddy Yankee", "Con_Calma", 2019, 1_500_000_000, "yjp6O2fY8WE"),
    ("Gasolina", "Daddy Yankee", "Gasolina", 2004, 900_000_000, "CCF1_jIZzgY"),
    ("Dákiti", "Bad Bunny & Jhay Cortez", "Dákiti", 2020, 1_800_000_000, "TmKh7l-xyz8"),
    ("Tití Me Preguntó", "Bad Bunny", "Tití_Me_Preguntó", 2022, 1_600_000_000, "Cr8K88UcO0c"),
    ("Moscow Mule", "Bad Bunny", "Moscow_Mule_(song)", 2022, 1_400_000_000, "p38WgakuYDo"),
    ("Yonaguni", "Bad Bunny", "Yonaguni_(song)", 2021, 1_500_000_000, "tyqwPm47jJg"),
    ("La Canción", "J Balvin & Bad Bunny", "La_Canción", 2019, 1_200_000_000, "Tout_N2xY8u0"),
    ("Vai Malandra", "Anitta", "Vai_Malandra", 2017, 400_000_000, "iFJh9yc2yyY"),
    ("Envolver", "Anitta", "Envolver", 2021, 800_000_000, "hEVYiyq5OQY"),
    ("Show das Poderosas", "Anitta", "Show_das_Poderosas", 2013, 300_000_000, "5X89wCq3E5w"),
    ("Ai Se Eu Te Pego", "Michel Teló", "Ai_Se_Eu_Te_Pego", 2011, 500_000_000, "hcm55lU9knw"),
    ("Macarena", "Los del Río", "Macarena", 1993, 600_000_000, "zZasH6qkn8M"),
    ("La Bamba", "Ritchie Valens", "La_Bamba_(song)", 1958, 400_000_000, "POssB5qDp3E"),
    ("Livin' la Vida Loca", "Ricky Martin", "Livin'_la_Vida_Loca", 1999, 700_000_000, "p47fZVAqXf8"),
    ("Hips Don't Lie", "Shakira", "Hips_Don't_Lie", 2005, 1_300_000_000, "DUT5rEU6pqM"),
    ("Waka Waka", "Shakira", "Waka_Waka_(This_Time_for_Africa)", 2010, 1_200_000_000, "pRpeEdMmmQ0"),
    ("Whenever, Wherever", "Shakira", "Whenever,_Wherever", 2001, 800_000_000, "weRHyjj34ZE"),
    ("La Tortura", "Shakira", "La_Tortura", 2005, 600_000_000, "Dsp_8Lm1eSk"),
    ("Smooth", "Santana ft. Rob Thomas", "Smooth_(Santana_song)", 1999, 900_000_000, "6Whgn_iE5uc"),
    ("Black Hole Sun", "Soundgarden", "Black_Hole_Sun", 1994, 700_000_000, "3mbBbFH9fAg"),
    ("Enter Sandman", "Metallica", "Enter_Sandman", 1991, 1_100_000_000, "CD-E-LDc384"),
    ("Nothing Else Matters", "Metallica", "Nothing_Else_Matters", 1991, 1_200_000_000, "tAGnKpE4NCI"),
    ("Master of Puppets", "Metallica", "Master_of_Puppets", 1986, 700_000_000, "xnKhsT0lMC0"),
    ("Back in Black", "AC/DC", "Back_in_Black_(song)", 1980, 1_400_000_000, "pAgnJDJN4VA"),
    ("Highway to Hell", "AC/DC", "Highway_to_Hell_(song)", 1979, 1_200_000_000, "l482T0yNkeo"),
    ("Thunderstruck", "AC/DC", "Thunderstruck_(song)", 1990, 1_300_000_000, "v2AC41dglnM"),
    ("You Shook Me All Night Long", "AC/DC", "You_Shook_Me_All_Night_Long", 1980, 1_000_000_000, "Lo2qQGl0x0Q"),
    ("Sweet Home Alabama", "Lynyrd Skynyrd", "Sweet_Home_Alabama", 1974, 1_100_000_000, "ye5BuYf8q4o"),
    ("Free Bird", "Lynyrd Skynyrd", "Free_Bird", 1973, 700_000_000, "Q_kcsZiCdj0"),
    ("Born to Run", "Bruce Springsteen", "Born_to_Run_(song)", 1975, 600_000_000, "f3t9SfrpKnY"),
    ("Dancing in the Dark", "Bruce Springsteen", "Dancing_in_the_Dark_(Bruce_Springsteen_song)", 1984, 700_000_000, "129kuDCQtHs"),
    ("Piano Man", "Billy Joel", "Piano_Man_(song)", 1973, 900_000_000, "gxEPV4kolz0"),
    ("Uptown Girl", "Billy Joel", "Uptown_Girl", 1983, 700_000_000, "hCuMWrfXG4E"),
    ("Every Breath You Take", "The Police", "Every_Breath_You_Take", 1983, 1_500_000_000, "OMOGaugKpzs"),
    ("Roxanne", "The Police", "Roxanne_(song)", 1978, 800_000_000, "3T1c7GkzRQQ"),
    ("Message in a Bottle", "The Police", "Message_in_a_Bottle_(The_Police_song)", 1979, 600_000_000, "MbXWrmQW-OE"),
    ("With or Without You", "U2", "With_or_Without_You", 1987, 1_200_000_000, "XmSdTa9kaiQ"),
    ("One", "U2", "One_(U2_song)", 1991, 900_000_000, "ftjEcrrf7r0"),
    ("Beautiful Day", "U2", "Beautiful_Day", 2000, 700_000_000, "co6WMzDOh1o"),
    ("Where the Streets Have No Name", "U2", "Where_the_Streets_Have_No_Name", 1987, 600_000_000, "GzZWSgbBagA0"),
    ("Africa", "Toto", "Africa_(Toto_song)", 1982, 1_600_000_000, "FTQbiNvZqaY"),
    ("Hold the Line", "Toto", "Hold_the_Line", 1978, 700_000_000, "uhtzikLjIQY"),
    ("Don't Stop Believin'", "Journey", "Don't_Stop_Believin'", 1981, 1_800_000_000, "1k8craEnXno"),
    ("Any Way You Want It", "Journey", "Any_Way_You_Want_It", 1980, 600_000_000, "QlM0B9nZq1k"),
    ("Eye of the Tiger", "Survivor", "Eye_of_the_Tiger", 1982, 1_200_000_000, "btPJPFnesV4"),
    ("Final Countdown", "Europe", "The_Final_Countdown_(song)", 1986, 1_000_000_000, "9jK-NcRmVcw"),
    ("Jump", "Van Halen", "Jump_(Van_Halen_song)", 1983, 900_000_000, "SwYN7mTi6HM"),
    ("Sweet Dreams", "Eurythmics", "Sweet_Dreams_(Are_Made_of_This)", 1983, 1_100_000_000, "qeMFqkcPYcg"),
    ("Girls Just Want to Have Fun", "Cyndi Lauper", "Girls_Just_Want_to_Have_Fun", 1983, 900_000_000, "PIb6ABb4S80"),
    ("Time After Time", "Cyndi Lauper", "Time_After_Time_(Cyndi_Lauper_song)", 1983, 800_000_000, "VdQY7BusJNU"),
    ("Total Eclipse of the Heart", "Bonnie Tyler", "Total_Eclipse_of_the_Heart", 1983, 800_000_000, "lcOxhH8N3Bo"),
    ("I Want to Know What Love Is", "Foreigner", "I_Want_to_Know_What_Love_Is", 1984, 900_000_000, "rKFx0sCEWyY"),
    ("Careless Whisper", "George Michael", "Careless_Whisper", 1984, 1_400_000_000, "izGwDsrQ1eQ"),
    ("Faith", "George Michael", "Faith_(George_Michael_song)", 1987, 700_000_000, "6Cs3Pvmmv0E"),
    ("Wake Me Up Before You Go-Go", "Wham!", "Wake_Me_Up_Before_You_Go-Go", 1984, 1_000_000_000, "pIgZ7gMze7A"),
    ("Last Christmas", "Wham!", "Last_Christmas", 1984, 1_300_000_000, "E8gmARGvPlI"),
    ("Take My Breath Away", "Berlin", "Take_My_Breath_Away", 1986, 800_000_000, "z1XRhU_D4pY"),
    ("Never Gonna Give You Up", "Rick Astley", "Never_Gonna_Give_You_Up", 1987, 1_500_000_000, "dQw4w9WgXcQ"),
    ("Funky Town", "Lipps Inc.", "Funkytown", 1980, 500_000_000, "Wz5nVkT8zq4"),
    ("Stayin' Alive", "Bee Gees", "Stayin'_Alive", 1977, 1_200_000_000, "fNFzfwLM72c"),
    ("How Deep Is Your Love", "Bee Gees", "How_Deep_Is_Your_Love_(Bee_Gees_song)", 1977, 900_000_000, "XpqqjU7u5Yc"),
    ("Night Fever", "Bee Gees", "Night_Fever", 1977, 600_000_000, "B0o3WZ-5TzI"),
    ("Dancing Queen", "ABBA", "Dancing_Queen", 1976, 1_500_000_000, "xFrGuyw1V8s"),
    ("Mamma Mia", "ABBA", "Mamma_Mia_(song)", 1975, 1_000_000_000, "unfzfe8f9NI"),
    ("Gimme! Gimme! Gimme!", "ABBA", "Gimme!_Gimme!_Gimme!_(A_Man_After_Midnight)", 1979, 900_000_000, "XEjLoHdbVeE"),
    ("The Winner Takes It All", "ABBA", "The_Winner_Takes_It_All", 1980, 800_000_000, "92cwKJUJwRA"),
    ("Waterloo", "ABBA", "Waterloo_(ABBA_song)", 1974, 700_000_000, "Sj_9CiNkkn4"),
    ("September", "Earth, Wind & Fire", "September_(Earth,_Wind_&_Fire_song)", 1978, 1_300_000_000, "Gs069dndIYk"),
    ("Let's Groove", "Earth, Wind & Fire", "Let's_Groove", 1981, 700_000_000, "LrlecYQuGRc"),
    ("Le Freak", "Chic", "Le_Freak", 1978, 600_000_000, "NnaEJ4hQYpA"),
    ("Good Times", "Chic", "Good_Times_(Chic_song)", 1979, 500_000_000, "Yd4m1Y0s8fA"),
    ("I Will Survive", "Gloria Gaynor", "I_Will_Survive", 1978, 900_000_000, "ARt9HV9O0n0"),
    ("Y.M.C.A.", "Village People", "Y.M.C.A._(song)", 1978, 800_000_000, "CS9OO0S5w2k"),
    ("Born This Way", "Lady Gaga", "Born_This_Way_(song)", 2011, 900_000_000, "wV1FrqwZyKw"),
    ("Titanium", "David Guetta ft. Sia", "Titanium_(song)", 2011, 1_600_000_000, "JRfuAukYTKg"),
    ("Wake Me Up", "Avicii", "Wake_Me_Up_(Avicii_song)", 2013, 2_100_000_000, "IcrbM1l_BoI"),
    ("Levels", "Avicii", "Levels_(Avicii_song)", 2011, 1_200_000_000, "_ovdm2yX4MA"),
    ("The Nights", "Avicii", "The_Nights", 2014, 1_500_000_000, "UtF6Jej8yb4"),
    ("Waiting for Love", "Avicii", "Waiting_for_Love_(Avicii_song)", 2015, 1_300_000_000, "cHHLHGNpCSA"),
    ("Faded", "Alan Walker", "Faded_(Alan_Walker_song)", 2015, 1_900_000_000, "60ItHLz5WEA"),
    ("Alone", "Alan Walker", "Alone_(Alan_Walker_song)", 2016, 1_200_000_000, "1-xGerv5FOk"),
    ("Lean On", "Major Lazer & DJ Snake", "Lean_On", 2015, 1_700_000_000, "YqeW9_5kHTA"),
    ("Cold Water", "Major Lazer", "Cold_Water_(song)", 2016, 1_400_000_000, "n4RjJKxsaXA"),
    ("This Is What You Came For", "Calvin Harris", "This_Is_What_You_Came_For", 2016, 1_600_000_000, "kHudPNsPP1Q"),
    ("Summer", "Calvin Harris", "Summer_(Calvin_Harris_song)", 2014, 1_500_000_000, "ebXbLfLACGM"),
    ("Feel So Close", "Calvin Harris", "Feel_So_Close", 2011, 1_200_000_000, "dGghkjpNCQ8"),
    ("We Found Love", "Rihanna", "We_Found_Love", 2011, 1_400_000_000, "HBxt_v0WF6Y"),
    ("Animals", "Martin Garrix", "Animals_(Martin_Garrix_song)", 2013, 1_100_000_000, "gCYcHz2k5x0"),
    ("Scared to Be Lonely", "Martin Garrix & Dua Lipa", "Scared_to_Be_Lonely", 2017, 1_300_000_000, "ePSfxrcW2QY"),
    ("In the End", "Linkin Park", "In_the_End", 2000, 1_800_000_000, "eVTXPUF4Oz4"),
    ("Numb", "Linkin Park", "Numb_(Linkin_Park_song)", 2003, 1_500_000_000, "kXYiU_JCYtU"),
    ("Crawling", "Linkin Park", "Crawling_(song)", 2000, 900_000_000, "Gd9OhYroLN0"),
    ("What I've Done", "Linkin Park", "What_I've_Done", 2007, 1_100_000_000, "8sgycukafqQ"),
    ("Boulevard of Broken Dreams", "Green Day", "Boulevard_of_Broken_Dreams_(Green_Day_song)", 2004, 1_400_000_000, "Soa3gO7tL-c"),
    ("American Idiot", "Green Day", "American_Idiot_(song)", 2004, 900_000_000, "Ee_uujKtARc"),
    ("Basket Case", "Green Day", "Basket_Case_(song)", 1994, 1_000_000_000, "NUTGr5t3MoY"),
    ("Holiday", "Green Day", "Holiday_(Green_Day_song)", 2004, 700_000_000, "A1OqtIqzScI"),
    ("Californication", "Red Hot Chili Peppers", "Californication_(song)", 1999, 1_300_000_000, "YlUKcNNmywk"),
    ("Under the Bridge", "Red Hot Chili Peppers", "Under_the_Bridge", 1991, 1_200_000_000, "GLvohMTlTO8"),
    ("Otherside", "Red Hot Chili Peppers", "Otherside", 1999, 1_000_000_000, "rn_YodiJO6k"),
    ("Snow (Hey Oh)", "Red Hot Chili Peppers", "Snow_(Hey_Oh)", 2006, 1_100_000_000, "yuFI5KSPAt4"),
    ("Zombie", "The Cranberries", "Zombie_(The_Cranberries_song)", 1994, 1_400_000_000, "6Ejga4kJUts"),
    ("Linger", "The Cranberries", "Linger_(song)", 1993, 800_000_000, "G6Kspj3O0wk"),
    ("Bitter Sweet Symphony", "The Verve", "Bitter_Sweet_Symphony", 1997, 1_100_000_000, "1lyu1KKwC74"),
    ("Wonderful Tonight", "Eric Clapton", "Wonderful_Tonight", 1977, 700_000_000, "0cVV9dYWnFw"),
    ("Tears in Heaven", "Eric Clapton", "Tears_in_Heaven", 1992, 800_000_000, "JxPj3GAYYZ0"),
    ("Layla", "Derek and the Dominos", "Layla", 1970, 700_000_000, "TngViNw2pPQ"),
    ("Purple Rain", "Prince", "Purple_Rain_(song)", 1984, 900_000_000, "TvnYmWpD_T8"),
    ("Kiss", "Prince", "Kiss_(Prince_song)", 1986, 700_000_000, "H9tEvfUsDSs"),
    ("When Doves Cry", "Prince", "When_Doves_Cry", 1984, 600_000_000, "UGJT8n_0jY0"),
    ("Billie Jean", "Michael Jackson", "Billie_Jean", 1982, 1_800_000_000, "Zi_XLOBDo_Y"),
    ("Fast Car", "Tracy Chapman", "Fast_Car", 1988, 1_000_000_000, "AiohkYjWQSY"),
    ("Hallelujah", "Jeff Buckley", "Hallelujah_(Leonard_Cohen_song)", 1994, 900_000_000, "y8W_7A-dSDI"),
    ("No Woman, No Cry", "Bob Marley", "No_Woman,_No_Cry", 1974, 900_000_000, "IT8TlhEk8_g"),
    ("Three Little Birds", "Bob Marley", "Three_Little_Birds", 1977, 1_000_000_000, "zaGUr6wzyT8"),
    ("One Love", "Bob Marley", "One_Love_(Bob_Marley_and_the_Wailers_song)", 1977, 800_000_000, "vdB-8eLEW8g"),
    ("Redemption Song", "Bob Marley", "Redemption_Song", 1980, 600_000_000, "Cv6tuzHUuuk"),
    ("Is This Love", "Bob Marley", "Is_This_Love_(Bob_Marley_and_the_Wailers_song)", 1978, 700_000_000, "CHekNnySAfM"),
    ("Killing Me Softly", "Fugees", "Killing_Me_Softly_with_His_Song", 1996, 900_000_000, "o-0FEkeU1YI"),
    ("Ready or Not", "Fugees", "Ready_or_Not_(Fugees_song)", 1996, 600_000_000, "QZXc39hT8t4"),
    ("No Diggity", "Blackstreet", "No_Diggity", 1996, 1_000_000_000, "3CICZBT2h_0"),
    ("Waterfalls", "TLC", "Waterfalls_(TLC_song)", 1994, 800_000_000, "8WEtxJ4-sh4"),
    ("No Scrubs", "TLC", "No_Scrubs", 1999, 900_000_000, "FrLequ6dUdM"),
    ("Say My Name", "Destiny's Child", "Say_My_Name", 1999, 900_000_000, "s34zGXgtHDM"),
    ("Survivor", "Destiny's Child", "Survivor_(Destiny's_Child_song)", 2001, 700_000_000, "Wmc8bQoIm8U"),
    ("Independent Women", "Destiny's Child", "Independent_Women", 2000, 600_000_000, "0lPQZni7I18"),
    ("I Want It That Way", "Backstreet Boys", "I_Want_It_That_Way", 1999, 1_300_000_000, "4fndeDfaWCg"),
    ("Everybody (Backstreet's Back)", "Backstreet Boys", "Everybody_(Backstreet's_Back)", 1997, 800_000_000, "6M6samPEMpM"),
    ("Bye Bye Bye", "NSYNC", "Bye_Bye_Bye", 2000, 900_000_000, "Eo-KmOd3i7s"),
    ("It's Gonna Be Me", "NSYNC", "It's_Gonna_Be_Me", 2000, 700_000_000, "GQMlWwIXg3M"),
    ("Wannabe", "Spice Girls", "Wannabe", 1996, 1_100_000_000, "gJLIiF15qjQ"),
    ("Spice Up Your Life", "Spice Girls", "Spice_Up_Your_Life", 1997, 500_000_000, "9wMOq0pE8Q0"),
    ("MMMBop", "Hanson", "MMMBop", 1997, 500_000_000, "NHozn0YXAeE"),
    ("Torn", "Natalie Imbruglia", "Torn_(Ednaswap_song)", 1997, 900_000_000, "VV1XWJN3nUw"),
    ("Iris", "Goo Goo Dolls", "Iris_(song)", 1998, 1_400_000_000, "NdYWswZ08w0"),
    ("I Don't Want to Miss a Thing", "Aerosmith", "I_Don't_Want_to_Miss_a_Thing", 1998, 1_100_000_000, "JkK8g6FMEXE"),
    ("Crazy", "Aerosmith", "Crazy_(Aerosmith_song)", 1993, 800_000_000, "zSmOvYzSeQI"),
    ("Dream On", "Aerosmith", "Dream_On_(Aerosmith_song)", 1973, 900_000_000, "90WtugW-nHc"),
    ("My Own Worst Enemy", "Lit", "My_Own_Worst_Enemy", 1999, 700_000_000, "90A-e2sD8wA"),
    ("All the Small Things", "Blink-182", "All_the_Small_Things", 1999, 1_100_000_000, "9Ht5RZhmPlg"),
    ("What's My Age Again?", "Blink-182", "What's_My_Age_Again%3F", 1999, 900_000_000, "K7aYNd9-_qE"),
    ("I Miss You", "Blink-182", "I_Miss_You_(Blink-182_song)", 2003, 1_000_000_000, "sT0g16_LVbs"),
    ("The Middle", "Jimmy Eat World", "The_Middle_(Jimmy_Eat_World_song)", 2001, 900_000_000, "oKsxPW6i3pM"),
    ("How You Remind Me", "Nickelback", "How_You_Remind_Me", 2001, 1_000_000_000, "1cQh1ccqu8M"),
    ("Photograph", "Nickelback", "Photograph_(Nickelback_song)", 2005, 800_000_000, "BB0DU4DoP7A"),
    ("Kryptonite", "3 Doors Down", "Kryptonite_(3_Doors_Down_song)", 2000, 900_000_000, "xX1YBnY5sSM"),
    ("Here Without You", "3 Doors Down", "Here_Without_You", 2002, 800_000_000, "ebX1iAkWqzY"),
    ("Bring Me to Life", "Evanescence", "Bring_Me_to_Life", 2003, 1_200_000_000, "3YxaaGgTQYM"),
    ("My Immortal", "Evanescence", "My_Immortal", 2003, 900_000_000, "5anLPw0Efmo"),
    ("Numb / Encore", "Jay-Z & Linkin Park", "Numb/Encore", 2004, 1_000_000_000, "D4hAVemuQXY"),
    ("99 Problems", "Jay-Z", "99_Problems", 2003, 800_000_000, "W44i8c3FdXY"),
    ("Empire State of Mind", "Jay-Z & Alicia Keys", "Empire_State_of_Mind", 2009, 1_300_000_000, "RJFsg9n6_xE"),
    ("If I Ain't Got You", "Alicia Keys", "If_I_Ain't_Got_You", 2003, 1_100_000_000, "Ju8Hr50Ckwk"),
    ("Fallin'", "Alicia Keys", "Fallin'_(Alicia_Keys_song)", 2001, 900_000_000, "Urdlvw0SSEc"),
    ("No One", "Alicia Keys", "No_One_(Alicia_Keys_song)", 2007, 1_000_000_000, "rywUS-ohqeE"),
    ("Rehab", "Amy Winehouse", "Rehab_(Amy_Winehouse_song)", 2006, 900_000_000, "KUmZp8pR1uc"),
    ("Back to Black", "Amy Winehouse", "Back_to_Black_(song)", 2006, 1_000_000_000, "TJAfLE39ZZ8"),
    ("Valerie", "Amy Winehouse", "Valerie_(Zutons_song)", 2007, 1_100_000_000, "3ABc8n3o0lA"),
    ("Crazy", "Gnarls Barkley", "Crazy_(Gnarls_Barkley_song)", 2006, 1_000_000_000, "zL0yQHeiqUA"),
    ("Hey There Delilah", "Plain White T's", "Hey_There_Delilah", 2006, 1_200_000_000, "h_m-Bqx8xY4"),
    ("Use Somebody", "Kings of Leon", "Use_Somebody", 2008, 1_100_000_000, "gnhXHvRoUd0"),
    ("Sex on Fire", "Kings of Leon", "Sex_on_Fire", 2008, 1_200_000_000, "Uqt7PIcPsGU"),
    ("Pumped Up Kicks", "Foster the People", "Pumped_Up_Kicks", 2010, 1_600_000_000, "SDTZ7iX4vTQ"),
    ("Sail", "AWOLNATION", "Sail_(song)", 2010, 1_000_000_000, "s88r_q7oufE"),
    ("Royals", "Lorde", "Royals_(song)", 2013, 1_500_000_000, "nlcIKh6sBtc"),
    ("Team", "Lorde", "Team_(Lorde_song)", 2013, 900_000_000, "fZIzXXMbAI0"),
    ("Green Light", "Lorde", "Green_Light_(Lorde_song)", 2017, 800_000_000, "dmkmsuHzJ2I"),
    ("Chandelier", "Sia", "Chandelier_(song)", 2014, 1_700_000_000, "2vjPBrBU-TM"),
    ("The Greatest", "Sia", "The_Greatest_(Sia_song)", 2016, 1_000_000_000, "GKSRyLdjsPA"),
    ("Cheap Thrills", "Sia", "Cheap_Thrills_(song)", 2016, 1_900_000_000, "nYh-n7EOtMA"),
    ("Stay", "Rihanna", "Stay_(Rihanna_song)", 2012, 1_500_000_000, "JF8BRvqGCNs"),
    ("Love on the Brain", "Rihanna", "Love_on_the_Brain", 2016, 1_200_000_000, "QmpWqN4sI8A"),
    ("Needed Me", "Rihanna", "Needed_Me", 2016, 1_100_000_000, "wXH0GnFxLqc"),
]


def load_youtube_cache() -> dict[str, str]:
    if not YOUTUBE_CACHE_PATH.exists():
        return {}
    loaded = json.loads(YOUTUBE_CACHE_PATH.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        return {}
    return {str(key): str(value) for key, value in loaded.items() if isinstance(value, str) and value}


def song_rows() -> list[tuple[str, str, str, int, int, str | None, list[tuple[str, str]]]]:
    rows: list[tuple[str, str, str, int, int, str | None, list[tuple[str, str]]]] = []
    for title, artist, wiki, year, streams, yt in SONGS:
        rows.append((title, artist, wiki, year, streams, yt, []))
    cache = load_youtube_cache()
    for title, artist, year, streams, wiki, artist_wiki, pt_wiki in EXTRA_SONGS:
        fallbacks: list[tuple[str, str]] = []
        if pt_wiki:
            fallbacks.append(("pt", pt_wiki))
        if artist_wiki:
            fallbacks.append(("en", artist_wiki))
        key = slugify(f"{title}-{artist}")
        rows.append((title, artist, wiki, year, streams, cache.get(key), fallbacks))
    return rows


def build_songs() -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for title, artist, wiki, year, streams, yt, fallbacks in song_rows():
        key = slugify(f"{title}-{artist}")
        if key in seen:
            continue
        seen.add(key)
        item = {
            "id": key,
            "title": title,
            "name": title,
            "artist": artist,
            "wikipediaTitle": wiki,
            "releaseYear": year,
            "spotifyStreams": streams,
            "youtubeVideoId": yt,
            "photo": f"{ASSET_PREFIX}/{key}.jpg",
            "photoSource": None,
            "photoOk": False,
        }
        if fallbacks:
            item["wikiFallbacks"] = fallbacks
        out.append(item)
        if len(out) >= TARGET_COUNT:
            break
    return out


def write_readme() -> None:
    README_PATH.write_text(
        """# Song assets

`songs.json` — famous songs pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `title` / `name` | Song title |
| `artist` | Primary artist credit |
| `releaseYear` | Approximate release year |
| `spotifyStreams` | Approximate stream/download-style popularity count (gameplay) |
| `youtubeVideoId` | Official/popular YouTube video id for embed; may be `null` |
| `photo` | Optional cover thumb under `/assets/songs/photos/` |
| `photoOk` | `true` when a real JPG cover exists |

## Honesty

Stream counts and years are approximate for ranking gameplay. YouTube IDs prefer well-known official/popular uploads; missing ids are `null` and those tracks are excluded from draws that require a player.

## Regenerate

```bash
python3 scripts/generate_songs_dataset.py
python3 scripts/generate_songs_dataset.py --sync-photos
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_songs()
    existing: list[dict] = []
    if META_PATH.exists() and "--refresh" not in sys.argv:
        payload = json.loads(META_PATH.read_text(encoding="utf-8"))
        songs = payload.get("songs", [])
        if isinstance(songs, list):
            existing = [song for song in songs if isinstance(song, dict) and isinstance(song.get("id"), str)]
    existing_ids = {song["id"] for song in existing}
    fresh = [item for item in items if item["id"] not in existing_ids]
    print(f"Building {len(existing) + len(fresh)} songs; reusing {len(existing)}; fetching {len(fresh)}")
    enriched_fresh = enrich_photos(
        fresh,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        label_key="title",
        placeholder_colors={
            "top": "#0d0221",
            "bottom": "#1a0533",
            "accent": "#ff2e63",
            "text": "#eaeaea",
        },
    )
    for song in enriched_fresh:
        song.pop("wikiFallbacks", None)
        song["mediaOk"] = bool(song.get("youtubeVideoId")) and song["photoOk"]
    enriched = existing + enriched_fresh
    ok = sum(1 for s in enriched if s["photoOk"])
    media_ok = sum(1 for s in enriched if s.get("mediaOk"))
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "spotifyStreams": "Approximate popularity/stream count for gameplay",
                "releaseYear": "Approximate release year",
                "youtubeVideoId": "Embed id when known; null excluded from player draws",
                "photoOk": "True when a usable JPG cover exists",
                "mediaOk": "True when photoOk and youtubeVideoId are both present",
            },
            "songs": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} songs; photoOk={ok}; mediaOk={media_ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "songs")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
