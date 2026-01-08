import csv
import json
import os
import re
import shutil

def sanitize_filename(name):
    """Remove special characters and spaces from filenames."""
    return re.sub(r'[^\w\-_]', '', name.replace(' ', '_'))

def create_presets_from_csv(csv_file):
    preset_root = "weapon_presets"
    
    # Remove old weapon presets if directory exists
    if os.path.exists(preset_root):
        print(f"Removing existing directory: {preset_root}")
        shutil.rmtree(preset_root)
    
    # Recreate the directory
    os.makedirs(preset_root)
    print(f"Created directory: {preset_root}")

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        
        count = 0
        for row in reader:
            # Filter for Basic skills only
            if row['Skill Type'] != 'Basic':
                continue
            
            # Extract data
            handedness = row['Handedness']
            tier = row['Tier']
            weapon_name = row['Name']
            skill_name = row['Skill']
            min_dmg = row['Min Damage']
            max_dmg = row['Max Damage']
            ignore_armor = row['Ignores Armor %']
            armor_dmg = row['Armor Damage %']
            head_chance = row['Chance to hit head']
            ap_cost = row['AP']
            fatigue_cost = row['Fatigue']
            
            # Determine directory structure
            hand_dir = os.path.join(preset_root, f"{handedness}_hand")
            tier_dir = os.path.join(hand_dir, f"tier_{tier}")
            
            # Create directories
            os.makedirs(tier_dir, exist_ok=True)
            
            # Parse AP and Fatigue
            try:
                ap_val = int(ap_cost)
            except (ValueError, TypeError):
                ap_val = 0
                
            try:
                fatigue_val = int(fatigue_cost)
                # Mastery calc: 25% savings rounded down
                savings = int(fatigue_val * 0.25)
                mastery_val = fatigue_val - savings
            except (ValueError, TypeError):
                fatigue_val = 0
                mastery_val = 0

            # Base Preset Data
            base_preset_data = {
                "Mind": {"value": int(min_dmg)},
                "Maxd": {"value": int(max_dmg)},
                "Ignore": {"value": int(ignore_armor)},
                "ArmorMod": {"value": int(armor_dmg)},
                "action_points": {"value": ap_val},
                "fatigue_cost": {"value": fatigue_val},
                "mastery_fatigue_cost": {"value": mastery_val}
            }
            
            # Add Headchance if present and valid
            if head_chance:
                try:
                    hc_val = int(head_chance)
                    base_preset_data["Headchance"] = {"value": hc_val}
                except ValueError:
                    pass # Empty string or invalid format
            
            # Add TwoHander20 flag for specific skills
            if skill_name in ["Cudgel", "Pound", "Smite", "Overhead Strike"]:
                base_preset_data["TwoHander20"] = {"value": 1}

            # Add Hammer10 flag for 1H Hammers and Polehammer
            if row['Weapon Type'] == 'Hammer':
                if handedness == "1" or weapon_name == "Polehammer":
                    base_preset_data["Hammer10"] = {"value": 1}

            # Add Axe1H flag for 1H Axes
            if row['Weapon Type'] == 'Axe' and handedness == "1":
                base_preset_data["Axe1H"] = {"value": 1}

            # Add SplitMan flag for Split Man skill
            if skill_name == "Split Man":
                base_preset_data["SplitMan"] = {"value": 1}

            # Add R2Throw flag for Throwing weapons
            if row['Weapon Type'] == 'Throwing':
                base_preset_data["R2Throw"] = {"value": 1}

            # Generate variants based on Handedness
            variants = []
            
            if handedness == "1":
                # 1. DoubleGrip=0
                v1 = base_preset_data.copy()
                v1["DoubleGrip"] = {"value": 0}
                variants.append(("_Shield", v1))
                
                # 2. DoubleGrip=1
                v2 = base_preset_data.copy()
                v2["DoubleGrip"] = {"value": 1}
                variants.append(("_DoubleGrip", v2))
                
                # 3. DoubleGrip=1 and Duelist=1 (Only Tier 3)
                if tier == "3":
                    v3 = base_preset_data.copy()
                    v3["DoubleGrip"] = {"value": 1}
                    v3["Duelist"] = {"value": 1}
                    variants.append(("_Duelist", v3))
                    
            else:
                # 2-Handed weapons: just one variant as before
                variants.append(("", base_preset_data))

            for suffix, data in variants:
                # Generate filename
                filename = f"{sanitize_filename(weapon_name)}_{sanitize_filename(skill_name)}{suffix}.json"
                filepath = os.path.join(tier_dir, filename)
                
                # Write to file
                with open(filepath, 'w') as json_file:
                    json.dump(data, json_file, indent=2)
            
            count += len(variants)
            
        print(f"Successfully generated {count} weapon presets in '{preset_root}/'.")

if __name__ == "__main__":
    csv_path = "all_weapons.csv"
    if os.path.exists(csv_path):
        create_presets_from_csv(csv_path)
    else:
        print(f"Error: '{csv_path}' not found.")

