"""Build the profile artwork with Python 3, without network or font dependencies."""
import json
import re
from pathlib import Path
from random import Random
from string import Template
from xml.etree import ElementTree
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'src'
PROFILE = json.loads((SRC / 'profile.json').read_text())
COLORS = PROFILE['colors']
CYCLE = PROFILE['cycle']
FINISH = PROFILE['finish']
assert 25 <= CYCLE <= 40 and 10 <= CYCLE - FINISH - 1 <= 15


def percent(seconds):
	return f'{100 * seconds / CYCLE:.3f}'


def gradient(name, *colors):
	stops = ''.join(f'<stop offset="{i / (len(colors) - 1):.3f}" stop-color="{color}"/>'
		for i, color in enumerate(colors))
	return f'<linearGradient id="{name}" x2="0" y2="1">{stops}</linearGradient>'


def river():
	rng = Random(1)
	rand = rng.randrange

	def skyline(base, widths, color, windows):
		buildings = []
		x = 0
		while x < 360:
			w = rand(*widths)
			y = base - rand(17, 40) - int(abs(x - 165) * .15)
			buildings.append(f'<path fill="{color}" d="M{x} {base}V{y}h4v-4h{w-8}v4h4V{base}Z"/>')
			pattern = rng.choice(windows)
			buildings.append(f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{base-y-2}" fill="url(#{pattern})"/>')
			x += w
		return ''.join(buildings)

	patterns = []
	for name, light in [('dusk', '#ffc6cc'), ('office', '#98c8ff'), ('hotel', '#ffc192')]:
		lights = ''.join(f'<path d="M{x} {y}h2"/>' for x in range(0, 20, 4)
			for y in range(2, 25, 5) if rand(3))
		patterns.append(f'<pattern id="{name}" width="20" height="25" patternUnits="userSpaceOnUse" stroke="{light}" stroke-width="2">{lights}<path class="pulse" stroke="white" d="M4 7h2M16 22h2"/></pattern>')
	drops = ''.join(f'M{rand(90)} {rand(112)}l-1 7' for _ in range(21))
	patterns.append(f'<pattern id="drops" width="90" height="112" patternTransform="matrix(1 0 -.142857 1 0 0)" patternUnits="userSpaceOnUse"><path d="{drops}" stroke="#e9eeff" opacity=".21" stroke-width=".7"/></pattern>')
	stars = ''.join(f'M{rand(40,330)} {rand(50,150)}h1.4' for _ in range(55))
	reflections = []
	for x, color in [(44, '#ab97ec'), (118, '#ffb5bb'), (230, '#ff916f'), (316, COLORS['cyan'])]:
		lines = ''.join(f'M{x+rand(-27,22)} {rand(268,364)}h{rand(3,19)}' for _ in range(68))
		reflections.append(f'<path stroke="{color}" opacity=".69" class="pulse" d="{lines}"/>')
	blossoms = []
	for color in ['#332047', '#683364', '#ac5385', '#ff93ac']:
		petals = []
		for x, y in [(9, 72), (47, 63), (90, 67), (143, 64), (21, 142), (347, 69), (310, 72)]:
			for _ in range(12):
				px, py = x + rand(-26, 27), y + rand(-11, 15)
				size = rand(2, 7) if color != '#ff93ac' else rand(2, 5)
				petals.append(f'M{px} {py}q{rand(-2,4)}-{size} {size}-2q0 {size}-{size} 2')
		blossoms.append(f'<path fill="{color}" d="{"".join(petals)}"/>')
	scene = Template((SRC / 'river.svg').read_text()).substitute(COLORS,
		stars=f'<path stroke="white" d="{stars}"/>', blossoms=''.join(blossoms),
		far=skyline(247, (10, 24), '#765897', ['dusk']),
		near=skyline(266, (14, 30), '#282457', ['office', 'hotel']),
		reflections=''.join(reflections))
	return scene, ''.join(patterns)


def card():
	scene, patterns = river()
	gradients = gradient('sky', '#13132e', '#363f93', '#8765c2', '#ff9fb4', '#ffbcac', '#35305f', '#17182d', '#151327')
	gradients += gradient('moon', '#fffef4', '#ffe4cb', '#ffa8aa')
	gradients += gradient('water', '#9869ab', '#49499e', '#262657', '#121427')
	gradients += '''<linearGradient id="shade" x2="0" y2="1"><stop stop-color="#101228" stop-opacity="0"/><stop offset=".32" stop-color="#101228"/><stop offset="1" stop-color="#191630"/></linearGradient>
	<radialGradient id="halo"><stop stop-color="#ffacc8"/><stop offset="1" stop-color="#fe85ca" stop-opacity="0"/></radialGradient>
	<radialGradient id="beacon"><stop stop-color="#ff604c"/><stop offset="1" stop-color="#ff604c" stop-opacity="0"/></radialGradient>'''
	labels = {k: escape(PROFILE[k]) for k in ('name', 'role', 'focus', 'serial')}
	return Template((SRC / 'card.svg').read_text()).substitute(COLORS, **labels,
		scene=scene, gradients=gradients, patterns=patterns, cycle=f'{CYCLE}s',
		rest=percent(FINISH + .5), end=percent(FINISH + 4))


def terminal():
	rng = Random(7)
	css, prompts, cursor = [], [], []
	rows = [91, 268, 380, 480]
	commands, starts = PROFILE['commands'], PROFILE['starts']
	assert len(commands) == len(starts) == 3

	def animate(name, frames, easing='steps(1)'):
		css.append(f'.{name}{{animation:{name} {CYCLE}s {easing} infinite}}')
		css.append(f'@keyframes {name}{{{"".join(frames)}}}')

	def move(time, x, y):
		return f'{percent(time)}%{{transform:translate({x}px,{y}px)}}'

	def reveal(name, time):
		animate(name, [f'0%,{percent(time)}%{{opacity:0}}',
			f'{percent(time+.12)}%,{percent(CYCLE-1)}%{{opacity:1}}100%{{opacity:0}}'], 'linear')

	animate('transcript', [f'0%,{percent(CYCLE-1)}%{{opacity:1}}100%{{opacity:0}}'], 'linear')
	ready = 0
	for i, y in enumerate(rows):
		if i:
			reveal(f'prompt{i}', ready)
		prompts.append(f'<path class="prompt{i}" d="M32 {y-18}l10 10-10 10" fill="none" stroke="{COLORS["mint"]}" stroke-width="4"/>')
		cursor.append(move(ready, 64, y))
		if i == len(commands):
			break
		command, time = commands[i], starts[i]
		assert ready < time and 0 < len(command) <= 38
		# Move a clip edge and the cursor on the same keystroke clock.
		width = 15 * len(command)
		frames = [move(0, -width, 0)]
		for column in range(1, len(command)+1):
			time += rng.uniform(.09, .19)
			frames.append(move(time, 15 * column - width, 0))
			cursor.append(move(time, 64 + 15 * column, y))
		animate(f'type{i}', frames)
		word, space, arg = command.partition(' ')
		prompts.append(f'<clipPath id="cmd{i}"><rect class="type{i}" x="64" y="{y-24}" width="{width}" height="32"/></clipPath>'
			f'<text class="transcript" x="64" y="{y}" textLength="{width}" lengthAdjust="spacingAndGlyphs" clip-path="url(#cmd{i})" fill="{COLORS["cyan"]}">{escape(word)}<tspan fill="{COLORS["lavender"]}">{escape(space+arg)}</tspan></text>')
		ready = FINISH if i == len(commands)-1 else time + .48
		assert time + .2 < ready
		reveal(f'out{i}', ready - .15)
	# Keep the opening prompt at the loop boundary, not an empty window.
	cursor.append(move(CYCLE - .16, 64, rows[0]))
	assert len(PROFILE['interests']) == 6
	animate('caret', cursor)
	interests = ''.join(f'<text x="{31+i%3*211}" y="{302+i//3*30}">{escape(item)}</text>'
		for i, item in enumerate(PROFILE['interests']))
	labels = {k: escape(PROFILE[k]) for k in ('name', 'role', 'host', 'location', 'study')}
	first, second = map(escape, PROFILE['philosophy'])
	return Template((SRC / 'terminal.svg').read_text()).substitute(COLORS, **labels,
		first=first, second=second, interests=interests, prompts='\n'.join(prompts), animations='\n'.join(css))


def save(name, width, height, body):
	svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">\n{body}</svg>\n'
	ElementTree.fromstring(svg)
	(ROOT / 'assets' / f'{name}.svg').write_text(svg)
	# Embedded SVGs do not always inherit the page’s motion preference.
	if name in ('hero', 'mobile'):
		still = re.sub(r'<style>.*?</style>', '', svg, flags=re.S)
		assert '@keyframes' not in still
		(ROOT / 'assets' / f'{name}-static.svg').write_text(still)


if __name__ == '__main__':
	art, shell = card(), terminal()
	save('trading-card', 360, 504, art)
	save('terminal', 660, 504, shell)
	save('hero', 1040, 504, shell + f'<g transform="translate(680)">{art}</g>')
	save('mobile', 660, 1154, shell + f'<g transform="translate(105 524) scale(1.25)">{art}</g>')
