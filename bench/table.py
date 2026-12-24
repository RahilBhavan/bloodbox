"""Rewrite the results table in README.md from bench/results/*.json."""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = ['| Tool | Speed (goal 10x) | Startup (goal 2x) | Memory (goal 2x) | CPU time | Goals reached |', '|---|---|---|---|---|---|']
for path in sorted(glob.glob(f'{ROOT}/bench/results/*.json')):
    data = json.load(open(path))
    worst, cpu = data['worst_case'], min(case['times_better']['cpu'] for case in data['cases'])
    rows.append(f"| [`{data['tool']}`](bench/results/{data['tool']}.json) | {worst['speed']}x | {worst['startup']}x | "
                f"{worst['memory']}x | {cpu}x | {sum(data['reached'].values())} of 3 |")
readme = open(f'{ROOT}/README.md').read()
table = '<!-- results -->\n' + '\n'.join(rows) + '\n<!-- /results -->'
open(f'{ROOT}/README.md', 'w').write(re.sub(r'<!-- results -->.*?<!-- /results -->', lambda _: table, readme, flags=re.S))
