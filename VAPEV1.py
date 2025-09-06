#!/usr/bin/env python3
"""
Multi-tool CLI
Features:
 - Send message to a webhook (Discord/webhook URL)
 - IP geolocation lookup (uses ipapi.co)
 - Search a username across platforms (roblox, tiktok, instagram, github, youtube, spotify)
 - Ping an IP or hostname
 - Get Roblox user id and basic status
 - Discord Nitro generator: *REFUSED* for real links. Provides harmless fake/test codes only.

Notes:
 - Some functions use public HTTP endpoints. You may need API keys for higher rate limits.
 - This script is provided for legitimate / educational use. Do not use it for harassment,
   privacy invasion, or illegal activity.
"""

import sys
import requests
import subprocess
import platform
import json
import time
import random
import string
from urllib.parse import quote

# ------------------ Utilities ------------------

HEADERS = {
    'User-Agent': 'MultiTool/1.0 (+https://example.local)'
}


def safe_head(url, timeout=8):
    try:
        r = requests.head(url, headers=HEADERS, allow_redirects=True, timeout=timeout)
        return r.status_code
    except Exception:
        # fallback to GET if HEAD blocked
        try:
            r = requests.get(url, headers=HEADERS, allow_redirects=True, timeout=timeout)
            return r.status_code
        except Exception:
            return None

# ------------------ Webhook Sender ------------------

def send_webhook(url, content=None, username=None, avatar_url=None, embed=None):
    """Send a JSON payload to a webhook URL. Works with generic webhooks and Discord-style webhooks.
    """
    payload = {}
    if content:
        payload['content'] = content
    if username:
        payload['username'] = username
    if avatar_url:
        payload['avatar_url'] = avatar_url
    if embed:
        # Discord expects embeds as a list
        payload['embeds'] = [embed]

    try:
        r = requests.post(url, json=payload, headers=HEADERS, timeout=10)
        return r.status_code, r.text
    except Exception as e:
        return None, str(e)

# ------------------ IP Geolocation ------------------

def ip_lookup(ip_or_host):
    """Uses ipapi.co free endpoint. For production use consider a paid geolocation API and an API key."""
    target = ip_or_host.strip()
    # ipapi supports direct IP queries: https://ipapi.co/<ip>/json/
    url = f'https://ipapi.co/{quote(target)}/json/'
    try:
        r = requests.get(url, headers=HEADERS, timeout=8)
        data = r.json()
        return data
    except Exception as e:
        return {'error': str(e)}

# ------------------ Username Search Across Platforms ------------------

PLATFORM_PATTERNS = {
    'roblox': 'https://www.roblox.com/users/{u}/profile',
    'tiktok': 'https://www.tiktok.com/@{u}',
    'instagram': 'https://www.instagram.com/{u}/',
    'github': 'https://github.com/{u}',
    'youtube_user': 'https://www.youtube.com/user/{u}',
    'youtube_handle': 'https://www.youtube.com/@{u}',
    'spotify': 'https://open.spotify.com/user/{u}',
    # Discord does NOT expose a stable public profile URL by username alone; Discord requires user ID.
}


def search_username(username, platforms=None):
    if platforms is None:
        platforms = list(PLATFORM_PATTERNS.keys())
    results = {}
    for p in platforms:
        if p not in PLATFORM_PATTERNS:
            results[p] = {'error': 'unsupported platform in this script'}
            continue
        url = PLATFORM_PATTERNS[p].format(u=quote(username))
        code = safe_head(url)
        exists = (code == 200)
        results[p] = {'url': url, 'status_code': code, 'exists': exists}
    # Special note about Discord: can't reliably search by username only here.
    results['discord_note'] = 'Discord usernames require discriminator or user ID; public profile search by username is not supported.'
    return results

# ------------------ Ping ------------------

def ping_host(host, count=1, timeout=2):
    system = platform.system().lower()
    if system == 'windows':
        cmd = ['ping', '-n', str(count), '-w', str(timeout * 1000), host]
    else:
        cmd = ['ping', '-c', str(count), '-W', str(timeout), host]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        return r.returncode, r.stdout + r.stderr
    except Exception as e:
        return None, str(e)

# ------------------ Roblox Helper ------------------

def roblox_get_user_id(username):
    """Best-effort: try a couple of Roblox endpoints to find user id from username."""
    username = username.strip()
    # Try legacy endpoint
    try:
        url = f'https://api.roblox.com/users/get-by-username?username={quote(username)}'
        r = requests.get(url, headers=HEADERS, timeout=6)
        j = r.json()
        if 'Id' in j and j['Id']:
            return {'id': j['Id'], 'username': j.get('Username')}
    except Exception:
        pass
    # Try newer users endpoint
    try:
        url = 'https://users.roblox.com/v1/usernames/users'
        payload = {'usernames': [username], 'excludeBannedUsers': False}
        r = requests.post(url, json=payload, headers=HEADERS, timeout=6)
        j = r.json()
        if 'data' in j and len(j['data']) > 0:
            return {'id': j['data'][0].get('id'), 'username': j['data'][0].get('name')}
    except Exception:
        pass
    return {'error': 'user not found or request failed'}


def roblox_check_banned(user_id):
    """Best-effort: Roblox doesn't provide a simple public 'banned' flag in all endpoints.
    We'll try to fetch the user and interpret common signals.
    """
    try:
        url = f'https://users.roblox.com/v1/users/{quote(str(user_id))}'
        r = requests.get(url, headers=HEADERS, timeout=6)
        if r.status_code == 200:
            return {'banned': False, 'raw': r.json()}
        elif r.status_code == 404:
            return {'banned': 'unknown (user not found / may be deleted)'}
        else:
            return {'banned': 'unknown', 'status_code': r.status_code}
    except Exception as e:
        return {'error': str(e)}

# ------------------ Discord Nitro Generator (DECLINED) ------------------

def generate_fake_nitro(count=5):
    """I will NOT help create or distribute real Discord Nitro gift codes or facilitate fraud.
    This function only returns harmless random strings (for testing or placeholder use).
    """
    codes = []
    for _ in range(count):
        # Typical Nitro gift codes are 16-24 chars with letters/numbers; we generate placeholders only
        code = ''.join(random.choices(string.ascii_letters + string.digits + "-_", k=16))
        codes.append(code)
    return codes

# ------------------ CLI Menu ------------------

def menu():
    print('Multi-tool CLI — choose an option:')
    print('1) Send webhook message')
    print('2) IP geolocation lookup')
    print('3) Search username across platforms')
    print('4) Ping host')
    print('5) Get Roblox user id by username')
    print('6) Check Roblox user status (basic)')
    print('7) Generate placeholder (nonfunctional) Discord Nitro-like codes')
    print('0) Exit')

    while True:
        choice = input('> ').strip()
        if choice == '0':
            print('Bye')
            return
        elif choice == '1':
            url = input('Webhook URL: ').strip()
            content = input('Message content (leave blank for none): ').strip() or None
            username = input('Webhook username override (optional): ').strip() or None
            avatar = input('Avatar URL (optional): ').strip() or None
            status, text = send_webhook(url, content=content, username=username, avatar_url=avatar)
            print('Status:', status)
            print(text)
        elif choice == '2':
            ip = input('IP or hostname: ').strip()
            print(json.dumps(ip_lookup(ip), indent=2))
        elif choice == '3':
            uname = input('Username to search: ').strip()
            res = search_username(uname)
            print(json.dumps(res, indent=2))
        elif choice == '4':
            host = input('Host or IP to ping: ').strip()
            cnt = input('Count (default 1): ').strip() or '1'
            code, out = ping_host(host, count=int(cnt))
            print('Return code:', code)
            print(out)
        elif choice == '5':
            uname = input('Roblox username: ').strip()
            print(json.dumps(roblox_get_user_id(uname), indent=2))
        elif choice == '6':
            uid = input('Roblox user id: ').strip()
            print(json.dumps(roblox_check_banned(uid), indent=2))
        elif choice == '7':
            n = input('How many placeholder codes to generate? (default 5): ').strip() or '5'
            codes = generate_fake_nitro(int(n))
            print('Generated placeholder codes (nonfunctional):')
            for c in codes:
                print(c)
            print('\nNote: I cannot help generate or distribute real Discord Nitro gift codes.\n')
        else:
            print('Unknown option')


if __name__ == '__main__':
    menu()
