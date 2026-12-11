#!/usr/bin/env python3
"""payload.py <out.h> <app.json>: installer constants for a non-phone payload."""
import json, pathlib, re, sys

j = json.loads(pathlib.Path(sys.argv[2]).read_text())
if j.get('kind') != 'payload' or not re.fullmatch(r'[a-z0-9_]{1,23}', j['slug']):
    raise ValueError('expected kind payload and a slug of 1..23 lowercase letters, digits or underscores')
text = '#define APP_PAYLOAD 1\n' + ''.join('#define APP_%s %s\n' % (key.upper(), json.dumps(j[key]))
                                               for key in ('slug', 'name', 'version'))
out = pathlib.Path(sys.argv[1])
if not out.exists() or out.read_text() != text: out.write_text(text)
