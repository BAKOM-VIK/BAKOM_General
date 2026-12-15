# Usage: python3 -I collect_sheets.py <rooms.tsv> <rooms_dir> <sheets_dir>
# Copies each room's answers.md to <sheets_dir>/reader-<prototype>-<reader>.md. Reports rooms without an answers file.
import sys, os, shutil
rooms_tsv, rooms_dir, sheets_dir = sys.argv[1:4]
os.makedirs(sheets_dir, exist_ok=True)
for line in open(rooms_tsv, encoding='utf-8'):
    if not line.strip(): continue
    room, proto, reader = line.rstrip('\n').split('\t')
    src = os.path.join(rooms_dir, room, 'answers.md')
    if not os.path.isfile(src):
        print('missing', room, proto, reader); continue
    dst = os.path.join(sheets_dir, f'reader-{proto}-{reader}.md')
    shutil.copyfile(src, dst)
    n = sum(1 for l in open(dst, encoding='utf-8', errors='replace') if l.strip())
    extra = sorted(f for f in os.listdir(os.path.join(rooms_dir, room)) if f not in ('answers.md', 'TASK.txt', 'overview.png') and not f.startswith('band-'))
    print('copied', room, '->', os.path.basename(dst), 'lines', n, ('UNEXPECTED FILES: ' + ', '.join(extra)) if extra else '')
