import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

root = Path(__file__).resolve().parents[1]
account = 'etherealkeshii'
metrics = (
	('Pull requests', f'author:{account} is:pr is:public'),
	('Merged', f'author:{account} is:pr is:merged is:public'),
	('Issues opened', f'author:{account} is:issue is:public'),
)

def count(query):
	url = 'https://api.github.com/search/issues?' + urlencode({'q': query, 'per_page': 1})
	request = Request(url, headers={
		'Accept': 'application/vnd.github+json',
		'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
		'X-GitHub-Api-Version': '2022-11-28',
		'User-Agent': 'keshii-profile',
	})
	with urlopen(request, timeout=30) as response:
		result = json.load(response)
	if result.get('incomplete_results'):
		raise RuntimeError('GitHub returned incomplete search results')
	return f"{result['total_count']:,}"

def render(values, theme):
	foreground, muted, line, accent = {
		'dark': ('#eee8dd', '#b5aaa0', '#49423e', '#d06a60'),
		'light': ('#26211f', '#71625b', '#ded5ce', '#a63e39'),
	}[theme]
	label = '; '.join(f'{item[0]}: {value}' for item, value in zip(metrics, values))
	parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="140" viewBox="0 0 760 140" role="img" aria-label="{label}">', f'<title>{label}</title>', f'<path d="M 18 12 H 742 M 18 126 H 742 M 258 34 V 104 M 502 34 V 104" stroke="{line}" fill="none"/>']
	for x, (name, _), value in zip((136, 380, 624), metrics, values):
		colour = accent if name == 'Merged' else foreground
		parts.append(f'<text x="{x}" y="72" text-anchor="middle" font-family="Georgia, serif" font-size="36" fill="{colour}">{value}</text>')
		parts.append(f'<text x="{x}" y="99" text-anchor="middle" font-family="Arial, sans-serif" font-size="12" fill="{muted}">{name}</text>')
	parts.append('</svg>')
	return ''.join(parts) + '\n'

def main():
	values = [count(query) for _, query in metrics]
	for theme in ('light', 'dark'):
		(root / 'assets' / f'activity-{theme}.svg').write_text(render(values, theme), encoding='utf-8')

if __name__ == '__main__':
	main()
