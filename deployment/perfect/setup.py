#!/usr/bin/env python3
"""Initialize this local deployment; keep credentials in ignored data/."""
import json
import os
from pathlib import Path
import secrets
import urllib.error
import urllib.parse
import urllib.request

BASE = 'http://127.0.0.1:8097'
DATA = Path(__file__).resolve().parent / 'data'
CREDENTIALS = DATA / 'admin.json'
AUTH = 'MediaBrowser Client="PerfectSetup", Device="Local", DeviceId="perfect-setup", Version="1.0"'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def api(path, payload=None, method=None, token=None):
    headers = {'Authorization': AUTH, 'Content-Type': 'application/json'}
    if token:
        headers['X-Emby-Token'] = token
    body = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    with opener.open(request, timeout=60) as response:
        raw = response.read()
        return json.loads(raw) if raw else None


def login():
    credentials = json.loads(CREDENTIALS.read_text())
    return api('/Users/AuthenticateByName', {
        'Username': credentials['username'], 'Pw': credentials['password']
    })


def main():
    info = api('/System/Info/Public')
    if not info['StartupWizardCompleted']:
        DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not CREDENTIALS.exists():
            fd = os.open(CREDENTIALS, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as stream:
                json.dump({'username': 'admin', 'password': secrets.token_urlsafe(24)}, stream)
        credentials = json.loads(CREDENTIALS.read_text())
        api('/Startup/Configuration', {
            'ServerName': 'Perfect 影视库', 'UICulture': 'zh-CN',
            'MetadataCountryCode': 'CN', 'PreferredMetadataLanguage': 'zh'
        })
        api('/Startup/User')
        # If initialization was interrupted after password creation, authenticate first.
        try:
            login()
        except urllib.error.HTTPError as error:
            if error.code not in (400, 401, 403):
                raise
            api('/Startup/User', {'Name': credentials['username'], 'Password': credentials['password']})
        api('/Startup/RemoteAccess', {'EnableRemoteAccess': False, 'EnableAutomaticPortMapping': False})
        api('/Startup/Complete', {}, method='POST')
    if not CREDENTIALS.exists():
        raise SystemExit('Existing server has no local credentials file; refusing to change its accounts.')
    session = login()
    token = session['AccessToken']
    libraries = api('/Library/VirtualFolders', token=token)
    existing = [entry for entry in libraries if '/media/perfect' in entry.get('Locations', [])]
    if not existing:
        options = {
            'Enabled': True,
            'PathInfos': [{'Path': '/media/perfect'}],
            'EnableRealtimeMonitor': False,
            'EnableInternetProviders': False,
            'SaveLocalMetadata': False,
            'MetadataSavers': [],
            'DisabledLocalMetadataReaders': [],
            'LocalMetadataReaderOrder': ['Nfo'],
            'EnableEmbeddedTitles': False,
            'EnableChapterImageExtraction': False,
            'ExtractChapterImagesDuringLibraryScan': False,
            'EnableTrickplayImageExtraction': False,
            'ExtractTrickplayImagesDuringLibraryScan': False,
            'EnableLUFSScan': False,
            'SaveSubtitlesWithMedia': False,
            'SaveLyricsWithMedia': False,
            'SaveTrickplayWithMedia': False,
            'SubtitleDownloadLanguages': [],
            'AutomaticRefreshIntervalDays': 0,
            'AutomaticallyAddToCollection': False,
            'PreferredMetadataLanguage': 'zh',
            'MetadataCountryCode': 'CN',
            'TypeOptions': [
                {'Type': kind, 'MetadataFetchers': [], 'MetadataFetcherOrder': [],
                 'ImageFetchers': [], 'ImageFetcherOrder': []}
                for kind in ['Movie', 'Series', 'Season', 'Episode', 'BoxSet', 'Person', 'Video']
            ],
        }
        query = urllib.parse.urlencode({'name': 'Perfect 影视库', 'collectionType': 'movies', 'refreshLibrary': 'false'})
        api('/Library/VirtualFolders?' + query, {'LibraryOptions': options}, token=token)
    api('/Library/Refresh', {}, method='POST', token=token)
    print('Library configured; scan requested. Credentials: ' + str(CREDENTIALS))
    print('Open ' + BASE + ' and sign in as admin.')


if __name__ == '__main__':
    main()
