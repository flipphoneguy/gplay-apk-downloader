"""
Device profiles for Google Play API.
Loads full profiles from Aurora Store .properties files.
"""

import os
from pathlib import Path

PROFILES_DIR = Path(__file__).parent / 'profiles'


def load_profile_from_file(filepath):
    """Load a .properties file as dict."""
    profile = {}
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                profile[key] = val
    return profile


def load_all_profiles():
    """Load all profiles from the profiles directory."""
    profiles = {}
    if not PROFILES_DIR.exists():
        return profiles

    for filepath in sorted(PROFILES_DIR.glob('*.properties')):
        profile = load_profile_from_file(filepath)
        name = profile.get('UserReadableName', filepath.stem)
        platforms = profile.get('Platforms', '')

        # Determine architecture
        if 'arm64-v8a' in platforms:
            arch = 'arm64'
        elif 'armeabi-v7a' in platforms:
            arch = 'armv7'
        elif 'x86' in platforms:
            arch = 'x86'
        else:
            arch = 'unknown'

        profiles[filepath.stem] = {
            'name': name,
            'arch': arch,
            'platforms': platforms,
            'profile': profile,
        }

    return profiles


# Load all profiles on module import
ALL_PROFILES = load_all_profiles()

# Separate by architecture
ARM64_PROFILES = [
    (key, data['profile'])
    for key, data in ALL_PROFILES.items()
    if data['arch'] == 'arm64'
]

ARMV7_PROFILES = [
    (key, data['profile'])
    for key, data in ALL_PROFILES.items()
    if data['arch'] == 'armv7'
]

X86_PROFILES = [
    (key, data['profile'])
    for key, data in ALL_PROFILES.items()
    if data['arch'] == 'x86'
]

# Named profile access
GALAXY_S25_ULTRA = ALL_PROFILES.get('B1', {}).get('profile', {})
NOTHING_PHONE_1 = ALL_PROFILES.get('VP', {}).get('profile', {})
REDMI_NOTE_12 = ALL_PROFILES.get('HE', {}).get('profile', {})
XIAOMI_MI_A1 = ALL_PROFILES.get('Fj', {}).get('profile', {})
HUAWEI_MATE_20 = ALL_PROFILES.get('p6', {}).get('profile', {})
REDMI_7 = ALL_PROFILES.get('Hb', {}).get('profile', {})
SAMSUNG_A13_5G = ALL_PROFILES.get('Gj', {}).get('profile', {})
REALME_5_PRO = ALL_PROFILES.get('IV', {}).get('profile', {})

# Priority-ordered profiles (based on testing with restricted apps like Chase)
# These are sorted by reliability with the Aurora dispenser
PRIORITY_ARM64 = ['Pv', 'D2', 'eV', 'iq', 'Fj', 'HE', 'VP', 'Hb', 'p6', 'B1']  # Pixel 9a first
PRIORITY_ARMV7 = ['XK', 'Gj', 'IV', 'Gb']  # Samsung J5 Prime first

def get_priority_profiles(arch='arm64'):
    """Get profiles sorted by priority (most reliable first)."""
    if arch == 'armv7':
        priority_list = PRIORITY_ARMV7
        all_profiles = ARMV7_PROFILES
    else:
        priority_list = PRIORITY_ARM64
        all_profiles = ARM64_PROFILES

    # Build ordered list
    result = []
    seen = set()

    # Add priority profiles first
    for key in priority_list:
        for pkey, profile in all_profiles:
            if pkey == key and pkey not in seen:
                result.append((pkey, profile))
                seen.add(pkey)
                break

    # Add remaining profiles
    for pkey, profile in all_profiles:
        if pkey not in seen:
            result.append((pkey, profile))
            seen.add(pkey)

    return result

# Default profiles
PIXEL_9A = ALL_PROFILES.get('Pv', {}).get('profile', {})
SAMSUNG_F34 = ALL_PROFILES.get('D2', {}).get('profile', {})
XPERIA_5 = ALL_PROFILES.get('eV', {}).get('profile', {})
OPPO_R17 = ALL_PROFILES.get('iq', {}).get('profile', {})
SAMSUNG_J5_PRIME = ALL_PROFILES.get('XK', {}).get('profile', {})

DEFAULT_ARM64_PROFILE = PIXEL_9A if PIXEL_9A else (ARM64_PROFILES[0][1] if ARM64_PROFILES else {})
DEFAULT_ARMV7_PROFILE = SAMSUNG_J5_PRIME if SAMSUNG_J5_PRIME else (ARMV7_PROFILES[0][1] if ARMV7_PROFILES else {})


def get_profile(arch='arm64', profile_name=None):
    """Get a device profile by architecture and optional name."""
    if arch == 'armv7':
        profiles = ARMV7_PROFILES
        default = DEFAULT_ARMV7_PROFILE
    else:
        profiles = ARM64_PROFILES
        default = DEFAULT_ARM64_PROFILE

    if profile_name:
        for name, profile in profiles:
            if name == profile_name:
                return profile

    return default


def get_all_profiles(arch='arm64'):
    """Get all profiles for an architecture."""
    if arch == 'armv7':
        return ARMV7_PROFILES
    return ARM64_PROFILES


def list_profiles():
    """Print all available profiles."""
    print("Available profiles:")
    print("\nARM64 (64-bit):")
    for key, profile in ARM64_PROFILES:
        print(f"  {key}: {profile.get('UserReadableName', 'Unknown')}")

    print("\nARMv7 (32-bit):")
    for key, profile in ARMV7_PROFILES:
        print(f"  {key}: {profile.get('UserReadableName', 'Unknown')}")

    if X86_PROFILES:
        print("\nx86:")
        for key, profile in X86_PROFILES:
            print(f"  {key}: {profile.get('UserReadableName', 'Unknown')}")


if __name__ == '__main__':
    list_profiles()
