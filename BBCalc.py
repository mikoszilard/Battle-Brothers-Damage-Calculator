#Battle Brothers Damage Calculator Version 1.7.1:
#Welcome. Modify the below values as necessary until you reach the line ----- break.
#The calculator expects you to make smart decisions, such as not giving Xbow Mastery to a Hammer. 
#Written in Python 3.7, earlier versions of Python 3 should work, but Python 2 will not.
#If you wish to cancel an ongoing calculation, use ctrl + c.

#Attacker and Defender presets are provided further down.
#If you wish to use an attacker preset, skip the sections related to attacker settings and go to the attacker preset section.
#If you wish to use a defender preset, skip the sections related to defender settings and go to the defender preset section.

import json
import sys
import os
import argparse
import random
import statistics
import collections
import math

# Argument parser setup
parser = argparse.ArgumentParser(description='Battle Brothers Damage Calculator')
parser.add_argument('--data-returns', default=None, help='Path to Data Returns JSON config file')
parser.add_argument('--attacker', default=None, help='Path to Attacker Stats JSON config file')
parser.add_argument('--defender', default=None, help='Path to Defender Stats JSON config file')
args = parser.parse_args()

def load_config(file_path, config_type):
    if not os.path.exists(file_path):
        print(f"Error: {config_type} config file '{file_path}' not found.")
        sys.exit(1)
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
            
            flat_config = {}
            
            # Helper to flatten nested dictionaries
            def flatten(d):
                for key, value in d.items():
                    if isinstance(value, dict):
                        if "value" in value:
                            # It's a leaf node in our schema: {"Key": {"value": val, "comment": ...}}
                            flat_config[key] = value["value"]
                        else:
                            # It's a category/group: recurse
                            flatten(value)
                    else:
                        # It's a simple key-value pair
                        flat_config[key] = value

            flatten(data)
            return flat_config

    except json.JSONDecodeError as e:
        print(f"Error parsing JSON in '{file_path}': {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading {config_type} config: {e}")
        sys.exit(1)

# Initialize all flags to 0 by default
# This ensures that if they are missing from the JSON config, the script doesn't crash.

# Attacker Flags
attacker_flags = [
    "DoubleGrip", "TwoHander20", "FlailLash", "Flail3Head", "Flail2HPound", "FlailMastery", "Hammer10", 
    "DestroyArmor", "DestroyArmorMastery", "DestroyArmorTwice", "AoE2HHammer", "Axe1H", "SplitMan", 
    "AoE2HAxe", "CleaverBleed", "CleaverMastery", "Decapitate", "SmartDecap50", "SmartDecap33", 
    "Shamshir", "ShamshirMastery", "Sword2HSplit", "Puncture", "Deathblow", "Spearwall", "AimedShot", 
    "XbowMastery", "R2Throw", "R3Throw", "Scatter", "CripplingStrikes", "Executioner", "HeadHunter", 
    "Duelist", "KillingFrenzy", "Fearsome", "Brute", "Drunkard", "Huge", "Tiny", "Juggler", 
    "KillerOnTheRun", "BrokenArm", "SplitShoulder", "CutArmSinew", "InjuredShoulder", "Dazed", 
    "Distracted", "Mushrooms"
]

# Attacker Race Flags
attacker_race_flags = [
    "Young", "Berserker", "BerserkerDay190", "Warrior", "WarriorDay200", "Warlord", "WarlordDay200", 
    "Conqueror", "FallenBetrayer", "FallenHeroDay100", "ArmoredZombieDay100", "BarbKing", "HedgeKnight", 
    "BrigandLeader", "Ambusher", "Skirmisher", "Overseer", "Wolfrider", "MasterArcher", "FrenziedDirewolf", 
    "UnholdDay90", "LindwurmDay170"
]

# Defender Flags
defender_flags = [
    "NineLives", "Resilient", "SteelBrow", "Nimble", "Forge", "Indomitable", "Wolf_Hyena", "LindwurmCloak", 
    "AdFurPad", "Boneplate", "HornPlate", "UnholdFurCloak", "SerpentSkin", "Ironjaw", "GloriousEndurance", 
    "IjirokHeal10", "IjirokHeal20", "Ijirok1TurnHeal", "Ijirok2TurnHeal"
]

# Defender Race Flags
defender_race_flags = [
    "Undead", "Savant", "SkeletonVsPierce", "SkeletonVsJavelin", "SkeletonVsArrow", "PossessedUndead", 
    "FallenBetrayerD"
]

all_flags = attacker_flags + attacker_race_flags + defender_flags + defender_race_flags

for flag in all_flags:
    globals()[flag] = 0

globals()["Atk_Resolve"] = 50 # Default value

# 1. Load Base Configurations
# These files MUST exist for the script to function as they define the defaults.
data_returns_config = load_config('data_returns.json', "Data Returns (Base)")
attacker_config = load_config('attacker.json', "Attacker (Base)")
defender_config = load_config('defender.json', "Defender (Base)")

# Update globals with base configs
globals().update(data_returns_config)
globals().update(attacker_config)
globals().update(defender_config)

# 2. Load Overrides from CLI Arguments
if args.data_returns:
    print(f"Loading Data Returns Override: {args.data_returns}")
    override_config = load_config(args.data_returns, "Data Returns (Override)")
    globals().update(override_config)

if args.attacker:
    print(f"Loading Attacker Override: {args.attacker}")
    override_config = load_config(args.attacker, "Attacker (Override)")
    # We update the 'attacker_config' dict too, so we can check for Presets in it later
    attacker_config.update(override_config) 
    globals().update(override_config)

if args.defender:
    print(f"Loading Defender Override: {args.defender}")
    override_config = load_config(args.defender, "Defender (Override)")
    # We update the 'defender_config' dict too, so we can check for Presets in it later
    defender_config.update(override_config)
    globals().update(override_config)

# 3. Load Presets (from the now consolidated configs)
if "AttackerPresetFile" in attacker_config and attacker_config["AttackerPresetFile"]:
    preset_path = attacker_config["AttackerPresetFile"]
    print(f"Loading Attacker Preset from: {preset_path}")
    if os.path.exists(preset_path):
        attacker_preset_config = load_config(preset_path, "Attacker Preset")
        globals().update(attacker_preset_config)
    else:
        print(f"Warning: Attacker preset file '{preset_path}' not found.")

if "WeaponPresetFile" in attacker_config and attacker_config["WeaponPresetFile"]:
    preset_path = attacker_config["WeaponPresetFile"]
    print(f"Loading Weapon Preset from: {preset_path}")
    if os.path.exists(preset_path):
        weapon_preset_config = load_config(preset_path, "Weapon Preset")
        globals().update(weapon_preset_config)
    else:
        print(f"Warning: Weapon preset file '{preset_path}' not found.")

if "DefenderPresetFile" in defender_config and defender_config["DefenderPresetFile"]:
    preset_path = defender_config["DefenderPresetFile"]
    print(f"Loading Defender Preset from: {preset_path}")
    if os.path.exists(preset_path):
        defender_preset_config = load_config(preset_path, "Defender Preset")
        globals().update(defender_preset_config)
    else:
        print(f"Warning: Defender preset file '{preset_path}' not found.")

# ------------------------------------------------------------------------
# IMPORTANT --- ALL BELOW FIELDS SHOULD NOT BE MODIFIED. --- IMPORTANT
# DO NOT MODIFY BELOW FIELDS UNLESS YOU KNOW WHAT YOU ARE DOING.

#Error Handling
if (Mind == 0 and Maxd == 0) or Mind < 0 or Maxd < 0:
    sys.exit("Damage must be positive.")
if Mind > Maxd:
    sys.exit("Min damage must be <= Max damage.")
if Ignore < 0:
    sys.exit("Ignore must be positive.")
if ArmorMod <= 0:
    sys.exit("Armor damage must be positive.")
if Def_HP <= 0 or Def_Helmet < 0 or Def_Armor < 0:
    sys.exit("Hp and armor must be positive or 0.")
if Def_HP > 500 or Def_Helmet > 500 or Def_Armor > 500:
    sys.exit("Hp and armor must be <= 500.")
if Trials < 2:
    sys.exit("Trials must be >= 2.")

#Base damage modifiers:
if TwoHander20 == 1:
    Mind += 20
    Maxd += 20

#Headchance modifiers:
if Juggler == 1:
    Headchance += 5
if KillerOnTheRun == 1:
    Headchance += 10
if FlailLash == 1:
    Headchance = 100
if Puncture == 1:
    Headchance = 0
Headshotchance = Headchance

#Ignore modifiers:
Ignore = Ignore/100
if Flail2HPound == 1:
    Flail2HBodyshot = Ignore + .1
    Flail2HHeadshot = Ignore + .2
    if FlailMastery == 1:
        Flail2HHeadshot += .1
if Sword2HSplit == 1:
    Ignore += .05
if Deathblow == 1:
    Ignore += .2
if AimedShot == 1:
    Ignore += .05
if XbowMastery == 1:
    Ignore += .2
if Ambusher == 1:
    Ignore *= 1.25
if Skirmisher == 1:
    Ignore *= 1.25
if Overseer == 1:
    Ignore *= 1.1
if Wolfrider == 1:
    Ignore *= 1.25
if MasterArcher == 1:
    Ignore *= 1.25
if Duelist == 1:
    Ignore += .25
if AoE2HHammer == 1:
    Ignore -= .1
if AoE2HAxe == 1:
    Ignore -= .1
if Ignore > 1:
    Ignore = 1

#Armor damage modifiers:
ArmorMod = ArmorMod/100
if BrigandLeader == 1:
    ArmorMod += .2

#Fatigue force negative:
if Fatigue > 0 and Nimble == 1:
    Fatigue *= -1

#Attachment modifiers:
AttachMod = 1
if UnholdFurCloak == 1:
    AttachMod = .8
    Def_Armor += 10
if HornPlate == 1:
    AttachMod = .9
    Def_Armor += 30
if SerpentSkin == 1:
    AttachMod = .66
    Def_Armor += 30
    Fatigue -= 2

if Wolf_Hyena == 1:
    Def_Armor += 15
if LindwurmCloak == 1:
    Def_Armor += 60
    Fatigue -= 3

if AdFurPad == 1:
    AdFurPadMod = .66
    Fatigue -= 2
else: 
    AdFurPadMod = 1

if Boneplate == 1:
    Fatigue -= 2

#Nimble calculation:
Fatigue = min(0, Fatigue + 15)
if Nimble == 1:
    NimbleMod = 1.0 - 0.6 + pow(abs(Fatigue),1.23)*.01
    NimbleMod = min(1,NimbleMod)
else:
    NimbleMod = 1

#Headshot damage modifiers:
HeadMod = 1.5
if SteelBrow == 1:
    HeadMod = 1
else:
    if Brute == 1:
        HeadMod += .15
    if Axe1H == 1:
        HeadMod += .5

#HeadHunter
HHStack = 0

#Fearsome
if Fearsome == 1:
    FearsomeMod = math.floor(min(Atk_Resolve * .15,20))

#Damage modifiers:
DamageMod = 1
if DoubleGrip == 1:
    DamageMod *= 1.25
if Flail3Head == 1:
    DamageMod *= .33
if Deathblow == 1:
    DamageMod *= 1.33
if Spearwall == 1:
    DamageMod *= .5
if R2Throw == 1:
    DamageMod *= 1.3
if R3Throw == 1:
    DamageMod *= 1.2
if Scatter == 1:
    DamageMod *= .75
if KillingFrenzy == 1:
    DamageMod *= 1.25
if Huge == 1:
    DamageMod *= 1.1
if Tiny == 1:
    DamageMod *= .85
if Drunkard == 1:
    DamageMod *= 1.1
if BrokenArm == 1:
    DamageMod *= .5
if SplitShoulder == 1:
    DamageMod *= .5
if CutArmSinew == 1:
    DamageMod *= .6
if InjuredShoulder == 1:
    DamageMod *= .75
if Dazed == 1:
    DamageMod *= .75
if Distracted == 1:
    DamageMod *= .65
if Mushrooms == 1:
    DamageMod *= 1.25
if Young == 1:
    DamageMod *= 1.15
if Berserker == 1:
    DamageMod *= 1.2
if BerserkerDay190 == 1:
    DamageMod *= 1.3
if Warrior == 1:
    DamageMod *= 1.15
if WarriorDay200 == 1:
    DamageMod *= 1.25
if Warlord == 1:
    DamageMod *= 1.35
if WarlordDay200 == 1:
    DamageMod *= 1.45
if Conqueror == 1:
    DamageMod *= 1.35
if FallenBetrayer == 1:
    DamageMod *= 1.25
if FallenHeroDay100 == 1:
    DamageMod *= 1.1
if ArmoredZombieDay100 == 1:
    DamageMod *= 1.1
if BarbKing == 1:
    DamageMod *= 1.2
if HedgeKnight == 1:
    DamageMod *= 1.2
if FrenziedDirewolf == 1:
    DamageMod *= 1.2
if UnholdDay90 == 1:
    DamageMod *= 1.1
if LindwurmDay170 == 1:
    DamageMod *= 1.1

if AimedShot == 1:
    AimedShotMod = 1.1
else:
    AimedShotMod = 1

#Injury rate modifiers:
InjuryMod = 1
if CripplingStrikes == 1:
    InjuryMod *= 0.66
if Shamshir == 1:
    InjuryMod *= 0.66
if ShamshirMastery == 1:
    InjuryMod *= 0.5
if Ironjaw == 1:
    InjuryMod *= 1.25

#Indomitable:
if Indomitable == 1:
    IndomMod = .5
elif PossessedUndead == 1: #This works just like Indom and they will never be both used together, so I put this here instead of writing a new variable.
    IndomMod = .75
else:
    IndomMod = 1

#Racial defense modifier:
if SkeletonVsPierce == 1:
    SkeletonMod = .5
elif SkeletonVsJavelin == 1:
    SkeletonMod = .25
elif SkeletonVsArrow == 1:
    SkeletonMod = .1
else:
    SkeletonMod = 1

#Ijirok:
if IjirokHeal10 == 1:
    IjirokHealing = 10
if IjirokHeal20 == 1:
    IjirokHealing = 20

#Bleeding damage:
BleedDamage = 0
if CleaverBleed == 1:
    BleedDamage = 5
if CleaverMastery == 1:
    BleedDamage = 10
if Indomitable == 1 and BleedDamage > 0:
    BleedDamage = math.floor(BleedDamage / 2)

#Lists for later analysis:
hits_until_death = [] #This list will hold how many hits until death for each iteration.
hits_until_1st_injury = [] #This list will hold how many hits until first injury for each iteration.
hits_until_1st_heavy_injury_chance = [] #This list will hold how many hits until a chance of heavy injury for each iteration.
hits_until_1st_morale = [] #This list will hold how many hits until first morale check for each iteration.
Total_Morale_Checks = [] #This list will hold how many morale checks occur for each iteration.
hits_until_wavering = [] #this list will hold how many hits until morale falls to for each iteration.
hits_until_breaking = [] #this list will hold how many hits until morale falls to breaking for each iteration.
hits_until_fleeing = [] #this list will hold how many hits until morale falls to fleeing for each iteration.
NumberFearsomeProcs = [] #This list will hold number of Fearsome procs for each iteration (only displays if Fearsome is checked).
Forge_bonus_armor = [] #This list will hold the amount of extra armor provided by Forge for each iteration (only displays if Forge is checked).
Total_Ijirok_Healing = [] #This list will hold the amount of total Ijirok healing from the Ijirok armor for each iteration (only displays if Ijirok switches are checked).
hits_until_1st_poison = [] #This list will hold how many hits until first poisoning against Ambushers (only displays if Ambusher is checked).
hits_until_1st_bleed = [] #This list will hold how many hits until first bleed against cleavers (only displays if CleaverBleed or CleaverMastery is checked).


print("-----") #Added for readability. If this annoys you then remove this line.
print("HP = " + str(Def_HP) + ", Helmet = " + str(Def_Helmet) + ", Armor = " + str(Def_Armor))
if Nimble == 1:
    print ("Nimble%: " + str(NimbleMod))

#Begin the simulation.
for i in range(0,Trials): #This will run a number of trials as set above by the trials variable.
    #Stat initialization:
    hp = Def_HP
    helmet = Def_Helmet
    body = Def_Armor   

    #Sets various flags to a default state at the start of each new trial. 
    if HeadHunter == 1:
        Headshotchance = Headchance
    if Boneplate == 1:
        BoneplateMod = 1
    else:
        BoneplateMod = 0
    if NineLives == 1:
        NineLivesMod = 1
    else:
        NineLivesMod = 0
    if SplitMan == 1:
        SplitManHeadFollowUp = 0
        SplitManBodyFollowUp = 0
    if GloriousEndurance:               #The Bear Gladiator trait.
        GloriousEnduranceStacks = 0
    Injury = 0                          #Tracker for when first injury occurs.
    HeavyInjuryChance = 0               #Tracker for when when first chance of heavy injury occurs.
    UseHeadShotInjuryFormula = 0        #Tracker to use headshot injury formula on headshots.
    UseHeadShotInjuryFormulaHeavy = 0   #Tracker to use headshot injury formula on headshots.
    FirstMoraleCheck = 0                #Tracker for when first morale check occurs.
    MoraleChecks = 0                    #Tracker to hold the number of morale checks each iteration.
    Wavering = 0                        #Tracker for when morale drops to Wavering.
    Breaking = 0                        #Tracker for when morale drops to Breaking.
    Fleeing = 0                         #Tracker for when morale drops to Fleeing.
    ResolveMod = 1                      #Tracker for morale check calculations. Will fall to .9 or .8 when morale drops to Wavering/Breaking.
    FearsomeProcs = 0                   #Tracker to hold the number of Fearsome procs each iteration.
    Bleedstack1T = 0                    #Tracker for bleed stacks with one turn remaining.
    Bleedstack2T = 0                    #Tracker for bleed stacks with two turns remaining.
    ForgeSaved = 0                      #Tracker to add the amount of armor gained from Forge for each iteration.
    Poison = 0                          #Tracker for when first poisoning occurs against Ambushers.
    Bleed = 0                           #Tracker for when first bleeding occurs against cleavers.
    IjirokTotalHeal = 0                 #Tracker for amount of Ijirok healing received.

    count = 0 #Number of hits until death. Starts at 0 and goes up after each attack.

    while hp > 0: #Continue looping until death.
        #Check various modifiers that change over the course of one's life. These will be re-checked after each attack.
        #Decapitate:
        if Decapitate == 1:
            DecapMod = 2 - hp / Def_HP
        elif SmartDecap50 == 1 and hp <= Def_HP / 2:
            DecapMod = 2 - hp / Def_HP
        elif SmartDecap33 == 1 and hp <= Def_HP / 3:
            DecapMod = 2 - hp / Def_HP
        else:
            DecapMod = 1
        #Destroy Armor:
        if DestroyArmor == 1 and count == 0:
            DArmorMod = 1.5
        elif DestroyArmor == 1 and count == 1 and DestroyArmorTwice == 1:
            DArmorMod = 1.5
        elif DestroyArmorMastery == 1 and count == 0:    
            DArmorMod = 2
        elif DestroyArmorMastery == 1 and count == 1 and DestroyArmorTwice == 1:
            DArmorMod = 2
        else:
            DArmorMod = 1
        #Battleforged:
        if Forge == 1:
            ForgeMod = 1 - ((helmet + body) *.0005)
            if FallenBetrayerD == 1:
                ForgeMod *= .75
        else:
            ForgeMod = 1
        #Gladiator - The Bear - Glorious Endurance:
        if GloriousEndurance == 1:
            GladMod = max(1 - (.05 * GloriousEnduranceStacks),.75)
        else:
            GladMod = 1
        #Executioner:
        if Injury == 1 and Executioner == 1:
            ExecMod = 1.2
        else:
            ExecMod = 1
        #HeadHunter:
        if HeadHunter == 1:
            if HHStack == 1:
                Headshotchance = 100
            else:
                Headshotchance = Headchance
        #Combining various damage modifiers used in damage calculations:
        HPDamageModifiers = NimbleMod * SkeletonMod * GladMod * IndomMod * DamageMod * ExecMod * AimedShotMod * DecapMod
        ArmorDamageModifiers = ArmorMod * GladMod * IndomMod * DamageMod * ExecMod

        #Begin damage rolls:
        hp_roll = random.randint(Mind,Maxd) #Random roll to determine unmodified hp damage.
        head_roll = random.randint(1,100) #Random roll to determine if hit is a headshot.
        if head_roll <= Headshotchance: #If headshot, do the following code blocks.
            #Headshot Injury Flag -- Headshot injuries use a different formula. This flag will signal later when Injury is checked.
            UseHeadShotInjuryFormula = 1
            UseHeadShotInjuryFormulaHeavy = 1
            #HeadHunter check -- Lose current stack if you had one. Gain stack if you didn't.
            if HeadHunter == 1:
                if HHStack == 0:
                    HHStack = 1
                elif HHStack == 1:
                    HHStack = 0
            #Split Man Flag -- If SplitMan is being used, this will trigger a follow up body hit later in the code.
            if SplitMan == 1:
                SplitManBodyFollowUp = 1
            #2H Flail Check -- Have a higher armor ignoring% on Pound for headshots compared to bodyshots.
            if Flail2HPound == 1:
                Ignore = Flail2HHeadshot

            #Begin damage calculation.    
            #Destroy armor check -- if Destroy Armor special is active do this code block and skip the rest.
            if DArmorMod != 1:
                hp_roll = 10 #DestroyArmor forces hp damage to = 10.
                armor_roll = random.randint(Mind,Maxd) * ArmorDamageModifiers * DArmorMod
                ForgeSaved += armor_roll - armor_roll * ForgeMod
                armor_roll = math.floor(min(helmet,(armor_roll * ForgeMod)))
                helmet -= armor_roll
            #If not DestroyArmor, and no armor is present, apply damage directly to hp. Damage formula still distincts armor ignore vs. non armor ignore despite no armor present.
            elif helmet == 0:
                Non_Ignore_Damage = math.floor(hp_roll * (1 - Ignore) * HPDamageModifiers) #Non armor ignoring side of the damage formula. Gets rounded down.
                Armor_Ignore_Damage = hp_roll * Ignore * HPDamageModifiers #Armor ignoring side of the damage formula.
                hp_roll = math.floor((Armor_Ignore_Damage + Non_Ignore_Damage) * HeadMod) #Adding both sides of the formula together. Applies headshot modifier. Rounds down after.
            #Otherwise (armor is present), do the following.
            else: #Starts by calculating armor damage.
                armor_roll = random.randint(Mind,Maxd) * ArmorDamageModifiers
                ForgeSaved += armor_roll - armor_roll * ForgeMod #Calculate how much armor is saved by Forge.
                armor_roll = math.floor(min(helmet,(armor_roll * ForgeMod))) #Applying Forge, and armor damage cannot exceed current armor.
                helmet -= armor_roll #Armor damage applied to helmet.
                #If the helmet does not get destroyed by the attack, do the following.
                if helmet > 0: #Helmet was not destroyed. We are calculating how much armor ignoring hp damage is dealt.
                    hp_roll = math.floor(max(0,(hp_roll * Ignore * HPDamageModifiers - (helmet * 0.1)) * HeadMod))

                #If the helmet did get destroyed by the attack, do the following to see how much hp damage is dealt.
                else: #Damage is split between armor ignoring damage and non-ignoring damage. Non-ignoring damage cannot be negative but it can be zero.
                    Non_Ignore_Damage = math.floor(max(0,(hp_roll * (1 - Ignore) * HPDamageModifiers - armor_roll)))
                    Armor_Ignore_Damage = hp_roll * Ignore * HPDamageModifiers
                    hp_roll = math.floor((Armor_Ignore_Damage + Non_Ignore_Damage) * HeadMod) #Adding both sides of the formula together. Applies headshot modifier. Rounds down after.
                    
        else: #If not a headshot, do the following. 
            #2H Flail Check -- Have a higher armor ignoring% on Pound for headshots compared to bodyshots.
            if Flail2HPound == 1:
                Ignore = Flail2HBodyshot
            #Split Man Flag -- If SplitMan is being used, this will trigger a follow up head hit later in the code.
            if SplitMan == 1:
                SplitManHeadFollowUp = 1
            #Bone Plates check -- Attack is negated if Boneplates are online, then turns off Boneplates until next trial.
            if BoneplateMod == 1 and Puncture != 1:
                BoneplateMod = 0
                hp_roll = 0
            else:
                if DArmorMod != 1:
                    hp_roll = 10
                    armor_roll = random.randint(Mind,Maxd) * ArmorDamageModifiers * DArmorMod
                    ForgeSaved += armor_roll - armor_roll * ForgeMod
                    armor_roll = math.floor(min(body,(armor_roll * ForgeMod)))
                    body -= armor_roll
                
                elif Puncture == 1: #Puncture ignores armor entirely, including attachments.
                    hp_roll = math.floor(hp_roll * HPDamageModifiers)
                
                elif body == 0: #If no armor is present, do the following.
                    Non_Ignore_Damage = math.floor(hp_roll * (1 - Ignore) * HPDamageModifiers * AttachMod)
                    Armor_Ignore_Damage = hp_roll * Ignore * HPDamageModifiers * AttachMod
                    hp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage)

                else:
                    armor_roll = random.randint(Mind,Maxd) * ArmorDamageModifiers * AttachMod
                    ForgeSaved += armor_roll - armor_roll * ForgeMod
                    armor_roll = math.floor(min(body,(armor_roll * ForgeMod)))
                    body -= armor_roll
                    if body > 0:
                        hp_roll = math.floor(max(0,(hp_roll * Ignore * HPDamageModifiers * AdFurPadMod * AttachMod - (body * 0.1))))
                    else:
                        Non_Ignore_Damage = math.floor(max(0,(hp_roll * (1 - Ignore * AdFurPadMod) * HPDamageModifiers * AttachMod - armor_roll)))
                        Armor_Ignore_Damage = hp_roll * Ignore * HPDamageModifiers * AdFurPadMod * AttachMod
                        hp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage)

        #Apply damage to defender:
        if Hammer10 == 1: #1H Hammer check to do at least 10 hp damage.
            hp_roll = max(hp_roll,10)
        hp -= hp_roll #Reducing defender hp.

        #Gladiator - Bear trait. Add a stack:
        if GloriousEndurance == 1:
            GloriousEnduranceStacks += 1    

        count += 1 #Add +1 to the number of hits taken.
        if count > 500: #This if statement is here to prevent accidental infinite loops with Ijirok armor, or simply any abnormal testing scenario that would take a very long time to compute.
            print("Defender is surviving over 500 attacks, please adjust testing parameters.")
            exit()

        #Injury check:
        if (hp > 0 or NineLivesMod == 1) and Undead != 1 and Savant != 1:
            if Injury == 0:
                if UseHeadShotInjuryFormula == 1: #Use headshot injury formula.
                    InjuryThreshold = 0.3125 * InjuryMod #Base injury rate is 0.25 * 1.25 (headshot) * InjuryMod (Crippling, Shamshir, Ironjaw)
                    if math.floor(hp_roll) >= Def_HP * InjuryThreshold:
                        Injury = 1
                        if Flail3Head == 1:
                            hits_until_1st_injury.append(math.ceil(count/3))
                        else:
                            hits_until_1st_injury.append(count)
                    UseHeadShotInjuryFormula = 0

                else: #Use body injury formula.
                    InjuryThreshold = 0.25 * InjuryMod #Base injury rate is 0.25 * InjuryMod (Crippling, Shamshir, Ironjaw)
                    if math.floor(hp_roll) >= Def_HP * InjuryThreshold:
                        Injury = 1
                        if Flail3Head == 1:
                            hits_until_1st_injury.append(math.ceil(count/3))
                        else:
                            hits_until_1st_injury.append(count)

            #Heavy injury check: Heavy injuries are not guaranteed even when conditions are met, so this is only checking for chance of heavy injury.
            if HeavyInjuryChance == 0:
                if UseHeadShotInjuryFormulaHeavy == 1: #Use headshot heavy injury formula.
                    InjuryThreshold = 0.625 * InjuryMod #Base heavy injury rate is 0.5 * 1.25 (headshot) * InjuryMod (Crippling, Shamshir, Ironjaw)
                    if math.floor(hp_roll) >= Def_HP * InjuryThreshold:
                        HeavyInjuryChance = 1
                        if Flail3Head == 1:
                            hits_until_1st_heavy_injury_chance.append(math.ceil(count/3))
                        else:
                            hits_until_1st_heavy_injury_chance.append(count)
                    UseHeadShotInjuryFormulaHeavy = 0

                else: #Use body heavy injury formula.
                    InjuryThreshold = 0.5 * InjuryMod #Base heavy injury rate is 0.5 * InjuryMod (Crippling, Shamshir, Ironjaw)
                    if math.floor(hp_roll) >= Def_HP * InjuryThreshold:
                        HeavyInjuryChance = 1
                        if Flail3Head == 1:
                            hits_until_1st_heavy_injury_chance.append(math.ceil(count/3))
                        else:
                            hits_until_1st_heavy_injury_chance.append(count)

        #SplitMan secondary hits: The following code block accounts for the extra hit for SplitMan
        if SplitMan == 1:
            #Before calculating damage for the second hit, we need to re-evaluate the value of Forge, Bear trait, and Executioner if they are in play, to account for damage taken by the first hit.
            #Battleforged:
            if Forge == 1:
                ForgeMod = 1 - ((helmet + body) *.0005)
            else:
                ForgeMod = 1
            #Gladiator - The Bear - Glorious Endurance:
            if GloriousEndurance == 1:
                GladMod = max(1 - (.05 * GloriousEnduranceStacks),.75)
            else:
                GladMod = 1
            #Executioner:
            if Injury == 1 and Executioner == 1:
                ExecMod = 1.2
            else:
                ExecMod = 1

            #If SplitMan is active, do the following code block for the bonus body hit if the original hit was a headshot.
            if SplitManBodyFollowUp == 1:
                SplitManBodyFollowUp = 0
                if BoneplateMod == 1:
                    BoneplateMod = 0
                    SMhp_roll = 0
                else:
                    SMhp_roll = random.randint(Mind,Maxd) * .5 #Split Man has a 50% damage modifier.
                    if body == 0:
                        Non_Ignore_Damage = math.floor(SMhp_roll * (1 - Ignore) * HPDamageModifiers * AttachMod)
                        Armor_Ignore_Damage = SMhp_roll * Ignore * HPDamageModifiers * AttachMod
                        SMhp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage)
                    else:
                        SMarmor_roll = random.randint(Mind,Maxd) * .5 * ArmorDamageModifiers * AttachMod
                        ForgeSaved += SMarmor_roll - SMarmor_roll * ForgeMod
                        SMarmor_roll = math.floor(min(body,(SMarmor_roll * ForgeMod)))
                        body -= SMarmor_roll
                        if body > 0:
                            SMhp_roll = math.floor(max(0,(SMhp_roll * Ignore * HPDamageModifiers * AdFurPadMod * AttachMod - (body * 0.1))))
                        else:
                            Non_Ignore_Damage = math.floor(max(0,(SMhp_roll * (1 - Ignore * AdFurPadMod) * HPDamageModifiers * AttachMod - SMarmor_roll)))
                            Armor_Ignore_Damage = SMhp_roll * Ignore * HPDamageModifiers * AdFurPadMod * AttachMod
                            SMhp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage)
                #Applying damage to defender hp.
                hp -= SMhp_roll

            #If SplitMan is active, do the following code block for the bonus head hit if the original hit was a body hit. Split Man secondary hit does not get a headshot bonus.
            if SplitManHeadFollowUp == 1:
                SplitManHeadFollowUp = 0
                SMhp_roll = random.randint(Mind,Maxd) * .5
                if helmet == 0:
                    Non_Ignore_Damage = math.floor(SMhp_roll * (1 - Ignore) * HPDamageModifiers) #Non armor ignoring side of the damage formula. Gets rounded down.
                    Armor_Ignore_Damage = SMhp_roll * Ignore * HPDamageModifiers #Armor ignoring side of the damage formula.
                    SMhp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage) #Adding both sides of the formula together. Applies headshot modifier. Rounds down after.
                else:
                    SMarmor_roll = random.randint(Mind,Maxd) * .5 * ArmorDamageModifiers
                    ForgeSaved += SMarmor_roll - SMarmor_roll * ForgeMod
                    SMarmor_roll = math.floor(min(helmet,(SMarmor_roll * ForgeMod)))
                    helmet -= SMarmor_roll
                    if helmet > 0:
                        SMhp_roll = math.floor(max(0,(SMhp_roll * Ignore * HPDamageModifiers - (helmet * 0.1))))
                    else:
                        Non_Ignore_Damage = math.floor(max(0,(SMhp_roll * (1 - Ignore) * HPDamageModifiers - SMarmor_roll)))
                        Armor_Ignore_Damage = SMhp_roll * Ignore * HPDamageModifiers
                        SMhp_roll = math.floor(Armor_Ignore_Damage + Non_Ignore_Damage) #Adding both sides of the formula together. Applies headshot modifier. Rounds down after.
                #Applying damage to defender hp.
                hp -= SMhp_roll

            #Gladiator - Bear trait check: Add another stack for the Bear to account for the second hit from Split Man
            if GloriousEndurance == 1:
                GloriousEnduranceStacks += 1

        #Morale check:
        if (hp > 0 or NineLivesMod == 1) and Fleeing != 1:
            if Fearsome == 1:
                if Flail3Head != 1 or (Flail3Head == 1 and count % 3 == 1): #Checking weapon and if 3Head only apply 1-14 Fearsome effect on every first hit.
                    if math.floor(hp_roll) > 0 and math.floor(hp_roll) < 15:
                        FearsomeProcs += 1
                    if math.floor(hp_roll) > 0:
                        MoraleChecks += 1
                        resolve_roll = random.randint(1,100) #Random number used to see if we pass/fail morale check.
                        chance_morale_drop = 100 - (((Def_Resolve * ResolveMod) - FearsomeMod) - 40 * (1 - hp/Def_HP)) #Formula for chance of losing morale from damage.
                        if chance_morale_drop < 5: 
                            chance_morale_drop = 5 #Even with sky high Resolve, there's always a minimum 5% chance to drop morale.
                        if resolve_roll <= chance_morale_drop: #If we fail the check, we will fall to Wavering, Breaking, or Fleeing, in that order.
                            if Wavering == 0:
                                Wavering = 1
                                ResolveMod = .9 #Wavering morale gives a -10% Resolve penalty, making us more vulnerable to further drops.
                                if Flail3Head == 1:
                                    hits_until_wavering.append(math.ceil(count/3))
                                else:
                                    hits_until_wavering.append(count) #Return the time until Wavering for later data analysis.
                            elif Breaking == 0:
                                Breaking = 1
                                ResolveMod = .8
                                if Flail3Head == 1:
                                    hits_until_breaking.append(math.ceil(count/3))
                                else:
                                    hits_until_breaking.append(count)
                            elif Fleeing == 0:
                                Fleeing = 1
                                if Flail3Head == 1:
                                    hits_until_fleeing.append(math.ceil(count/3))
                                else:
                                    hits_until_fleeing.append(count)
                else:
                    if Flail3Head == 1 and count % 3 != 1:                  #This block is only run for 3Head's second/third hits.
                        if math.floor(hp_roll) >= 15:
                            MoraleChecks += 1
                            resolve_roll = random.randint(1,100)
                            chance_morale_drop = 100 - (((Def_Resolve * ResolveMod) - FearsomeMod) - 40 * (1 - hp/Def_HP))
                            if chance_morale_drop < 5:
                                chance_morale_drop = 5
                            if resolve_roll <= chance_morale_drop:
                                if Wavering == 0:
                                    Wavering = 1
                                    ResolveMod = .9
                                    hits_until_wavering.append(math.ceil(count/3))
                                elif Breaking == 0:
                                    Breaking = 1
                                    ResolveMod = .8
                                    hits_until_breaking.append(math.ceil(count/3))
                                elif Fleeing == 0:
                                    Fleeing = 1
                                    hits_until_fleeing.append(math.ceil(count/3))

                if SplitMan == 1:                                           #Split Man block. Split Man doesn't get the 1-14 Fearsome effect.
                    if math.floor(SMhp_roll) >= 15:
                        MoraleChecks += 1
                        resolve_roll = random.randint(1,100)
                        chance_morale_drop = 100 - (((Def_Resolve * ResolveMod) - FearsomeMod) - 40 * (1 - hp/Def_HP))
                        if chance_morale_drop < 5:
                            chance_morale_drop = 5
                        if resolve_roll <= chance_morale_drop:
                            if Wavering == 0:
                                Wavering = 1
                                ResolveMod = .9
                                hits_until_wavering.append(count)
                            elif Breaking == 0:
                                Breaking = 1
                                ResolveMod = .8
                                hits_until_breaking.append(count)
                            elif Fleeing == 0:
                                Fleeing = 1
                                hits_until_fleeing.append(count)
            else:
                if math.floor(hp_roll) >= 15: #Rehash of prior code blocks but without Fearsome.
                    MoraleChecks += 1
                    resolve_roll = random.randint(1,100)
                    chance_morale_drop = 100 - ((Def_Resolve * ResolveMod) - 40 * (1 - hp/Def_HP))
                    if chance_morale_drop < 5:
                        chance_morale_drop = 5
                    if resolve_roll <= chance_morale_drop:
                        if Wavering == 0:
                            Wavering = 1
                            ResolveMod = .9
                            if Flail3Head == 1:
                                hits_until_wavering.append(math.ceil(count/3))
                            else:
                                hits_until_wavering.append(count)
                        elif Breaking == 0:
                            Breaking = 1
                            ResolveMod = .8
                            if Flail3Head == 1:
                                hits_until_breaking.append(math.ceil(count/3))
                            else:
                                hits_until_breaking.append(count)
                        elif Fleeing == 0:
                            Fleeing = 1
                            if Flail3Head == 1:
                                hits_until_fleeing.append(math.ceil(count/3))
                            else:
                                hits_until_fleeing.append(count)
                if SplitMan == 1:
                    if math.floor(SMhp_roll) >= 15:
                        MoraleChecks += 1
                        resolve_roll = random.randint(1,100)
                        chance_morale_drop = 100 - ((Def_Resolve * ResolveMod) - 40 * (1 - hp/Def_HP))
                        if chance_morale_drop < 5:
                            chance_morale_drop = 5
                        if resolve_roll <= chance_morale_drop:
                            if Wavering == 0:
                                Wavering = 1
                                ResolveMod = .9
                                hits_until_wavering.append(count)
                            elif Breaking == 0:
                                Breaking = 1
                                ResolveMod = .8
                                hits_until_breaking.append(count)
                            elif Fleeing == 0:
                                Fleeing = 1
                                hits_until_fleeing.append(count)

        if FirstMoraleCheck == 0:
            if Fearsome == 1:
                if Flail3Head != 1 or (Flail3Head == 1 and count % 3 == 1): #Checking weapon and if 3Head only apply 1-14 Fearsome effect on every first hit.
                    if math.floor(hp_roll) > 0:
                        FirstMoraleCheck = 1
                        if Flail3Head == 1:
                            hits_until_1st_morale.append(math.ceil(count/3))
                        else:
                            hits_until_1st_morale.append(count)
            else:
                if math.floor(hp_roll) >= 15:
                    FirstMoraleCheck = 1
                    if Flail3Head == 1:
                        hits_until_1st_morale.append(math.ceil(count/3))
                    else:
                        hits_until_1st_morale.append(count)
            if FirstMoraleCheck == 0 and SplitMan == 1:
                if math.floor(SMhp_roll) >= 15:
                    FirstMoraleCheck = 1
                    hits_until_1st_morale.append(count)

        #Ijirok armor check:
        if (hp > 0 or NineLivesMod == 1) and (IjirokHeal10 == 1 or IjirokHeal20 == 1):
            if Ijirok1TurnHeal == 1:                        #Block to apply healing after every attack.
                hp = hp + IjirokHealing                     #Applying Healing
                IjirokTotalHeal += IjirokHealing            #Tracking HP Healed for later analysis.
                if hp > Def_HP:                             #Block to ensure HP doesn't exceed max.
                    IjirokTotalHeal -= (hp - Def_HP)
                    hp = Def_HP
            elif Ijirok2TurnHeal == 1:                      #Block to apply healing every other attack.
                if count % 2 == 0:
                    hp = hp + IjirokHealing
                    IjirokTotalHeal += IjirokHealing
                    if hp > Def_HP:
                        IjirokTotalHeal -= (hp - Def_HP)
                        hp = Def_HP

        #Bleeding check:
        if (CleaverBleed == 1 or CleaverMastery == 1) and Undead != 1:
            #If damage taken >= 6 and Decapitate isn't in play, then apply a 2 turn bleed stack.
            if hp > 0 or NineLivesMod == 1:
                if math.floor(hp_roll) >= 6 and DecapMod == 1 and Decapitate != 1:
                    Bleedstack2T += 1
                    #Track fist instance of bleed for later data return.
                    if Bleed == 0:
                        Bleed = 1
                        hits_until_1st_bleed.append(count)
                #Every two attacks (1 turn for Cleavers), apply bleed damage based on current bleed stacks.
                #If Resilient, 2 turn bleed stacks apply damage and then are removed. Otherwise 2 turn bleed stacks apply damage and convert into 1 turn bleed stacks.
                if count % 2 == 0:
                    if Resilient == 1:
                        hp -= BleedDamage * Bleedstack2T
                        Bleedstack2T = 0
                    else:
                        hp -= BleedDamage * Bleedstack1T
                        Bleedstack1T = Bleedstack2T
                        hp -= BleedDamage * Bleedstack2T
                        Bleedstack2T = 0

        #Poison check:
        if Ambusher == 1:
            if Poison == 0:
                if math.floor(hp_roll) >= 6:
                    Poison = 1
                    hits_until_1st_poison.append(count)

        #If death occurs, check for NineLives and otherwise add the hitcount to the list for later analysis and start the next trial.
        if hp <= 0: 
            if NineLivesMod == 1:
                hp = random.randint(11,15)
                NineLivesMod = 0
                Bleedstack1T = 0
                Bleedstack2T = 0
            else:
                if Forge == 1:
                    Forge_bonus_armor.append(ForgeSaved)
                if (IjirokHeal10 == 1 or IjirokHeal20 == 1) and (Ijirok1TurnHeal == 1 or Ijirok2TurnHeal == 1):
                    Total_Ijirok_Healing.append(IjirokTotalHeal)
                if Fearsome == 1:
                    NumberFearsomeProcs.append(FearsomeProcs)
                if Flail3Head == 1:
                    hits_until_death.append(math.ceil(count/3))
                    #hits_until_death.append(math.ceil(count/3))
                else:
                    hits_until_death.append(count)
                Total_Morale_Checks.append(MoraleChecks)
                #Check if the following trackers were hit and if not, append the time until death to their lists for later analysis instead of having an empty data point.
                if Injury == 0:
                    if Flail3Head == 1:
                        hits_until_1st_injury.append(math.ceil(count/3))
                    else:
                        hits_until_1st_injury.append(count)
                if HeavyInjuryChance == 0:
                    if Flail3Head == 1:
                        hits_until_1st_heavy_injury_chance.append(math.ceil(count/3))
                    else:
                        hits_until_1st_heavy_injury_chance.append(count)
                if Wavering == 0:
                    if Flail3Head == 1:
                        hits_until_wavering.append(math.ceil(count/3))
                    else:
                        hits_until_wavering.append(count)
                if Breaking == 0:
                    if Flail3Head == 1:
                        hits_until_breaking.append(math.ceil(count/3))
                    else:
                        hits_until_breaking.append(count)
                if Fleeing == 0:
                    if Flail3Head == 1:
                        hits_until_fleeing.append(math.ceil(count/3))
                    else:
                        hits_until_fleeing.append(count)

#Analysis on data collection:
HitsToDeath = statistics.mean(hits_until_death)
StDev = statistics.stdev(hits_until_death)
hits_until_death.sort()
HitsToDeathCounter = collections.Counter(hits_until_death)
HitsToDeathPercent = [(i,HitsToDeathCounter[i]/len(hits_until_death)*100) for i in HitsToDeathCounter]
if Undead != 1 and Savant != 1:
    if len(hits_until_1st_injury) != 0:
        hits_to_injure = statistics.mean(hits_until_1st_injury)
        hits_until_1st_injury.sort()
        HitsToInjureCounter = collections.Counter(hits_until_1st_injury)
        HitsToInjurePercent = [(i,HitsToInjureCounter[i]/len(hits_until_death)*100) for i in HitsToInjureCounter]
    if len(hits_until_1st_heavy_injury_chance) != 0:
        hits_to_1st_heavy_injury_chance = statistics.mean(hits_until_1st_heavy_injury_chance)
        hits_until_1st_heavy_injury_chance.sort()
        HitsToHeavyInjuryChanceCounter = collections.Counter(hits_until_1st_heavy_injury_chance)
        HitsToHeavyInjuryChancePercent = [(i,HitsToHeavyInjuryChanceCounter[i]/len(hits_until_death)*100) for i in HitsToHeavyInjuryChanceCounter]
    if len(hits_until_1st_morale) != 0:
        hits_to_morale = statistics.mean(hits_until_1st_morale)
        hits_until_1st_morale.sort()
        HitsToMoraleCounter = collections.Counter(hits_until_1st_morale)
        HitsToMoralePercent = [(i,HitsToMoraleCounter[i]/len(hits_until_death)*100) for i in HitsToMoraleCounter]
    if len(Total_Morale_Checks) != 0:
        AvgNumberMoraleChecks = statistics.mean(Total_Morale_Checks)
    if len(hits_until_wavering) != 0:
        hits_to_wavering = statistics.mean(hits_until_wavering)
        hits_until_wavering.sort()
        HitsToWaveringCounter = collections.Counter(hits_until_wavering)
        HitsToWaveringPercent = [(i,HitsToWaveringCounter[i]/len(hits_until_death)*100) for i in HitsToWaveringCounter]
    if len(hits_until_breaking) != 0:
        hits_to_breaking = statistics.mean(hits_until_breaking)
        hits_until_breaking.sort()
        HitsToBreakingCounter = collections.Counter(hits_until_breaking)
        HitsToBreakingPercent = [(i,HitsToBreakingCounter[i]/len(hits_until_death)*100) for i in HitsToBreakingCounter]
    if len(hits_until_fleeing) != 0:
        hits_to_fleeing = statistics.mean(hits_until_fleeing)
        hits_until_fleeing.sort()
        HitsToFleeingCounter = collections.Counter(hits_until_fleeing)
        HitsToFleeingPercent = [(i,HitsToFleeingCounter[i]/len(hits_until_death)*100) for i in HitsToFleeingCounter]
    if Fearsome == 1:
        AvgFearsomeProcs = statistics.mean(NumberFearsomeProcs)
if Forge == 1:
    if len(Forge_bonus_armor) != 0:
        AvgForgeArmor = statistics.mean(Forge_bonus_armor)
if (IjirokHeal10 == 1 or IjirokHeal20 == 1) and (Ijirok1TurnHeal == 1 or Ijirok2TurnHeal == 1):
    if len(Total_Ijirok_Healing) != 0:
        AvgIjirokHealing = statistics.mean(Total_Ijirok_Healing)
if Ambusher == 1:
    if len(hits_until_1st_poison) != 0:
        hits_to_posion = statistics.mean(hits_until_1st_poison)
if (CleaverBleed == 1 or CleaverMastery == 1):
    if len(hits_until_1st_bleed) != 0:
        hits_to_bleed = statistics.mean(hits_until_1st_bleed)

#Results:
if DeathMean == 1:
    print("Death in " + str(HitsToDeath) + " hits on average.")
if DeathStDev == 1:
    print("StDev: " + str(StDev))
if DeathPercent == 1:
    print("% Hits to die: " + str(HitsToDeathPercent))

if Undead != 1 and Savant != 1:

    #Injury Data Return
    if hits_to_injure >= HitsToDeath:
        if InjuryMean == 1 or InjuryPercent == 1:
            print("No chance of injury.")
    else:        
        if InjuryMean == 1:
            print("First injury in " + str(hits_to_injure) + " hits on average.")
        if InjuryPercent == 1:
            print("% First injury in: " + str(HitsToInjurePercent))
    if hits_to_1st_heavy_injury_chance >= HitsToDeath:
        if HeavyInjuryMean == 1 or HeavyInjuryPercent == 1:
            print("No chance of heavy injury.")
    else:
        if HeavyInjuryMean == 1:
            print("Chance of first heavy injury in " + str(hits_to_1st_heavy_injury_chance) + " hits on average.")
        if HeavyInjuryPercent == 1:
            print("% First heavy injury chance in: " + str(HitsToHeavyInjuryChancePercent))
    
    #Morale Data Return
    if MoraleChecksTotal == 1:
        if len(Total_Morale_Checks) != 0:
            print (str(AvgNumberMoraleChecks) + " Morale checks before death on average.")
    if len(hits_until_1st_morale) != 0:
        if MoraleMean == 1:
            print("First morale check in " + str(hits_to_morale) + " hits on average.")
        if MoralePercent == 1:
            print("% First morale check in: " + str(HitsToMoralePercent))
    
    #Wavering
    if hits_to_wavering >= HitsToDeath:
        if MoraleDropsMean or MoraleDropsPercent == 1:
            print("Cannot fall to Wavering morale prior to death.")
    else:
        if MoraleDropsMean == 1:
            print("Wavering morale (or death) in " + str(hits_to_wavering) + " hits on average.")
        if MoraleDropsPercent == 1:
            print("% Wavering morale (or death) in: " + str(HitsToWaveringPercent))
    
    #Breaking
    if hits_to_breaking >= HitsToDeath:
        if MoraleDropsMean or MoraleDropsPercent == 1:
            print("Cannot fall to Breaking morale prior to death.")
    else:
        if MoraleDropsMean == 1:
            print("Breaking morale (or death) in " + str(hits_to_breaking) + " hits on average.")
        if MoraleDropsPercent == 1:
            print("% Breaking morale (or death) in: " + str(HitsToBreakingPercent))
    
    #Fleeing
    if hits_to_fleeing >= HitsToDeath:
        if MoraleDropsMean or MoraleDropsPercent == 1:
            print("Cannot fall to Fleeing morale prior to death.")
    else:
        if MoraleDropsMean == 1:
            print("Fleeing morale (or death) in " + str(hits_to_fleeing) + " hits on average.")
        if MoraleDropsPercent == 1:
            print("% Fleeing morale (or death) in: " + str(HitsToFleeingPercent))
    #Fearsome
    if Fearsome == 1:
        print (str(AvgFearsomeProcs) + " extra morale checks from Fearsome's 1-14 damage effect on average.")

if Forge == 1:
    print(str(AvgForgeArmor) + " bonus armor from Forge on average.")
if (IjirokHeal10 == 1 or IjirokHeal20 == 1) and (Ijirok1TurnHeal == 1 or Ijirok2TurnHeal == 1):
    print(str(AvgIjirokHealing) + " HP healed by Ijirok armor on average.")
if (Ambusher == 1 and len(hits_until_1st_poison) != 0):
    print("First poison in " + str(hits_to_posion) + " hits on average.")
if (CleaverBleed == 1 or CleaverMastery == 1 and len(hits_until_1st_bleed) != 0):
    print("First bleed in " + str(hits_to_bleed) + " hits on average.")
print("-----") #Added for readability. If this annoys you then remove this line.

#CREDITS:
#Author: turtle225
#Contact: turtl225e@gmail.com
#Copyright 2019, turtle225. All rights reserved.
#Special Thanks:
#-- Abel (aka) Villain Joueur: For grabbing the damage formula out of the game code, writing the damage page on the wiki, and for helping me with many questions along the way.
#-- Osgboy: For making a web-app gui version of the calculator making it much more user friendly and accessible to people. Located here: https://osgboy.pythonanywhere.com/
#-- Wall (aka) Wlira: For helping me with some questions along the way and having an existing calculator for me to test against.
#-- You: If you are using the calculator, thank you! If you find any bugs or have feedback/questions/suggestions, you can usually find me on the Steam forums or send me an email.
#-- Overhype: For making an amazing game for us to play.

#History:
#Version 1.0.0 (12/24/2019)
#-- First released on Github.
#Version 1.0.1 (12/24/2019)
#-- Added Barbarian King, Brigand Leader, and Hedge Knight.
#Version 1.0.2 (12/25/2019)
#-- Added error handling.
#Version 1.0.3 (12/26/2019)
#-- Added 3HeadFlail unique Fearsome logic, and made 3Head results divided by 3 to show number of swings rather than hits.
#Version 1.1.0 (12/26/2019)
#-- Added defender presets.
#Version 1.1.1 (12/27/2019)
#-- Fixed an inconsistency where sometimes SteelBrow was called Steelbrow which caused it to not work properly.
#-- Fixed a typo on the Footman preset.
#Version 1.2.0 (12/28/2019)
#-- Added attacker presets.
#Version 1.2.1 (1/21/2020)
#-- Changed rounding logic to always round damage down after in game evidence suggested this was the case.
#Version 1.3.0 (2/6/2020)
#-- Added in headshot injury formula logic which is different than body injury logic.
#-- Added sorting to the return of %chance of death by hit so that it ascends from low to high instead of coming out randomly.
#-- Added in ability to return %chance of injury and morale by hit. 
#-- Added a tracker that checks for the first chance of receiving a heavy injury. 
#-- Added options to adjust the verbosity of the data returned to allow the user to easily choose what gets output.
#Version 1.3.1 (2/19/2020)
#-- Reworked Destroy Armor logic to make the results it provides more useful to the user.
#-- Destroy Armor will now be used once or twice and then switch to normal attacks, rather then checking armor levels like it used to.
#Version 1.3.2 (3/16/2020)
#-- Fixed an error in order of calculations for Goblin Overseer which incorrectly had his Ignore% at 75% instead of the correct 77% (Thanks Abel).
#-- Fixed an error with AimedShot where it provided bonus damage against hp and armor when it should only boost against hp (Thanks Abel).
#-- Added logic for Indomitable halving Bleed damage whereas before it wasn't doing so.
#-- Added option for Puncture tests.
#-- Added option for ranged shots that scatter into unintended targets.
#Version 1.3.3 (4/11/2020)
#-- Added logic to return the average amount of armor gained when using Forge.
#-- Added logic to return time of first poisoning against Ambushers.
#Version 1.3.4 (4/13/2020)
#-- Added option to give 2HFlails their +10% Ignore on single target attacks (thank you Andre27 for pointing this out).
#-- Added option to give 2HSwords their +5% Ignore on their Split attack (thank you Andre27 for pointing this out).
#-- Added Flail2HIgnore to the Orc Berserker preset.
#Version 1.5.0 (8/13/2020)
#-- Updated calculator with Blazing Deserts changes, see below for details.
#-- Reworked HeadHunter for Blazing Deserts change.
#-- Also removed HH option to not count stacks between kills as it doesn't make sense to calculate that way.
#-- Adjusted Nine Lives to clear existing Bleed stacks when it procs.
#-- Added ShamshirMastery to account for new logic with Sword Mastery.
#-- Adjusted injury logic to account for new Shamshir Mastery.
#-- Added The Bear's unique perk - Glorious Endurance.
#-- Changed Dazed to -25% damage instead of -35% damage.
#-- Changed Mushrooms to +25% damage global instead of its previous effect.
#-- Added Distracted effect that is applied by Nomads.
#-- Changed Ambusher ignore modifier to 1.25 (down from 1.4).
#-- Changed Ambusher presets to use a 30-50 Boondock Bow (up from 25-40).
#-- Removed AmbusherDay200 entry.
#-- Added Qatal special - Deathblow.
#-- Changed Fallen Hero preset to use a Greataxe instead of Winged Mace to demonstrate their most threatening loadout.
#-- Changed Sergeant preset to use a Winged Mace instead of Warhammer to make him more neutral to his loadout options.
#-- Added 4 new attacker presets and 4 new defender presets.
#-- Changed Billhook preset as per Billhook nerf.
#Version 1.5.1 (9/4/2020)
#-- Updated Conscript preset as per nerf to 55 HP.
#Version 1.5.2 (9/28/2020)
#-- Added Ironjaw option and logic.
#Version 1.5.3 (11/5/2020)
#-- Fixed inaccuracies with the Crypt Cleaver preset where I hadn't realized it had gotten nerfed in Blazing Deserts.
#Version 1.5.5 (1/30/2021)
#-- Changed attachments to automatically apply +Armor and -Fatigue, as per recent attachment changes.
#-- Added Wolf/Hyena, Lindwurm, and Serpent attachments as additional options.
#-- Changed Nimble with Bone Plate defender preset to use Padded Leather (80) so that it can still be at -15 after Bone Plate nerf.
#Version 1.6 (7/17/2021)
#-- Added feature to track/return the time it takes for morale to drop to Wavering, Breaking, and Fleeing.
#-- Added switches at the top to turn on or off the data returns for morale related data.
#-- Added Fearsome logic for morale check calculations.
#-- Added Atk_Resolve and Def_Resolve fields for use in morale calculations.
#-- Added Attacker and Defender Resolve to appropriate presets.
#-- Updated Lindwurms to have 35% armor ignore after they were "nerfed" from 40% after a game bug was fixed (where they had been doing 0% prior).
#-- Added logic to a few code blocks to prevent them from running reduntantly (ie checking for injury when already injured) to improve efficiency slightly.
#-- Added logic to a few code blocks to prevent them from running reduntantly (ie checking for injury on the turn a target dies) to improve efficiency slightly.
#Version 1.6.1 (3/10/2022) - Of Flesh and Faith DLC release.
#-- Added new 2HFlail logic as per the change where Pound does +10% ignore on headshots (and +20% with Flail Mastery)
#-- Changed Flail2HIgnore swtich to Flail2HPound and also added FlailMastery switch.
#-- Changed Nine Lives to retrun 11-15 hp, up from 5-10.
#-- Changed Handgonne attacker preset to have 90% armor damage, down from 100%.
#-- Changed R2Throw (two range Throwing) switch to deal +30% damage, down from +40%.
#-- Adjusted Fearsome to the new formula of (Resolve - 10) * 20%
#-- Added +5% armor ignore to Aimed Shot (this is not a new game change, just something I never realized before).
#Version 1.6.2 (3/14/2022)
#-- Adjusted Orc Berserker preset for new buff to Berserk Chain to 50-100, up from 40-100.
#Version 1.6.3 (4/11/2022)
#-- Fixed a bug with Forge + Split Man interaction where having low armor with Forge was giving much better survivability than it should have been against Split man.
#Version 1.6.4 (6/27/2023)
#-- Added a tracker that returns the average hits until first bleed proc for cleaver tests.
#Version 1.6.5 (8/7/2024)
#-- Fixed a error/break when Split Man, Boneplates, and Morale Checks were all enabled. (Thank you to Osgboy for pointing this out).
#Version 1.6.6 (8/22/2024)
#-- Fixed some presets that were incorrect due to either human error on my part, or it became outdated from a change in the game that I had missed. See below.
#-- Defender presets:
#---- Raider: HP Updated to 75 (was 70).
#---- Reaver: HP Updated to 120 (was 80).
#---- Knight: HP updated to 135 (was 125).
#---- Officer: HP updated to 110 (was 100).
#---- Sergeant: Added Resilient perk.
#---- Brigand Leader: Body armor changed from 230 to 210. (Leaders cannot spawn with 230 body armor so switching to Reinforced Hauberk at 210).
#---- SwordMaster: helmet changed from 70 to 80. Total fatigue (for Nimble) to 16 from 15. (Swordmasters cannot spawn with 70/-3 Duelist Hat so switching to Mail Coif at 80/-4).
#-- Attacker presets:
#---- Warcythe: Armor% changed to 105% (was 104%). Used in Ancient Dead preset. (Note - Ingame tooltip incorrectly displays 104%).
#---- Warbow: Armor% changed to 60% (was 65%). Used in Master Archer preset.
#---- Lindwurm: armor% changed to 150% (was 140%). Used in Lindwurm preset.
#-- Fixed an oversight where BonePlates attachment was blocking a hit against Puncture tests when it shouldn't be able to.
#Version 1.6.7 (10/1/2024)
#-- Added logic and switches for Ijirok armor tests.
#-- Added a condition for the code to terminate if a defender is surviving over 500 attacks.
#Version 1.7.0 (3/20/2025)
#-- Readjusted Split Man calculations to match recent bug fix in game where it previously did not account for offensive damage modifiers.
#---- This means that the second hit can now use offensive modifiers like Executioner, Huge, Orc bonuses, etc.
#-- Added logic to update Forge, Glorious Endurance trait (Bear), and Executioner before rolling the damage of the second hit of Split Man.
#---- This means that Executioner can turn online before the second hit calculates. Forge gets weaker before the second hit. Bear gets tankier before second hit.
#-- Recoded the Injury Check section to be much more concise (Thank you Osgboy for suggestion/advice).
#-- Changed injury multiplier for Crippling Strikes and Shamshir (without Mastery) to .66 to match how it is in game (previously was using 2/3).
#-- Fixed an oversight with all sub-variants of the calculator where they could return injury rates that were faster than reality in circumstances where the enemy could get their first injury on the same hit where they die. The main BBCalc.py did not have this problem.
#-- Adjusted Fearsome formula to use 15% of Resolve instead of 20% of (Resolve - 10) to account for recent change in game.
#-- Adjusted Ancient Dead and Fallen Hero preset Atk_Resolve values as they were increased in game to counter-act the Fearsome formula nerf.
#Version 1.7.1 (3/31/2025)
#-- Improved the accuracy of when the damage formula rounds damage (Thank you Calandro), to accurately match the game.
#---- The damage formula splits ignore and non-ignore damage regardless of whether armor is present or not. The non-ignore part rounds down before adding into the ignore part. The calculator was previously missing this extra instance of rounding.
#---- Armor rounding occurs (rounds down) before the 10% remaining armor value is calculated. Previosly the calculator was not rounding the armor damage down until the end of the formula.
#---- The impact of these changes is minor, but the result is that defenders do slightly better than before. Effect less noticeable on strong attackers.
#-- Recoded parts of the damage calculation sections of the code to try and be more efficient.
#---- Combined various hp and armor damage modifiers into two variables instead of writing each as their own variable repeatedly in the code.
#-- Reworked how 3Head Flail data is tracked to return the number of swings rather than tracking by each individual sub-hit. So instead of showing .33|.66|1 hits to kill, these would all be rounded up to 1.
#---- Tracking by sub-hit skewed the averages down and made the weapon look stronger (Thank you smr_rst). Realistically it does not matter if you kill in a sub-hit but rather how many total swings it takes. 
#-- Added a AoE 2HHammer switch to the weapon options.
