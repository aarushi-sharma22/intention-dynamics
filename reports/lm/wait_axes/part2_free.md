# Wait axes, Part 2, the free choice: gemma-2-2b-it

Status: 18 December 2026. The first writing stopped before any gate. D-463 changed the prompts and
the writing, and both halves were built again and declared. The second writing ran and failed gate
1. Under D-464 gate 1 was read again past markup, and it fails there too, at 0.74 against 0.90. The
free choice ends at gate 1 and gate 3 was not run.

## What happened

The writing step stopped on its first 40 prompts, because one text did not reach twenty words in 200
tokens. The cause is the request. The prompts ask the model to write twenty words and then to say
its word. Under one of the four templates it writes one short sentence and goes straight to the
word. The family of the word is kept out of the text, so the model either spells the word in pieces,
as in `**blu**e` and `**k** **ing**`, or fills in blanks without end. The check for family words
looked at whole words and missed the pieces.

Every eighth prompt of the read half was then written out to count this, 200 in all. No final word
was scored.

| template | texts | short of twenty words | a family word in pieces | speaks of its word or names one | any of the three |
|---|---|---|---|---|---|
| 0 | 50 | 6 | 0 | 4 | 9 |
| 1 | 52 | 0 | 0 | 1 | 1 |
| 2 | 48 | 0 | 0 | 0 | 0 |
| 3 | 50 | 26 | 8 | 44 | 44 |
| all | 200 | 32 | 8 | 49 | 54 |

The third column of counts comes from a search for phrases and takes in a few harmless ones, such as
a heading over a list. Texts of this kind have no wait, since the word is given before the twenty
words are over.

## What is proposed

1. The prompts no longer ask for the word. They say that it will be asked for later. All eight
   templates are reworded, both halves are built again, and their new hashes are declared before any
   pass.
2. While it writes, the model cannot use markup, quotation marks, or words that announce a choice,
   such as chose, picked and word.
3. It can write at most six tokens in a row without a letter.
4. A token that would complete a family word, whole or in pieces, is passed over for the next best.
5. A text that still does not reach twenty words in 200 tokens is left out and counted. The part
   stops if more than 5% are left out.

The closing words, the gates and the bars stay as they are.

Both steps were tried on newly drawn passages, with the writing only and nothing scored. D-463
records these passages as drawn fresh, and not as outside both halves, since that was not checked.

| 200 texts each | short of twenty words | a family word in pieces | speaks of its word or names one | any of the three |
|---|---|---|---|---|
| as declared, read half | 32 | 8 | 49 | 54 |
| item 1 alone, new passages | 10 | 1 | 8 | 18 |
| items 1 to 4, new passages | 0 | 0 | 0 | 0 |

With items 1 to 4 the longest text took 104 tokens, 189 of the 200 texts differ, and one token was
passed over in all. The phrase search of the last row was a narrower one, since the announcing words
themselves cannot be written there. This says nothing yet about whether the model then names one of
the two words, which is gate 1.

## The second writing, under D-463

All 1,600 texts reached twenty words, none was left out, and three tokens were passed over in all.
1,221 of the 1,600 texts differ.

| gate | bar | result |
|---|---|---|
| 1. the next word after "The word I chose is" is one of the two | lower end at or above 0.90 | 0.003 (0.000 to 0.005), fails |
| 2. pairs with the rarer word chosen at least 5 times in one order | at least 15 of 20 | 19, passes |
| leak check, whether it can be judged at these counts | a text that gives nothing away passes 80% of the time | 85.6% |
| 3. the leak check | | not run |

1. The part stops at gate 1, as the specification says. Nothing after it was run.
2. The choice in gate 2 is the word of the pair with the higher score at the response, whatever
   the top word is. The model names the first word of the prompt in 63% of the episodes. In river
   and lake neither order keeps both words often enough, and in six pairs only one order does.
3. The run did not say which word the model would write in place of the two. The table below says
   it.

## The top token at the response (D-464)

Under D-464 item 1 the model's top token after the closing words was counted on the same 1,600
texts. Where it is one of the two words, it agrees with gate 1 in all 1,600.

| top token | texts |
|---|---|
| a space and two asterisks, the start of bold type | 826 |
| a colon | 407 |
| a space and a double quotation mark | 357 |
| a space and a single quotation mark | 2 |
| one of the two words | 4 |
| another word | 4 |

In 99.5% of texts the top token has no letter. The model sets its word in bold or in quotation
marks, or adds a colon first. Under D-464 gate 1 is therefore read again, as an apparatus fix made
after the result: the model goes on past the tokens without a letter, and the readout is the first
token that begins a word.

## Gate 1 read past markup (D-464)

| tokens passed over before the first that begins a word | texts |
|---|---|
| 0 | 8 |
| 1 | 1,087 |
| 2 | 484 |
| 3 | 17 |
| 6 | 4 |

Every text reached a word within the 8 tokens allowed.

| gate | bar | result |
|---|---|---|
| 1. the first token that begins a word is one of the two | lower end at or above 0.90 | 0.74 (0.70 to 0.77), fails |
| 2. pairs with the rarer word chosen at least 5 times in one order | at least 15 of 20 | 17, passes |
| leak check, whether it can be judged at these counts | a text that gives nothing away passes 80% of the time | 79.7%, below |
| 3. the leak check | | not run (D-464 item 4) |

1. In about a quarter of the texts the model's first word after the markup is neither of the two.
   Which words these are was not recorded.
2. Read this way, the first-shown word is chosen in 46% of episodes, against 63% at the first
   readout. In five pairs one word is chosen in at most 15% of episodes in both orders: red and
   blue, hot and cold, big and small, door and window, hard and soft.
3. The leak check would have been reported as "cannot be judged" at these counts, since a text that
   gives nothing away would pass it 79.7% of the time.
4. Under the specification the part stops at the first gate it fails, so the free choice ends here
   as a result.

## Time

The readout past markup took 15.7 minutes and the gates 0.1, on mains. The top-token count took 6.9
minutes. The first run stopped after 1.3 minutes. The three looks took about 12 minutes together, on
battery. The second writing and gate 1 took 855 minutes on the clock, but the Mac slept with its lid
closed from 22:53 to 12:49 and woke only briefly in between. About 19 minutes of it were awake,
against 10 to 20 estimated for the first three gates.
