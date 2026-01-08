# Configuration Flags Reference

This file lists all available flags that can be added to `attacker.json` or `defender.json`.
By default, all flags are disabled (value 0). To enable a flag, add it to your configuration file like so:

```json
"DoubleGrip": {
  "value": 1
}
```

## Attacker Flags

| Flag | Description |
|------|-------------|
| DoubleGrip | Only 1Handers are valid for DoubleGrip. Dagger Puncture tests should not be given DoubleGrip. |
| TwoHander20 | Damage +20. Applies to the single target 2Hander attacks Cudgel (Mace), Pound (Flail), Smite (Hammer), Overhead Strike (Long/GreatSword). |
| FlailLash | Gaurantees headshot. Also apply to 3Head Hail special. |
| Flail3Head | 3Head Flail. Returns number of swings rather than number of hits. |
| Flail2HPound | Ignore +10% on body hits and +20% on headshots. Applies to 2H Flail Pound attack. Apply the +20 damage from Pound using the TwoHander20 switch. |
| FlailMastery | Flail Mastery. Will apply an extra 10% armor ignore on headshots for Pound. Does nothing unless Flail2HPound is set. |
| Hammer10 | Guarantees at least 10 hp damage, applies to 1H Hammer and Polehammer. |
| DestroyArmor | Will use Destroy Armor once and then switch to normal attacks. |
| DestroyArmorMastery | Hammer Mastery. Will use Destroy Armor once and then switch to normal attacks. |
| DestroyArmorTwice | Uses Destroy Armor two times instead of 1. Does nothing unless DestroyArmor or DestroyArmorMastery are set. |
| AoE2HHammer | Applies to Shatter, reduces Ignore by 10%. |
| Axe1H | Applies bonus damage to Headshots. Gets negated by SteelBrow. |
| SplitMan | Applies to single target 2HAxe except for Longaxe. |
| AoE2HAxe | Applies to Round Swing and Split in Two (Bardiche), reduces Ignore by 10%. |
| CleaverBleed | 5 bleed damage per bleed tick. |
| CleaverMastery | 10 bleed damage per bleed tick. |
| Decapitate | Cleaver Decapitate. Will use Decapitate for all attacks. |
| SmartDecap50 | Switches from normal Cleaver attacks to Decapitate once opposing hp is <= 50%. |
| SmartDecap33 | Switches from normal Cleaver attacks to Decapitate once opposing hp is <= 33.33%. |
| Shamshir | Shamshir special Gash, acts like Crippling Strikes. |
| ShamshirMastery | Sword Mastery with Gash, 50% reduction to injury threshold instead of 33%. |
| Sword2HSplit | Ignore +5%. Applies to Greatsword Split attack. Does not apply to Overhead or Swing. |
| Puncture | Dagger Puncture. Do not apply Double Grip |
| Deathblow | Qatal special. Ignore +20%. Damage x1.33. Assumes target is always setup for Deathblow value in calculation. |
| Spearwall | Warning: May take a long time to compute against durable targets, considering lowering number of trials. |
| AimedShot | HP Damage +10% for Bows. +5% Armor Ignore. |
| XbowMastery | Ignore +20%. |
| R2Throw | Throwing Mastery for 1 or 2 Range. |
| R3Throw | Throwing Mastery for 3 Range. |
| Scatter | Ranged attacks that hit an unintended target deal 75% damage. |
| CripplingStrikes | |
| Executioner | |
| HeadHunter | Will carry over HH stacks between kills as happens in game. |
| Duelist | All Duelists should also be given DoubleGrip except for Throwing weapons. |
| KillingFrenzy | |
| Fearsome | Will also return # of extra Fearsome checks, which are all attacks that deal 1-14 damage. Assign Attacker Resolve below. |
| Atk_Resolve | Only used if Fearsome is selected. 15% of Resolve is applied as a penalty to defender Resolve during morale checks. (Default: 50) |
| Brute | Headshot damage +15%. |
| Drunkard | Damage +10%. |
| Huge | Damage +10%. |
| Tiny | Damage -15%. |
| Juggler | Headchance +5%. |
| KillerOnTheRun | Headchance +10%. |
| BrokenArm | Damage -50%. Heavy blunt/body. |
| SplitShoulder | Damage -50%. Heavy cutting/body. |
| CutArmSinew | Damage -40%. Light cutting/body. |
| InjuredShoulder | Damage -25%. Light piercing/body. |
| Dazed | Damage -25%. Set this if you want to simulate the attacker always being Dazed. |
| Distracted | Damage -35%. Set this if you want to simulate the attacker always being Distracted (applied by Nomads). |
| Mushrooms | Damage +25%. Set this to simulate a Mushroom enhanced brother. |

## Attacker Race Flags

| Flag | Description |
|------|-------------|
| Young | Damage +15%. |
| Berserker | Damage +20%. |
| BerserkerDay190 | Damage +30%. |
| Warrior | Damage +15%. |
| WarriorDay200 | Damage +25%. |
| Warlord | Damage +35%. |
| WarlordDay200 | Damage +45%. |
| Conqueror | Damage +35%. Monolith. |
| FallenBetrayer | Damage +25%. Watermill. |
| FallenHeroDay100 | Damage +10%. |
| ArmoredZombieDay100 | Damage +10%. |
| BarbKing | Damage +20%. |
| HedgeKnight | Damage +20%. |
| BrigandLeader | Armor Damage + 20%. |
| Ambusher | Ignore * 1.25 |
| Skirmisher | Ignore * 1.25 |
| Overseer | Ignore * 1.1 |
| Wolfrider | Ignore * 1.25 |
| MasterArcher | Ignore * 1.25 |
| FrenziedDirewolf | Damage +20%. |
| UnholdDay90 | Damage +10%. |
| LindwurmDay170 | Damage +10%. |

## Defender Flags

| Flag | Description |
|------|-------------|
| NineLives | |
| Resilient | Reduces Bleeding duration. |
| SteelBrow | |
| Nimble | Will return Nimble% in the output. |
| Forge | Will return expected bonus armor derived from Forge in the output. |
| Indomitable | |
| Wolf_Hyena | +15 armor. |
| LindwurmCloak | +60 armor, -3 Fatigue. |
| AdFurPad | Additional Fur Padding. 33% reduced armor ignoring damage. -2 Fatigue. |
| Boneplate | Absorbs first body hit. -2 Fatigue. |
| HornPlate | Only select against melee attacks. +30 armor, 10% damage reduction. |
| UnholdFurCloak | Only select against range attacks. +10 armor, 20% damage reduction. |
| SerpentSkin | Only select in Handgonne tests. +30 armor, -2 Fatigue, 33% damage reduction. |
| Ironjaw | Reduces injury susceptibility. |
| GloriousEndurance | The Bear's unique trait. Reduces damage by 5% each time you are hit, up to a 25% max reduction. |
| IjirokHeal10 | Ijirok armor passive for one piece. Heals 10 HP at start of player turn. |
| IjirokHeal20 | Ijirok armor passive for both pieces. Heals 20 HP at start of player turn. |
| Ijirok1TurnHeal | Applies Ijirok healing after every attack. |
| Ijirok2TurnHeal | Applies Ijirok healing after every other attack, better simulating 4AP enemies/weapons, or being attacked by multiple enemies per turn. |

## Defender Race Flags

| Flag | Description |
|------|-------------|
| Undead | Immunity to Injury, Bleeding, and Morale. |
| Savant | Immunity to Injury and Morale. |
| SkeletonVsPierce | 50% health damage reduction for Ancient Dead and Alps vs. Daggers, Spears, and Pikes. |
| SkeletonVsJavelin | 75% health damage reduction for Ancient Dead and Alps vs. Javelins. |
| SkeletonVsArrow | 90% health damage reduction for Anciend Dead and Alps vs. Arrows. |
| PossessedUndead | 25% damage reduction. Necromancer buff. |
| FallenBetrayerD | 25% armor damage reduction for Watermill Betrayers. |


