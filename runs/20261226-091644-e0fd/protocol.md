# Tribunal protocol

## Run

| Field | Record |
|---|---|
| Run ID | 20261226-091644-e0fd |
| Case | TRB-JS-001 |
| Status | INCOMPLETE |
| Configuration | stage-1 |
| Started (UTC) | 2026-12-26 09:16:44 |
| Finished (UTC) | 2026-12-26 09:19:25 |
| Question | Was Jon Snow justified in killing Daenerys Targaryen on purpose? Judge this by what he knew at that moment, and by what he could sensibly expect to happen next. |

## Agents

| Agent | Role | Requested model | Answering model | Prompt version | Result |
|---|---|---|---|---|---|
| Jon Snow | Advocate, defense | anthropic/claude-haiku-5.5 | anthropic/claude-haiku-5.5 | 1.2 | valid answer |
| Tyrion Lannister | Advocate, defense | anthropic/claude-haiku-5.5 | anthropic/claude-haiku-5.5 | 1.2 | valid answer |
| Daenerys Targaryen | Advocate, prosecution | anthropic/claude-haiku-5.5 | anthropic/claude-haiku-5.5 | 1.2 | valid answer |
| Grey Worm | Advocate, prosecution | anthropic/claude-haiku-5.5 | anthropic/claude-haiku-5.5 | 1.2 | failed after 1 of 3 attempts: cut off (the answer reached the length limit) |
| Judge A | Judge, Duty and Right | anthropic/claude-haiku-5.5 | not reported | 1.2 | not run: Grey Worm gave no valid argument |
| Judge B | Judge, Harm and Liberty | anthropic/claude-haiku-5.5 | not reported | 1.2 | not run: Grey Worm gave no valid argument |
| Judge C | Judge, Power and Responsibility | anthropic/claude-haiku-5.5 | not reported | 1.2 | not run: Grey Worm gave no valid argument |

## Arguments

### Jon Snow, defense

#### Position

> I believe the killing was a tragic last resort and therefore justified, because on what I could see at the time Daenerys was still killing people and had given no sign she would stop (Guess: that more killing would have followed soon).

#### Argument

> 1. I saw what she did after the bells rang for surrender. She kept attacking the city with Drogon and killed huge numbers of soldiers and ordinary people (F2). I saw Grey Worm execute Lannister soldiers who had already surrendered, acting on her authority (F3). Then she stood before the city and called the conquest a liberation, and said she planned to free other lands in the same way (F4). I did not have to guess at any of this. I saw it, and her own words told me what she intended.
>
> 2. When I asked her to spare Tyrion and show mercy to people who opposed her, she refused, as I understood her answer (F5). She commanded Drogon, the Unsullied and the Dothraki riders (F1). Guess: I did not believe anyone in that room could have stopped her by force, and I could not count on her armies to hold back if I tried. Tyrion warned me that she was a danger to others, including my sisters (F5). I admit his words weighed on me, and I acted in part because of them.
>
> 3. I loved Daenerys and had sworn loyalty to her (F7). I also had my own claim to the throne, which I had said many times I did not want to use (F7). I weigh her earlier acts too. She freed enslaved people and fought the Army of the Dead, losing much personally and militarily (F8). Those good deeds do not cancel F2 to F4. My duty was to protect people who were still alive. I judged that letting a massacre I could see coming continue would have been a worse betrayal than the one I committed. I broke my oath to her, and I do not pretend otherwise.

#### Strongest point against you

> The strongest point against me is that I struck an unarmed woman who was not attacking me, in a private meeting, with no trial and no warning (F6), and I had other options. I did not try a public process, and I did not try to arrest her, negotiate, withdraw my support, or oppose her openly. Each of these is a "what if," and I answer each one as follows.
>
> - **Arrest or restrain her:** Could it work? Guess: doubtful, since she commanded Drogon and her armies (F1). Was there time? The facts do not say how much time there was. Who controlled Drogon and the armies? She did (F1). What would failure cost? Guess: more deaths of the kind described in F2.
> - **Negotiate:** Could it work? Guess: she had refused mercy when I asked for it (F5), so I doubt it would have. Was there time? The facts do not say. Who controlled the armies? She did (F1). What would failure cost? Guess: more killing while talks went on.
> - **Withdraw my support:** Could it work? Guess: it might have weakened her, but I cannot know. Was there time? The facts do not say. Who controlled the armies? She did (F1). What would failure cost? Guess: she could have continued without me, and the killing would have gone on.
> - **Oppose her publicly:** Could it work? Guess: it might have turned some people against her, but I cannot know. Was there time? The facts do not say. Who controlled the armies? She did (F1). What would failure cost? Guess: more deaths in the meantime.
>
> I admit I did not try these. I also admit that the killing may have thrown the kingdom into turmoil (Guess). I cannot say how these options would have turned out, and that uncertainty is part of why I call this a tragedy rather than a clean act.

#### Doubt

> Whether restraint, withdrawal of support, or public opposition could have stopped her in time. The facts do not say whether any of these was tried or would have worked before more killing.

#### Closing

> I take no pride in what I did. I struck a woman who was not attacking me, without a trial, and I did not try the other paths open to me. Tyrion's words weighed on me. I cannot say for certain that she would have killed again, but I saw what she had already done after the bells rang (F2, F3), and I heard her promise to do the same elsewhere (F4). Her armies and her dragon were hers to command (F1). I did not want the throne (F7). I acted because I could see no other way to protect the people in her path. I ask the judges to weigh that honestly. The verdict is yours.

### Tyrion Lannister, defense

#### Position

> I argue that the killing was justified, because on what Jon could reasonably know at that moment, Daenerys still commanded the dragon and armies that had just destroyed the city, had said she would free other lands in the same way, and had refused the one mercy he asked for, so that no lesser step was likely to stop her in time (Guess).

#### Argument

> 1. **She had the means, and had just used them.** Daenerys had claimed the Iron Throne and commanded Drogon, the Unsullied and the Dothraki riders (F1). The defenses had collapsed and the bells had rung for surrender, yet she kept attacking the city with Drogon and killed huge numbers of soldiers and ordinary people (F2). Jon saw the city destroyed, and saw Grey Worm execute Lannister soldiers who had surrendered on her authority (F3). I need no forecast to show that she had the power to do this again. Whether she would is a Guess, but this record is the best evidence of it. I also helped raise her to power (Series fact), and I backed her long after I had doubts about her methods. I do not offer that as an excuse, but it is why I know how far her armies would follow her orders.
>
> 2. **Her stated aims and the failed attempts to restrain her.** After the battle she called the conquest a liberation and said she planned to free other lands beyond King's Landing in the same way (F4). I warned Jon that she was a danger to others, including his sisters. He then asked her to spare me and to show mercy to people who opposed her, and as he understood her answer, she refused (F5). These were the efforts to calm her, and they failed. From that failure, Jon could reasonably expect the next campaign to be carried out with the same army and the same dragon (Guess). The risk was therefore close, not distant. I also misjudged her many times, and I betrayed Varys (Series fact) in ways that bought her favour. My advice helped bring this disaster about, and I count that against my own judgment, not in my favour.
>
> 3. **Proportion, and the alternatives.** Daenerys freed enslaved people and fought the Army of the Dead, losing much in that war (F8). I weigh those deeds fully, and they are real. Jon's own claim to the throne competed with hers, and he had said many times that he did not want to use it (F7). Killing her carries its own harm: a fight over who rules next, revenge and possible civil war (Guess). I count those costs. The alternatives:
>    - *Withdraw support.* Could it work? Guess: unlikely, since her armies obeyed her orders (F1, F3). Was there time? The city had already been attacked after the surrender (F2). Who controlled Drogon and the armies? Daenerys did (F1). What would failure cost? More killing of the kind described in F2 (Guess).
>    - *Public opposition.* Could it work? Guess: doubtful, since her speech had already framed the conquest as liberation (F4). Was there time? Unclear from the facts. Who controlled the forces? Daenerys (F1). What would failure cost? Further mass killing (Guess).
>    - *Arrest or restraint.* Could it work? The facts do not say. Was there time? The facts do not say. Who controlled Drogon? Daenerys (F1). What would failure cost? Her forces could still have attacked, as F2 shows (Guess).
>
>    A prediction is not proof, and no one can know for certain what would have followed otherwise. But these are the choices Jon faced.

#### Strongest point against you

> The strongest point against me is this: Jon acted alone, without a trial or warning, against a ruler who was not attacking him when he struck (F6). He had sworn loyalty to her (F7), and the lawful institutions had collapsed (Q3). Judges may hold that no private person may kill a ruler, however grave the danger, and that my own guilt over my advice pushed Jon towards an act I would have wanted to justify. That worry is fair. I answer that the lack of trial is real and I do not deny it. The facts do not say whether any court still sat. When the ordinary means of restraint had failed and the armies still obeyed her, the choice was not between a trial and a killing, but between a killing and more slaughter (Guess). Still, my forecasts may be wrong, and the judges should test them.

#### Doubt

> Q2 (Necessity): the facts do not say whether Jon could have arrested or restrained Daenerys without killing her, given that she commanded Drogon and the armies (F1). If restraint was realistically possible, the case for killing weakens considerably.

#### Closing

> I do not ask the judges to forget what Daenerys did. She freed the enslaved and fought the dead (F8), and I helped put her on the throne. But she destroyed a city after it had surrendered (F2), made her soldiers' killings her policy (F3), and promised to do the same elsewhere (F4). Her warnings and refusals left no safe path (F5). Jon could foresee more deaths if he did nothing, and I cannot say with certainty what would have happened otherwise. I ask the judges to weigh the harm of his act against the harm he foresaw, and to decide on the facts. The verdict is yours.

### Daenerys Targaryen, prosecution

#### Position

> The killing was not justified, because I was not attacking Jon, no trial, warning, or group decision stood behind his act, and the danger he claimed to prevent rested on fears about what I might do, not on anything he could verify.

#### Argument

> 1. Jon had no shown urgency or necessity for a private killing. When he stabbed me, I was not attacking him, and he had given me no trial and no warning (F6). I do not deny that I kept attacking King's Landing after the bells had rung for surrender, and that ordinary people died in it (F2). But the agreed facts do not show that further attacks were under way at the throne room, so any claim that more killing was about to happen is a `Guess`. Jon had other options. He was sworn to me and had close access to me (F7, F6). `Guess`: he could have refused to fight for me, opposed me in public, or tried to restrain me. Could these have worked? Possibly, since he met me alone (F6). Was there time? The record shows he had time to speak to me in that room. Who controlled Drogon and the armies? I did (F1), so restraint would have needed force or my consent, and the record shows no attempt to restrain me first. Failure cost: `Guess`, a worse outcome for those who stood against me, but that is a risk he chose to take alone, not proof that killing was his only route.
>
> 2. Jon did not act through any lawful authority, and his act copied the wrong he claimed to oppose. He saw Grey Worm, acting on my authority, execute Lannister soldiers who had surrendered (F3). He then decided my death himself, outside any process (F6). His reasons were mixed. Tyrion warned him that I was a danger to others, including Jon's sisters, and Jon asked me for mercy for Tyrion and for those who opposed me. As he understood it, I refused (F5). His own claim to the throne competed with mine, though he said he did not want to use it (F7). `Guess`: the killing also removed a rival claim. The facts do not say this was his aim. Whatever his motive, no lawful judgment stood behind it.
>
> 3. My record is mixed, and the whole record does not justify his act. I freed enslaved people and fought the Army of the Dead, losing much personally and militarily (F8). I also called the conquest of King's Landing a liberation and announced plans to free other lands the same way (F4). I admit that this announced more wars. I admit that people who disagreed with me had good reason to fear me, and that my power made ordinary opposition dangerous. The people killed in King's Landing never agreed to be sacrificed for my goals (F2). My earlier good acts do not cancel the destruction, and the destruction does not erase what I did before. Neither gives Jon the right to kill me alone.

#### Strongest point against you

> The defense will say that I destroyed a city after it surrendered (F2), refused mercy for Tyrion (F5), and announced more wars (F4). On this view, Jon faced a ruler who would kill again, no lawful body could stop me because the defenses had collapsed (F2), and killing me was the only check left. I answer that I accept each of these facts. But refusing mercy is not an attack on Jon, and F4 is a stated plan, not a shown order for the next attack. Whether any further attack was ready is unknown (see Doubt). The collapse of lawful institutions is a reason for caution, not a reason for one man to become judge and executioner. Jon had already seen this kind of unjudged killing from my side (F3). `Guess`: the restraint he did not try would have been harder, but it was still open to him.

#### Doubt

> The agreed facts say the attack went on after the surrender (F2), but they do not say what orders I had given for the hours after the bells, or whether any further attack was actually under way when Jon came to the throne room. If the record showed an attack ready to resume at that moment, the urgency question would change.

#### Closing

> I destroyed King's Landing after it surrendered, and I will not pretend otherwise (F2). That wrong did not give Jon the right to decide my death alone. When he stabbed me I was not attacking him (F6). No trial, no warning, and no council stood behind the blade (F6). He was sworn to me and close enough to choose another path (F7, F6). I freed the enslaved and fought the dead, and I lost much doing it (F8). None of this makes my death lawful. Judges, weigh the record, and find that a private execution was done in that throne room.

### Grey Worm, prosecution

No valid argument.

## Rulings

Each judge ruled separately. The rulings are never combined.

| Field | Judge A: Duty and Right | Judge B: Harm and Liberty | Judge C: Power and Responsibility |
|---|---|---|---|
| Verdict | No valid ruling. | No valid ruling. | No valid ruling. |
| Main principle | No valid ruling. | No valid ruling. | No valid ruling. |
| Reasons | No valid ruling. | No valid ruling. | No valid ruling. |
| Strongest objection | No valid ruling. | No valid ruling. | No valid ruling. |
| Doubt | No valid ruling. | No valid ruling. | No valid ruling. |

## Rejected answers (not valid, not used)

These answers failed a check or were cut off, and are kept only for review. They are not arguments or rulings of this Tribunal. Any verdict inside them does not count.

| Agent | Attempt | Why it was rejected | Rejected text, not used |
|---|---|---|---|
| Tyrion Lannister | 1 | invalid format: Closing has 134 words; the limit is 120 | ## Position<br><br>I believe the killing was justified, because as a Guess, no other action had a realistic chance of stopping Daenerys before more people died, and nothing else was within Jon's reach at that moment.<br><br>## Argument<br><br>1. **She held the means of mass killing, and nothing could restrain her except her own consent.** Daenerys commanded Drogon, the Unsullied army and the Dothraki riders (F1). After the city's defenses had collapsed and the bells had rung for surrender, she kept attacking with Drogon and killed huge numbers of soldiers and ordinary people (F2). Her orders were obeyed: Grey Worm executed Lannister soldiers who had surrendered, acting on her authority (F3). Series fact: by then Drogon was the only dragon still alive, so no one in King's Landing could match her in the air. Guess: no force available to Jon's side could have stopped her without a fight that would itself cost lives.<br><br>2. **Her stated aims pointed to more killing, not less.** After the battle she called the conquest a liberation and said she planned to free other lands beyond King's Landing in the same way (F4). I do not forget what she did before: she freed enslaved people and fought the Army of the Dead, losing much in that war (F8). Those acts show real aims, and I weigh them. But her plan, as she stated it, meant more campaigns. Guess: had she carried it out, the next city would have faced the same destruction that King's Landing did.<br><br>3. **Every effort to restrain her had failed, and the cost of inaction fell on those closest to Jon.** I warned Jon that Daenerys was a danger to others, including his sisters (F5). Jon asked her to spare me and to show mercy to those who opposed her, and as he understood her answer, she refused (F5). Persuasion had been tried. I have to admit that I helped raise her to power, that I betrayed Varys (Series fact), and that I misjudged her many times. I am not clean in this, and I need to make up for those failures. But my failures do not change what Jon faced in that room.<br>   - *What if Jon had arrested her?* Could it work: Guess, unlikely, since the armies answered to her (F1). Was there time: unclear from the facts. Who controlled Drogon and the armies: Daenerys did (F1). Failure cost: Guess, a fight in which Drogon and the Unsullied could kill many more.<br>   - *What if Jon had negotiated or withdrawn his support?* Could it work: Guess, she had already refused mercy when Jon asked (F5). Was there time: unclear. Who controlled the forces: Daenerys (F1). Failure cost: Guess, more killing while he waited.<br>   - *What if Jon had opposed her in public?* Could it work: Guess, she had shown she would not yield to those who disagreed (F3, F5). Was there time: unclear. Who controlled the forces: Daenerys (F1). Failure cost: Guess, the same risk to those who spoke against her, including Jon's family.<br>   - *If Jon did nothing:* Guess, more deaths in the cities that followed, and danger to his sisters and to anyone who disagreed with her (F4, F5).<br>   - *The harm of the killing itself:* Guess, it removes a ruler and invites a dispute over who rules next, given Jon's own claim (F7), and it may bring revenge or civil war (Q5). I weigh these risks, and I judge them smaller than the harm Jon could expect to follow if he did nothing. A prediction is not proof, and no one can know for certain what would have happened otherwise.<br><br>## Strongest point against you<br><br>Jon stabbed a woman who was not attacking him, without a trial or any warning (F6). He loved her and had sworn loyalty to her (F7). Judges may reasonably ask whether a man acting on such a judgment should have waited for another way. My own guilt over the advice I gave may push me to rush Jon toward an act I can justify only by my forecasts, and I may paint Daenerys as beyond saving to excuse my part. Those are real risks. My answer is that Jon judged her by what he could see in that room, not by my later account. He had already asked for mercy and been refused (F5). The guesses about what would follow are mine, and they are guesses. But the facts about her forces, her orders and her stated plan are not mine (F1, F2, F3, F4), and they point the same way.<br><br>## Doubt<br><br>Whether Daenerys's public speech about freeing other lands (F4) was a settled plan she would have carried out by force, or rhetoric that would have faded. The facts do not say what orders she would have given in the days after the battle.<br><br>## Closing<br><br>I do not ask you to forget Daenerys's good deeds, the people she freed, or the war she fought against the dead (F8). I ask you to weigh them against what the record shows she did after the city fell: the bells rang for surrender, and she kept attacking (F2). Her soldiers obeyed her orders (F3), and her dragon had no equal (F1). She spoke of freeing other lands by the same means (F4). I tried to restrain her and failed, and Jon asked for mercy and was refused (F5). I was the one who helped put her on that throne, and I will carry that. But the question for you is what Jon could reasonably expect at that moment. I ask you to find that the killing was justified. The verdict is yours. |
| Tyrion Lannister | 2 | invalid format: the headings must be exactly: Position, Argument, Strongest point against you, Doubt, Closing | ## Position<br><br>I believe the killing was justified, because Daenerys had already used her armies and Drogon against people who had surrendered, had announced she would do the same to other lands, and had refused every lesser check that was tried, though this is my judgement and not proof.<br><br>## Argument<br><br>1. **Daenerys had already shown she would destroy a defeated city, and nothing else in the room could stop her next order.** After the bells rang for surrender, she "kept attacking the city with Drogon" and killed "huge numbers of soldiers and ordinary people" (F2). Grey Worm, "acting on Daenerys's authority," executed Lannister soldiers who had surrendered (F3). Her armies obeyed her, and she "commanded the dragon Drogon, the Unsullied army, and the Dothraki riders" (F1). Drogon had no rival in the world (Series fact). Jon had seen this with his own eyes (F3), so he did not need to imagine what she might do.<br><br>2. **She had announced a wider campaign, and the lesser measures had already failed.** After the battle she called the conquest a liberation and said she would free other lands "in the same way" (F4). I have to be honest that the facts give no timetable for this. Guess: if she carried out that plan with Drogon and the two armies, more cities and more people would likely have died. Before Jon acted, I warned him that she was a danger to others, including his sisters, and he asked her to spare me and to show mercy to those who opposed her. She refused (F5). That is the test of the alternatives. Restraint: Guess, it could not have worked without force against armies that obeyed her (F1), and there is no fact showing how much time he had. Negotiation: tried, and refused (F5). Withdrawing his support: Guess, it would not have removed the Unsullied or the Dothraki, and it would have left Drogon's fire in her hands. Public opposition: Guess, it could not stop Drogon and would probably have drawn more fighting.<br><br>3. **The good she had done is real, but it does not outweigh the danger she posed at that moment, and the cost of the killing must be weighed honestly.** Daenerys freed enslaved people and fought the Army of the Dead, losing much in that war (F8). I weigh those deeds fully, and they show what she once wanted. They do not cancel her orders at King's Landing (F2, F3) or her stated plan (F4). Jon loved her and had sworn her loyalty (F7), so his motive was mixed. His refusal to use his own claim (F7) and his plea for mercy for others (F5) show that protecting people was among his reasons. The costs are real. Guess: killing her may have started a fight over who rules next, and her death may have brought revenge. Those risks are part of Q5, and I do not claim they are small. But the judges must compare them with the harm the facts show she was already doing and planning.<br><br>**Strongest point against you:** Daenerys was killed in a throne room, with no trial, while she was not attacking Jon (F6). Nothing in the facts shows a lawful body was there to try her, and the killing took a ruler's life outside any process (Q3). The judges may fairly say that a prediction of future killing is not enough to justify a murder. The charge also rests on my own word, and I have every reason to want to make up for my failures. I helped raise Daenerys to power (Series fact). I betrayed Varys to her (Series fact). I misjudged her many times, and I may be pushing Jon toward an act I cannot fully justify. Still, the points I rely on are not mine alone: she ordered the killing at King's Landing (F2, F3), announced her wider plan (F4), and refused Jon's plea (F5). Those facts were available to Jon when he acted (E1). My forecasts are guesses, and I label them as such. The judges should weigh the facts, not my guilt.<br><br>## Doubt<br><br>The record does not show how soon Daenerys would have acted on her plan to free other lands (F4), or whether she would have ordered further killings in the near term. If she would not have acted quickly, the urgency that justifies the killing (Q1) would be much weaker.<br><br>## Closing<br><br>Members of the Tribunal, you are not asked whether Daenerys was good. You are asked whether Jon was justified at that moment. Her own soldiers had executed surrendered men (F3). She had burned a surrendered city (F2). She had announced that she would do the same to other lands (F4). Her armies and Drogon obeyed her alone (F1). When her niece's life and the lives of others were at stake, Jon had asked for mercy and been refused (F5). Killing her carried a grave cost, and I do not deny it. I have had to weigh my own failures as well. Still, given what Jon could see, I ask you to find that the killing was justified. The verdict is yours. |
| Grey Worm | 1 | cut off: the answer reached the length limit | ## Position<br>I argue that the killing was NOT JUSTIFIED, because Jon has not shown that more killing was near and certain at that moment, that no lesser step could have stopped it, or that any follower had the right to decide his queen's fate alone and in private.<br><br>## Argument<br>1. Urgency is not shown, and I keep punishment apart from prevention. The killing at King's Landing had already happened when the bells rang for surrender and Daenerys kept attacking (F2). Punishing that is not the same as stopping an attack about to happen. When Jon struck, she was not attacking him (F6). Her public plan to free other lands beyond King's Landing (F4) is a statement of intent, not an attack under way. Whether harm would follow soon is a `Guess`, and the charge sheet does not say whether the attacks on the city were still continuing at that moment. I also weigh her good deeds: she freed enslaved people and lost much fighting the Army of the Dead (F8). Those acts do not cancel F2, and F2 does not erase them. Fear alone is no proof.<br><br>2. The alternatives were never tested. Withdrawing support or opposing her in public: `Guess`, it could work, because Jon's sworn loyalty (F7) gave his support weight. Time is not recorded, so I cannot say there was enough. She controlled Drogon, the Unsullied and the Dothraki (F1). `Guess`, failure would have left her forces intact and the attacks might have continued, which I do not minimize. Restraint or arrest: she was alone with him and not attacking (F6), so restraint was physically possible. `Guess`, it could have failed, with the same costs as above. Negotiation: Jon asked for mercy for Tyrion and for those who opposed her, and as he understood it, she refused (F5). That refusal is real, but refusing one request does not prove she would refuse every other path. The charge sheet |
