"""art/icons/all/ids.json -> src/shared/Icons.luau"""
import json, os
r = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ids = json.load(open(r + '/art/icons/all/ids.json'))
extra = dict(close=138594950216637, check=97300171767277, lock=82315964607668, settings=114670888213710, back=105966359472936, star=96374270260066, gift=102956972558558, music=140241623257547, sound=99922232751812, friends=106732803708766)
rows = {**extra, **{k: int(''.join(c for c in str(v) if c.isdigit())) for k, v in ids.items()}}
open(r + '/src/shared/Icons.luau', 'w', encoding='utf-8', newline='\n').write('-- Сделано tools/icons_data.py. Плоские иконки: имя и номер картинки в Roblox.\nlocal I: { [string]: number } = {\n' + ''.join(f'\t{k} = {v},\n' for k, v in sorted(rows.items())) + '}\nlocal Icons = {}\nfunction Icons.get(n: string): string return I[n] and "rbxassetid://" .. string.format("%d", I[n]) or "" end\nreturn Icons\n')
print(len(rows))
