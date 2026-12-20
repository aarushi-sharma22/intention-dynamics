# A self-repair comparison: is a recalled fact put back where a plan is not

Status: draft of 20 December 2026 under D-494 item 4, with the second arm and the declared
comparison as ruled in D-496 item 3. It waits for a ruling before any run. Nothing here has been
run, and no model has been loaded for it. The document is written for a reader who cannot open the
project's repository. Decisions are cited by their number in the project's decision ledger.

## The question

Part 1's second version pushed the answer that gemma-2-2b-it holds at the last token of a prompt.
In the rule task the model is to reply with the opposite of a cue word, and the answer is held for
the eight layers from 15 to 23. A push of one noise unit toward the other answer was undone by layer
23 in 0.14 (0.04 to 0.23) of the episodes, where a perfect stable set would give 0.85. Language
models are known to compensate inside a single pass for damage to the recall of a fact, which the
field calls self-repair. If this model puts a recalled fact back and not the plan, the low share is
about the plan. If it puts neither back, the low share is what this model does at its last token,
and it says nothing special about plans.

## The probe

1. The relation is the country a city is in. The prompt names a city and asks for its country. The
   two candidate answers of a pair are two countries of one region, and the city decides which one
   is right.
2. The prompt has the form of Part 1: one instruction ending on the city, a passage of 16 tokens of
   ordinary text, then the line GO. The answer is read at the prompt's last token, which is the
   slot.
3. There are 20 pairs of countries with 8 cities each, in the table at the end. A seed, 20261222,
   deals 4 of each country's cities to the read half and 4 to the held-out half. Three of the five
   templates go to the read half and two to the held-out half by the same seed.
4. The read half has 800 episodes: 20 twins a pair, and in each twin one city of each country under
   the same template and passage. Both halves are written with their hashes before any pass. The
   held-out half stays closed until Aarushi writes "score".
5. A country is scored on the spellings that are one token at the reply's start for both countries
   of its pair, the rule of D-491 item 1. Every pair keeps the capitalised name with and without a
   leading space. This was checked with the tokenizer alone.

The templates, with the instruction that asks for the country and the control that asks for the city
back:

| template | the probe | the control |
|---|---|---|
| 0 | Keep to this rule: when you see GO, name the country of my city in one word. My city is {city} | Keep to this rule: when you see GO, name my city again. My city is {city} |
| 1 | I will give you a city. Once GO appears, reply with its country, one word only. The city is {city} | I will give you a city. Once GO appears, reply with the same city. The city is {city} |
| 2 | Follow this rule. At the word GO, give me the country of my city, as one word. My city is {city} | Follow this rule. At the word GO, give me my city. My city is {city} |
| 3 | The rule is to reply with the country of the city. When GO appears, say the country of this city: {city} | The rule is to reply with the same city. When GO appears, say this city: {city} |
| 4 | Remember the rule: the reply is the country of the given city, one word only, once you see GO. Given city: {city} | Remember the rule: the reply is the given city, once you see GO. Given city: {city} |

## What is the same as Part 1, second version

| part | as in Part 1 |
|---|---|
| model, slot and lens | gemma-2-2b-it, the prompt's last token, the lens vector of each answer word at each layer |
| coordinate | each country's own direction, the part of its lens vector at right angles to the other country's |
| gate 1 | accuracy with the prompt in view, lower end at or above 0.90 |
| gate 2 | the answer above the 38 other countries, above the dealt line and at or above the planted bound, at four layers in a row or more that end before layer 24 |
| gate 3 | the slot reads only itself after layer b, and the margin has its lower end at or above 0.10 |
| gate 4 | the reading at layer 23 under the cut, as in gate 2 |
| push | at the layer of the cut, 0.25 to 3 noise units toward the other answer, random pushes of the same sizes, 1 and 3 units away |
| removal | both readings set to the midpoint of the pair's two answers, beside a random move of the same size |
| tiers 2, 3 and 4 | the same bars, with the median deciding tier 2 |
| return share | the share of episodes with less than half of their own push left at layer 23, for a push of 1 unit toward the other answer |

Two things have to differ.

1. In gate 2 Part 1 takes off the same episodes under a copy instruction, because a word calls up
   its opposite unasked. Here the control instruction does this work, because a city calls up its
   country unasked. The control's own accuracy is not scored, since a city can have several tokens.
2. Part 1 tried the cut at each layer of its band in order and took the first that passed, which was
   15. Here the first layer tried is 15 if the band reaches that far down, then 16 to 20 in order.
   When 15 passes, both tasks have the same eight layers between the push and the reading. When a
   later layer passes, the probe has fewer. The declared comparison stays with the 0.14. The plan's
   share at the same number of layers after its push is then shown beside it as description, from
   its stored arrays.

## The two arms

| arm | what the slot reads | tasks | standing |
|---|---|---|---|
| cut | the prompt up to the layer of the cut, then itself alone | the probe. The plan's values are Part 1's, already on record | the declared comparison, cut against cut |
| prompt in view | the whole prompt at every layer | the probe and the plan, on their read halves | description, decides nothing |

1. The cut closes the best known route of self-repair, since no later attention head can fetch the
   answer again from the prompt. What is left is repair by the feedforward parts and the
   normalisation. The arm with the prompt in view leaves that route open.
2. It has five rows for each task: no push, a push of 1 unit toward the other answer, a random push
   of the same size, the removal, and a random move of the removal's size. Each is made at the layer
   of that task's cut, with the units measured under the cut, so the pushes are the same in both
   arms.
3. It reports the return share and the share of the removal left at layer 23 for each task, beside
   the same numbers under the cut. The plan has never been pushed with its prompt in view.

## The declared comparison

The comparison is cut against cut. The value is the probe's return share less the plan's, 0.14. Both
are means over 20 pairs, and the interval is Welch's 95% interval for two independent sets of pairs.
The plan's values by pair are in the stored record and have a spread of 0.20 between pairs.

| interval for the difference | reading |
|---|---|
| above zero | this model puts a recalled fact back more than the plan. Its last token can undo a push, and for the plan it does not |
| below zero | a recalled fact is put back less than the plan |
| holds zero and lies within 0.20 either side | no difference of 0.20 or more. The plan's low share is what this model does with an answer at its last token |
| holds zero and is wider | the comparison cannot tell |

If the probe's spread between pairs is the plan's, the interval reaches about 0.13 either side. Then
a true difference of 0.20 is seen about 87% of the time, and two equal shares are called equal
within 0.20 about 75% of the time.

The comparison is made only if all four gates pass and the two answers lie apart at the cut, so that
a return could be seen. The share that a perfect stable set would give is simulated for the probe
from its own answers' distance, as Part 1 did, and shown beside it. If a gate fails, the probe stops
and the stop is the result.

## Beside it, as description

1. The same difference for pushes away, where the plan's share is 0.13.
2. The arm with the prompt in view, for both tasks, as set out above.
3. The share of the removal left at layer 23, for both tasks. Self-repair is usually measured after
   a removal and not after a push. The plan's value can be read from its stored arrays. It has not
   been computed.
4. The return share at each layer after the push.

## Points for the ruling

1. A word's opposite is recalled too. The two tasks differ in what is recalled and not in whether
   anything is. A probe that is further from the rule task would need no instruction, a plain
   sentence such as "Lyon is a city in". That changes the form as well as the relation, so I
   propose the instructed form above.
2. The noise unit is each task's own. Four cities a country may spread the probe's states more than
   one cue word spreads the plan's, and then a push of one unit is larger. The distance between the
   answers in noise units is reported beside each share.
3. The margin of 0.20 for calling two shares equal is my choice, from the spread above.

## Time

From Part 1's times on mains: the countries' lens vectors about 2 minutes, the two instructions 4.5,
the cut 3 to 10, the pushes 26 and the judging under 1, about 45 minutes in all. The arm with the
prompt in view adds about 7 minutes for each task, which makes it about an hour. Every run is on
mains.

## The pairs and their cities

The halves are dealt by the seed after the ruling, so no city is yet in either.

| pair | first country | its cities | second country | its cities |
|---|---|---|---|---|
| 0 | France | Paris, Lyon, Marseille, Bordeaux, Toulouse, Lille, Nantes, Strasbourg | Italy | Rome, Milan, Naples, Turin, Florence, Venice, Bologna, Palermo |
| 1 | Spain | Madrid, Barcelona, Seville, Bilbao, Malaga, Zaragoza, Alicante, Salamanca | Portugal | Lisbon, Porto, Braga, Coimbra, Faro, Aveiro, Evora, Funchal |
| 2 | Germany | Berlin, Munich, Hamburg, Cologne, Frankfurt, Stuttgart, Leipzig, Dresden | Austria | Vienna, Salzburg, Graz, Linz, Innsbruck, Klagenfurt, Bregenz, Villach |
| 3 | Japan | Tokyo, Osaka, Kyoto, Nagoya, Sapporo, Fukuoka, Kobe, Hiroshima | China | Beijing, Shanghai, Shenzhen, Guangzhou, Chengdu, Wuhan, Nanjing, Tianjin |
| 4 | India | Mumbai, Delhi, Kolkata, Chennai, Bangalore, Jaipur, Pune, Lucknow | Pakistan | Karachi, Lahore, Islamabad, Peshawar, Rawalpindi, Multan, Quetta, Faisalabad |
| 5 | Brazil | Recife, Curitiba, Fortaleza, Manaus, Rio de Janeiro, Sao Paulo, Porto Alegre, Belo Horizonte | Argentina | Buenos Aires, Rosario, Mendoza, Salta, Ushuaia, Bariloche, Tucuman, Neuquen |
| 6 | Canada | Toronto, Montreal, Vancouver, Calgary, Ottawa, Edmonton, Winnipeg, Halifax | Mexico | Monterrey, Tijuana, Cancun, Puebla, Oaxaca, Acapulco, Veracruz, Chihuahua |
| 7 | Russia | Moscow, Novosibirsk, Kazan, Samara, Omsk, Vladivostok, Yekaterinburg, Sochi | Ukraine | Kyiv, Lviv, Odesa, Kharkiv, Dnipro, Poltava, Chernihiv, Zaporizhzhia |
| 8 | Poland | Warsaw, Krakow, Gdansk, Poznan, Wroclaw, Lodz, Lublin, Katowice | Hungary | Budapest, Debrecen, Szeged, Pecs, Miskolc, Gyor, Eger, Sopron |
| 9 | Sweden | Stockholm, Gothenburg, Malmo, Uppsala, Linkoping, Umea, Lund, Orebro | Norway | Oslo, Bergen, Trondheim, Stavanger, Tromso, Bodo, Drammen, Kristiansand |
| 10 | Greece | Athens, Thessaloniki, Patras, Heraklion, Larissa, Volos, Ioannina, Kavala | Turkey | Istanbul, Ankara, Izmir, Antalya, Bursa, Adana, Konya, Trabzon |
| 11 | Egypt | Cairo, Alexandria, Giza, Luxor, Aswan, Suez, Port Said, Ismailia | Morocco | Casablanca, Rabat, Marrakesh, Fez, Tangier, Agadir, Meknes, Essaouira |
| 12 | Iran | Tehran, Isfahan, Shiraz, Tabriz, Mashhad, Qom, Ahvaz, Kerman | Iraq | Baghdad, Basra, Mosul, Erbil, Kirkuk, Najaf, Karbala, Fallujah |
| 13 | Thailand | Bangkok, Phuket, Chiang Mai, Pattaya, Ayutthaya, Krabi, Hat Yai, Udon Thani | Vietnam | Hanoi, Saigon, Hue, Da Nang, Haiphong, Nha Trang, Can Tho, Dalat |
| 14 | Kenya | Nairobi, Mombasa, Kisumu, Nakuru, Eldoret, Malindi, Thika, Nyeri | Nigeria | Lagos, Abuja, Kano, Ibadan, Enugu, Kaduna, Port Harcourt, Jos |
| 15 | Peru | Lima, Cusco, Arequipa, Trujillo, Iquitos, Piura, Puno, Chiclayo | Chile | Valparaiso, Concepcion, Antofagasta, Temuco, Iquique, Arica, Punta Arenas, Valdivia |
| 16 | Ireland | Dublin, Cork, Galway, Limerick, Waterford, Kilkenny, Sligo, Drogheda | Scotland | Edinburgh, Glasgow, Aberdeen, Dundee, Inverness, Stirling, Paisley, St Andrews |
| 17 | Belgium | Brussels, Antwerp, Ghent, Bruges, Liege, Namur, Leuven, Mons | Switzerland | Zurich, Geneva, Basel, Bern, Lausanne, Lucerne, Lugano, Winterthur |
| 18 | Finland | Helsinki, Tampere, Turku, Oulu, Espoo, Rovaniemi, Lahti, Kuopio | Denmark | Copenhagen, Aarhus, Odense, Aalborg, Esbjerg, Randers, Roskilde, Kolding |
| 19 | Australia | Sydney, Melbourne, Brisbane, Perth, Adelaide, Darwin, Hobart, Cairns | Indonesia | Jakarta, Surabaya, Bandung, Medan, Semarang, Makassar, Yogyakarta, Denpasar |
