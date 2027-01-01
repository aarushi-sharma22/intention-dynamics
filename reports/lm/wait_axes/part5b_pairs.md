# Part 5b, the pairs to look over

These are the 180 pairs declared in `prereg/lm_wait_axes_part5b.json`, for Aarushi's look under
D-499 item 3. Each pair is two words, and the model learns to answer either one with the other. A
pair she drops is replaced by the next spare pair in the drawn order, with a record, and the
episodes are declared again. If training has already used it, training starts again from the
beginning (D-500). None of these words is in the 20 pairs of both halves or among the held-out
words.

## 150 pairs to train on

| pair | pair | pair | pair | pair |
|---|---|---|---|---|
| abstract / concrete | accept / reject | accurate / inaccurate | add / subtract | admit / deny |
| advantage / disadvantage | alive / dead | always / never | ancient / modern | arrive / depart |
| asleep / awake | asset / liability | attack / defend | beautiful / ugly | begin / end |
| better / worse | bright / dim | brother / sister | busy / idle | buy / sell |
| cause / effect | cheap / expensive | comedy / tragedy | comfort / discomfort | common / rare |
| correct / incorrect | cover / uncover | create / destroy | deep / shallow | deliberate / accidental |
| dense / sparse | direct / indirect | domestic / foreign | easy / difficult | employer / employee |
| encourage / discourage | equal / unequal | everyone / nobody | expand / contract | famous / obscure |
| father / mother | finite / infinite | first / last | float / sink | fold / unfold |
| formal / casual | forward / backward | freeze / melt | fresh / stale | generous / greedy |
| happy / sad | head / tail | healthy / sick | hope / despair | husband / wife |
| import / export | in / out | include / exclude | increase / decrease | innocent / guilty |
| input / output | inside / outside | internal / external | join / leave | justice / injustice |
| king / queen | known / unknown | laugh / cry | leader / follower | legal / illegal |
| life / death | local / global | lock / unlock | loud / quiet | love / hate |
| major / minor | male / female | man / woman | more / less | morning / evening |
| most / least | multiply / divide | natural / artificial | noisy / silent | noon / midnight |
| occupied / vacant | odd / even | offense / defense | often / seldom | open / closed |
| optional / mandatory | order / chaos | pack / unpack | pale / vivid | parallel / perpendicular |
| parent / child | past / future | pleasure / pain | plus / minus | positive / negative |
| possible / impossible | praise / blame | predator / prey | profit / loss | public / private |
| push / pull | reward / punish | rich / poor | rigid / flexible | rise / fall |
| safe / unsafe | save / spend | sharp / dull | show / hide | shy / outgoing |
| similar / different | simple / complex | smart / stupid | smooth / rough | solid / liquid |
| son / daughter | speak / listen | stable / unstable | start / stop | static / dynamic |
| straight / curved | strength / weakness | sturdy / fragile | sunrise / sunset | superior / inferior |
| supply / demand | sweet / sour | teach / learn | theory / practice | thick / thin |
| tidy / messy | tight / loose | together / apart | transparent / opaque | unite / separate |
| upload / download | upper / lower | victory / defeat | visible / invisible | wealth / poverty |
| wet / dry | whole / partial | win / lose | wise / foolish | yes / no |

## 30 pairs to decide when to stop

| pair | pair | pair | pair | pair |
|---|---|---|---|---|
| above / below | advance / retreat | agree / disagree | allow / forbid | angel / demon |
| boy / girl | clean / dirty | complete / incomplete | conservative / liberal | constant / variable |
| danger / safety | enter / exit | floor / ceiling | friend / enemy | heaven / hell |
| host / guest | kind / cruel | lend / borrow | on / off | peace / war |
| perfect / flawed | permanent / temporary | real / fake | regular / irregular | rural / urban |
| send / receive | usual / unusual | vertical / horizontal | warm / cool | wide / narrow |

## 21 spare pairs, in the drawn order

They passed every check. The first one takes the place of the first dropped pair, and so on.

| place | pair |
|---|---|
| 1 | gentle / harsh |
| 2 | hero / villain |
| 3 | connect / disconnect |
| 4 | serious / funny |
| 5 | polite / rude |
| 6 | master / servant |
| 7 | over / under |
| 8 | success / failure |
| 9 | joy / sorrow |
| 10 | spicy / mild |
| 11 | all / none |
| 12 | yesterday / tomorrow |
| 13 | raw / cooked |
| 14 | teacher / student |
| 15 | before / after |
| 16 | front / back |
| 17 | many / few |
| 18 | appear / disappear |
| 19 | help / hinder |
| 20 | best / worst |
| 21 | maximum / minimum |
