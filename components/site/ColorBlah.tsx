'use client';

import { useState } from 'react';
import { BLAH_ARC, BLAH_BODY, BLAH_H, BLAH_HOLES, BLAH_W } from '@/lib/monster';

// A page from the coloring book: pick a crayon, click a part of Blah.

const CRAYONS = [
	{ name: 'Coral', hex: '#ff6f4e' },
	{ name: 'Yellow', hex: '#ffcf1a' },
	{ name: 'Green', hex: '#37b679' },
	{ name: 'Blue', hex: '#3d6bff' },
	{ name: 'Purple', hex: '#a06bff' },
	{ name: 'Pink', hex: '#ff9fc4' }
];

type Part = 'sky' | 'body' | keyof typeof BLAH_HOLES;

const PARTS: { id: Part; name: string }[] = [
	{ id: 'sky', name: 'background' },
	{ id: 'body', name: 'body' },
	{ id: 'hornLeft', name: 'left horn' },
	{ id: 'hornRight', name: 'right horn' },
	{ id: 'eyeLeft', name: 'left eye' },
	{ id: 'eyeRight', name: 'right eye' },
	{ id: 'mouth', name: 'mouth' }
];

const START: Partial<Record<Part, string>> = { hornLeft: '#ffcf1a', hornRight: '#ffcf1a' };

// The hand-drawn ring is a slightly tall ellipse.
const RING = { cx: 249.5, cy: 257.5, rx: 232.5, ry: 238.5 };
const HORNS = BLAH_HOLES.hornLeft + BLAH_HOLES.hornRight;

export default function ColorBlah() {
	const [crayon, setCrayon] = useState(CRAYONS[0]);
	const [fills, setFills] = useState(START);
	const paint = (id: Part) =>
		setFills((f) => ({ ...f, [id]: f[id] === crayon.hex ? undefined : crayon.hex }));

	return (
		<div className="colorbook">
			<svg viewBox={`0 0 ${BLAH_W} ${BLAH_H}`} role="group" aria-label="Color in Blah">
				<defs>
					<mask id="cb-ring">
						<ellipse {...RING} fill="none" stroke="#fff" strokeWidth="16" />
						<path d={HORNS} stroke="#000" strokeWidth="24" />
					</mask>
				</defs>
				{PARTS.map(({ id, name }) => {
					const shared = {
						className: 'cb-part',
						style: { fill: fills[id] ?? '#fff' },
						role: 'button',
						tabIndex: 0,
						'aria-label': `Color the ${name} ${crayon.name.toLowerCase()}`,
						onClick: () => paint(id),
						onKeyDown: (e: React.KeyboardEvent) => {
							if (e.key === 'Enter' || e.key === ' ') {
								e.preventDefault();
								paint(id);
							}
						}
					};
					return id === 'sky' ? (
						<ellipse key={id} {...RING} {...shared} />
					) : (
						<path key={id} d={id === 'body' ? BLAH_BODY : BLAH_HOLES[id]} {...shared} />
					);
				})}
				<g className="cb-ink">
					<path d={BLAH_BODY + BLAH_ARC} mask="url(#cb-ring)" />
					<path d={BLAH_HOLES.hairLeft + BLAH_HOLES.hairRight + BLAH_HOLES.chin} />
				</g>
			</svg>
			<div className="crayons" role="radiogroup" aria-label="Crayon">
				{CRAYONS.map((c) => (
					<button
						key={c.hex}
						type="button"
						role="radio"
						aria-checked={c.hex === crayon.hex}
						aria-label={c.name}
						style={{ background: c.hex }}
						onClick={() => setCrayon(c)}
					/>
				))}
				<button type="button" className="crayons-clear" onClick={() => setFills({})}>
					Start over
				</button>
			</div>
		</div>
	);
}
