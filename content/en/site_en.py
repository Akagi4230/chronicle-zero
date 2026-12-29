"""英文版的網站文案。角色在 people.txt，第一到第五章在 ch01–ch05.txt（每行一段，和 novel.json 逐段對齊）。"""

TITLES = ["Next Stop: An Unknown Future", "The Academy Beyond the World", "A Bell for Tomorrow",
          "At the End of the Long Table, Above the Starpath", "Two Days of Running Toward the Stars",
          "Rain on Days Gone By", "The Forgotten Tomorrow", "Pages Left Outside of Time",
          "A Chess Game Beneath the Surface", "Stay, Before the Snow Falls",
          "The Old Capital Awake, Its Lamps Still Burning", "Lights on the Far Shore, a King Not Yet Awake",
          "Beneath the Mountain Snow: The Demon Princess and the God of War",
          "New Year's Eve Bells, an Unsent Call for Help", "Lost by the Lake: A Picture Scroll of Hell",
          "Where the White Feathers Reach, the Long Night Goes On", "Thunderclouds Linger Beyond the Steam",
          "The Last Cup of Tea, a Visitor at the Window"]

NUM = ["One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
       "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen", "Twenty"]

EPIGRAPHS = {
    2: "Only later did I understand that belonging is not a matter of finding a place where everyone approves of you. It is finding a group of people who know just how ordinary you are, and still keep a seat for you.",
    3: "How many people does one person meet in a lifetime? And how often has a meeting that seemed like chance already changed the shape of our future, long before we noticed?",
    4: "Some places become the place we return to, not because we have always lived there, but because someone kept a seat for us.",
    5: "We always think that only by reaching the very top will we have gone far. Until one day we look back, and find that all along the way there were people walking at our side.",
}

LANES = ["Taipei 1996", "Taipei", "Berlin", "Dresden", "Osaka", "Kyoto", "Hikone", "Tokyo"]

# 時間、地點、封面說明、簡介
CHAPTERS = [
    ("Aug 30 – 31, 2027", "Taipei to Berlin", "Waiting Room Zero, with the dark blue Chronology Train standing at the platform",
     "On the afternoon he fails his entrance exams, a letter of acceptance arrives on his phone from nobody knows where. The next day a senpai from Kyoto is waiting for him at Taipei Main Station, and leads him through a door that isn't on any map."),
    ("Aug 31 – Sep 5, 2027", "Astra, Berlin", "Astra Academy and its railway viaduct in the morning mist",
     "The academy lies deep in a forest, his roommate is an Englishman who can't cook, and the student council has more debts than it can pay. In the six days before school starts, Yu-Chen learns to live in a foreign land."),
    ("Sep 6 – 10, 2027", "Astra, Berlin", "An old classroom at sunset, Alice sitting by the window",
     "At the opening ceremony he meets the childhood friend who moved away seven years ago. That Friday, by a window in the old teaching wing, a girl with long silver-white hair asks him why anyone should look forward to tomorrow."),
    ("Sep 11 – 20, 2027", "Astra, Berlin", "The long library table in the evening, its brass lamps lit",
     "One by one, the seats at a long table in the library fill up. Then somebody writes his name on the roster for the Starpath Cup."),
    ("Sep 21 – Oct 3, 2027", "Astra, Berlin", "Stone platforms in midair, ringed by three orbital tracks",
     "Nine teams, two days of matches, and a first lesson that takes place thirty centimeters off the ground. On the night of the closing ceremony, the central clock tower receives coordinates that should not exist."),
    ("Oct 3 – 6, 2027", "Berlin to Taipei, 1996", "A street in Taipei on a rainy night in 1996",
     "The anomaly is in Taipei, thirty-one years ago. He is Taiwanese, but he has never lived in that city. Five people go through the door and walk into the rain of 1996."),
    ("Oct 6, 1996", "Dadaocheng, Taipei", "Dadaocheng after the rain, the window of an old photo studio still lit",
     "Two different newspapers appear on the same day. Someone wants to keep the rewritten tomorrow, someone is still waiting for a father to come home, and Yu-Chen has to decide before the rain stops."),
    ("Oct 6 – 16, 2027", "Berlin", "Professor Delorme's Echo, Isaac Newton",
     "After the mission, the first stop is the medical office. The strategist starts getting used to modern life, meets Newton, and goes with a group of students to the places Berlin refuses to forget."),
    ("Oct 17 – 21, 2027", "Osaka, Kyoto and Berlin", "The Kujo residence at night, stone lanterns lit in the garden",
     "Someone in Osaka is setting up the board, and in the Kyoto residence people are arguing. In Berlin the professors quarrel as usual, and Shiran answers a call from her sister."),
    ("Late Oct – Dec 25, 2027", "Berlin, Dresden, Kyoto", "The Christmas market in Dresden",
     "Final exams, a Christmas market, and a phone call that comes early. Shiran decides to go home. This time she has more than a suitcase at her side."),
    ("Dec 25 – 27, 2027", "The Kujo residence and Kiyomizu-dera, Kyoto", "The stage of Kiyomizu-dera in winter, Kyoto in the distance",
     "Yu-Chen stays at the Kujo residence as a guest, gets to know Shiran's family, and walks with her past Kiyomizu-dera and along the Kamo River. On the same day, in a layer of history under maintenance, Kagekaede runs into Akechi Mitsuhide."),
    ("Dec 28 – 29, 2027", "Kyoto, and a room without a sky", "A room without a sky, empty chairs around a bed, a red reflection far away",
     "While Kagekaede recovers, the Kujo family argues over whether to ask the Konoe family in Tokyo for help. Elsewhere, nine contractors sit around a bed and wait for a dead man to wake up."),
    ("Dec 29 – 30, 2027", "Mount Hiei, Kyoto", "Snowy cedars on Mount Hiei, white banners on both sides of the stone steps",
     "Two people take rice balls up Mount Hiei to look at the snow, and find that the way back is gone. Demons walk out of a mirror, and Shiran calls her contract partner for the first time in front of Yu-Chen."),
    ("Dec 30, 2027 – Jan 1, 2028", "The Kujo residence, Kyoto", "A guest room late on New Year's Eve, Yu-Chen sitting up in bed, the projection of a woman kneeling behind a blue line",
     "On New Year's Eve the Kujo family receives a writer who talks far too well, and a young man from Tokyo with a letter of sympathy. After the bells have rung, someone who was once Yu-Chen's enemy knocks on his door."),
    ("Jan 1, 2028", "Kyoto and Hikone", "By a winter lake, a high school student with a camera and a girl in red and white look at the reflection of a red and black castle",
     "A New Year's breakfast, three wishes on paper, and a photo album somebody would rather keep closed. At noon the same day, the young man on his way back to Tokyo steps into another world beside the lake at Hikone, and a high school student with a camera sees it."),
    ("Jan 1, 2028", "Kyoto, and New Year's morning in Berlin", "",
     "Ōhōri Tsuru brings the Kujo family the news of what she saw at the lake. The footage hasn't finished loading, and the young man who was always so cheerful sends no more messages. That night Shiran takes a wooden sword out into the garden."),
    ("Late Jan 1 – Jan 2, 2028", "Shinjuku, Tokyo, and Kyoto", "",
     "The Konoe family's meeting goes on until late at night, and the only one they can send is a ninja with his crows. The next day the Kujo household decides to go for a bath. Konoe Tōma makes a very difficult phone call."),
    ("Jan 3, 2028", "Shiga and Kyoto", "",
     "Sakakibara Kageomi has a report he hasn't sent and two cups of fresh tea. In the Kujo living room, a strategist and a warrior are losing to a blue shell in front of the television. After dark, someone knocks on the window."),
]

RULES = [
    ("Observe, but do not alter at will", "Repairing an anomaly does not mean changing history into something you like better."),
    ("Borrowing a power does not make you its owner", "A contractor can use part of the abilities an Echo left behind. That does not turn anyone into the hero in question."),
    ("Records first, action second", "Every repair needs sufficient observation, records and assessment."),
    ("Never face an anomaly beyond your abilities alone", "This rule is meant for students, including the ones who are doing especially well."),
    ("No civilization is born higher than another", "Every country, civilization and legend is worth studying."),
]
STEPS = [
    ("Contact", "An Echo and a person sense each other for the first time through a medium. Not every contact is answered."),
    ("Resonance", "Something in their natures or their thoughts responds to the other. Not every resonance should become a contract, either."),
    ("Agreement", "They settle the terms, the limits and the consequences. An Echo has a will of its own and may refuse at any time."),
    ("Registration", "The academy keeps a formal record, and Contract Engineering confirms the strain and the safety."),
]
DEPTS = [
    ("Historical Observation", "Teal", "Sources, residual memory and observation methods", "Isabelle Meyer"),
    ("Causality Studies", "Dark purple", "Chronological theory, causal models and inverse problems", "Mathias Delorme"),
    ("Chronological Operations", "Wine red", "Field regulations, team protection and evacuation", "Helen Ward"),
    ("International Affairs", "Pine green", "Diplomacy, cross-cultural negotiation and mission ethics", "Victor Moretti"),
    ("Contract Engineering", "Bronze", "Mediums, relic devices and constructs", "Mikhail Antonov"),
    ("Special Affairs", "Cold silver", "Work across departments, and the cases nobody knows whom to give to", "Freja Holm"),
]
PLACES = {
    "b3": ("Waiting Room Zero", "Taipei", "The other side of Taipei Main Station. Go through a door that isn't on the map, and a dark blue train is standing at the platform."),
    "void": ("The Gap in Time", "Between Taipei and Berlin", "No daylight outside the windows, and no stars. Only time that hasn't been put in order yet."),
    "c2": ("Astra International Academy of Chronology", "Grunewald Forest, Berlin", "As the train comes through the forest, the first thing to rise out of the morning mist is the clock tower."),
    "dorm": ("Birch Dormitory", "Astra", "Reddish-brown roofs and pale yellow walls. On top sits a big white bird that belongs to nobody knows whom."),
    "cafeteria": ("The Central Cafeteria", "Astra", "Half past twelve, at the entrance."),
    "council": ("The Student Council Office", "Astra", "Receipts, coffee, budget sheets, and a half-eaten pudding."),
    "oldclass": ("The Old Teaching Wing", "Astra", "A corridor few people visit. The setting sun shines all the way down to the end."),
    "library": ("The Minerva Library", "Astra", "The long table of Table Seven. The seats filled up one by one."),
    "arena": ("The Starpath Arena", "Ares Training Grounds, Astra", "Over a hundred platforms in midair, and three tracks around a tower without a clock face."),
    "tower": ("Observation Room, Central Clock Tower", "Astra", "Every night, someone here checks whether history is still in its place."),
    "taipei96": ("Taipei in 1996", "Taiwan", "It was raining when the five of them arrived."),
    "dadaocheng": ("Dadaocheng", "Taipei, 1996", "Covered arcades, red brick houses, and a photo studio with its lights on."),
    "berlin": ("Museum Island, Berlin", "Germany", "The morning after the mission, the city woke up as usual."),
    "osaka": ("Osaka Castle Park", "Japan", "Tourists, pigeons, and an unremarkable suitcase beside a bench."),
    "kujo": ("The Kujo Residence", "Kyoto, Japan", "Stone lanterns, long corridors, and a garden handed down through generations. There is still no heating in the corridors."),
    "dresden": ("Dresden Christmas Market", "Germany", "Roasted almonds, cinnamon, and a whole square full of lights."),
    "kyoto": ("Kyoto in Winter", "Japan", "The evening of December 25. Snow falls on the way home."),
    "kiyomizu": ("Kiyomizu-dera", "Kyoto, Japan", "She used to wonder how long it would take to walk to the places you can see from here."),
    "gion": ("Gion", "Kyoto, Japan", "Stone paving, wooden townhouses, and a small shop that sells sweet red bean soup. The mochi is very hot."),
    "kamogawa": ("The Kamo River", "Kyoto, Japan", "The promise with no deadline and no grade was made beside this river."),
    "honnoji": ("The Artificial Layer of History", "Somewhere in Kyoto, without a sky", "One bed, one lamp, nine contractors with their Echoes, and a red reflection in the distance."),
    "hiei": ("Mount Hiei", "Kyoto, Japan", "Cedars, deep snow, and a path that suddenly leads nowhere."),
    "bishamon": ("Bishamonten of Ice", "Mount Hiei, in overlapping layers of history", "A pagoda in the left hand, a spear of ice in the right. This is no god descending. It is the power of Kenshin's contract."),
    "kurojo": ("Black Castle", "An artificial layer of history", "The black towers that rise behind Nobunaga. After he sheathed his sword, the shadow of the castle did not fade completely."),
    "kujo-eve": ("New Year's Eve with the Kujo Family", "Kyoto, Japan", "New Year's Eve soba, guests who forgot to put down their weapons, and a small dish pushed across the table."),
    "hikone": ("The Lake at Hikone", "Shiga, Japan", "The ordinary lake is calm. Only through the seashell seal can you see the other castle in its reflection."),
    "ketsugoku": ("The Demon King's Blood Prison", "Hikone, an artificial layer of history", "A pool of blood, pillars hanging upside down, and a Kannon of blood with countless long arms. It is not a real deity."),
    "kujo-gate": ("The Gate of the Kujo Residence", "Kyoto, Japan", "An afternoon in early January, the New Year decorations still up. Someone comes running along the stone path."),
}
STILLS = ["The afternoon of the results", "The other side of Taipei Main Station", "Waiting Room Zero", "“Are you ready?”",
          "The gap in time", "Arriving at Astra", "Eleonora's speech", "The long river of civilization", "Roland",
          "Seven years later", "Two cups of black tea", "“See you tomorrow.”"]

# 第一到第五章插圖的替代文字，鍵是圖檔名
ILLUST = {
    "i16": "In an old teahouse in Dadaocheng, Lin Yu-Chen points at a strange old map while the old man across from him listens closely",
    "i46": "In Waiting Room Zero lamps float in midair and clocks cover the walls; Lin Yu-Chen and Shiran look up from the stairs",
    "i47": "The dark blue Chronology Train bursts out of the tunnel in golden light, and the wind lifts Lin Yu-Chen's and Shiran's clothes",
    "i19": "The President's cupboard is open, crammed with wrinkled shirts, umbrellas and a scorched kettle; Eleonora looks calm, but her ears are bright red",
    "i18": "Lin Yu-Chen sees Astra Academy for the first time, its clock tower, chapel and glass dome spread out among the trees",
    "i48": "In the observation room on the night before school starts, Conrad stands before a huge, slowly turning ring",
    "i03": "By the window of the old classroom, Yu-Chen holds an unplugged cord and Alice looks up curiously",
    "i20": "At the opening ceremony a golden starry sky fills the dome, and Lin Yu-Chen and Oliver look up, spellbound",
    "i49": "In his first historical observation, Lin Yu-Chen stands in the middle of a glowing cobbled street while people of the past walk by",
    "i22": "Clara smiles gently and lifts a large crate onto her shoulder with one hand; Luca stares at her from the sofa",
    "i23": "A golden pillar of light shoots up to the classroom dome and Roland appears in it; Oliver holds up his medium with a proud smile",
    "i50": "On the floating platforms of the training grounds, Lin Yu-Chen takes the signal stand for the first time while Edward and Mateo run and jump behind him",
    "i05": "On a floating platform Yu-Chen points ahead while Mio adjusts a device beside him",
    "i25": "Early morning at the training grounds: Lin Yu-Chen tries to keep his balance on a platform thirty centimeters off the ground, and Shiran watches with her pocket watch",
    "i51": "In the last stretch of the Starpath race, Oliver places the glyph on the sequencing station and a silver pillar of light shoots into the sky",
}

# 歌詞英譯，順序與 lyrics.md 相同（標題、每行）
LYRICS = [
    [("Verse 1", ["A summer window, blurred with rain", "My number was nowhere to be found", "The hands that had stopped begin to move", "I heard a voice calling me",
                  "Holding a ticket with no destination", "Beyond the door, something shines"]),
     ("Chorus (as in the trailer)", ["Run toward the tomorrow we haven't seen", "Reach out to the far side of time", "Holding our vow close to the heart", "We race on through the present"]),
     ("Verse 2", ["Beyond the mist a bell rings out", "A sky I didn't know spread wide before me", "Even with these hands that own nothing", "If there is something they can hold",
                  "With trembling legs, I take one step", "Past the me of yesterday"]),
     ("Chorus 2", ["Let it ring out to the tomorrow we haven't seen", "Here by your side, I breathe", "The days we lost, the traces of tears", "All of them light the road we take"]),
     ("Bridge", ["The future belongs to no one", "And so we can choose it for ourselves", "Tomorrow again, with you", "Tomorrow again, right here"]),
     ("Final chorus", ["Run toward the tomorrow we haven't seen", "Reach out to the far side of time", "Holding our vow close to the heart", "We race on through the present",
                       "However many times, however many times", "Let's go and meet a new morning"])],
    [("Verse 1", ["The color of sunset, falling by the window", "Two teacups, side by side", "While seven sugar cubes melted", "I was counting feelings I didn't know",
                  "In my pocket, a watch without hands", "And even so, time goes on"]),
     ("Chorus", ["“See you tomorrow,” you say, and smile", "And just like that, the night isn't frightening", "To long for a day that hasn't come yet", "Is something I learned from you"]),
     ("Verse 2", ["Words I wrote in the corner of my notebook", "On rainy days, you open an umbrella", "It's all right not to have a reason", "One by one, the lines grow",
                  "Even if there are yesterdays I can't recall", "I can tell you all about today"]),
     ("Chorus 2", ["Each time we wave and say “See you tomorrow”", "A light goes on, deep in my heart", "One promise, one circle drawn", "And color came to my calendar"]),
     ("Bridge", ["Even if tomorrow brings rain", "Something good might still happen", "The side of your face, as you said so", "I write it down, so I won't forget"]),
     ("Final chorus", ["So that I can say “See you tomorrow”", "I hold this day called today", "Half past twelve, on a day still to come", "I'll be walking to where you are", "Tomorrow again, see you tomorrow"])],
]
