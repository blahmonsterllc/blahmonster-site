'use client';

import { useEffect, useRef } from 'react';
import {
	BLAH_EDGES,
	BLAH_FULL,
	BLAH_H,
	BLAH_PIXELS,
	BLAH_W,
	BLAH_WOBBLE
} from '@/lib/monster';

// The hero: one monster, drawn in ink, as a CAD part and as pixels on a
// screen. The three drawings sit exactly on top of each other and two edges
// (--a and --b) decide how much of each one shows. The edges follow the pointer.

const REST = { a: 0.4, b: 0.7 };
const HALF = 0.15;
// Beside the headline, the bands stop short of running under the words.
const FLOOR = 0.08;

const CELL = BLAH_W / BLAH_PIXELS[0].length;
const LIGHTS = ['#ff7a59', '#5ef2c2', '#ffcf1a', '#5b8cff'];

const lit: { x: number; y: number }[] = [];
BLAH_PIXELS.forEach((row, y) => {
	for (let x = 0; x < row.length; x++) if (row[x] === '#') lit.push({ x, y });
});
const square = ({ x, y }: { x: number; y: number }) =>
	`M${(x * CELL + 1).toFixed(1)} ${(y * CELL + 1).toFixed(1)}h${(CELL - 2).toFixed(1)}v${(CELL - 2).toFixed(1)}h-${(CELL - 2).toFixed(1)}z`;
const pixelPath = lit.map(square).join('');
// Every so often a lit pixel is one of the projects' colours.
const sparks = lit.filter((_, i) => (i * 7919) % 23 === 0);

const VIEW = `0 0 ${BLAH_W} ${BLAH_H}`;
const DEPTH = 15;

/** A dimension line between two points on the same row or column. */
function Dim({
	x1,
	y1,
	x2,
	y2,
	shift = 0,
	label
}: {
	x1: number;
	y1: number;
	x2: number;
	y2: number;
	shift?: number;
	label: string;
}) {
	const flat = y1 === y2;
	const mx = (x1 + x2) / 2 + shift;
	const my = (y1 + y2) / 2;
	const tick = (x: number, y: number) => `M${x - 4} ${y + 4}L${x + 4} ${y - 4}`;
	return (
		<g>
			<path d={`M${x1} ${y1}L${x2} ${y2}${tick(x1, y1)}${tick(x2, y2)}`} />
			<text x={flat ? mx : mx + 7} y={flat ? my - 6 : my + 4} textAnchor={flat ? 'middle' : 'start'}>
				{label}
			</text>
		</g>
	);
}

export default function BlahTriptych() {
	const ref = useRef<HTMLDivElement>(null);

	useEffect(() => {
		const el = ref.current;
		if (!el) return;
		const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		const now = still ? { ...REST } : { a: 1, b: 1.25 };
		const goal = { ...REST };
		let ease = 0.055;
		let frame = 0;

		const paint = () => {
			el.style.setProperty('--a', String(Math.min(1, Math.max(0, now.a))));
			el.style.setProperty('--b', String(Math.min(1, Math.max(0, now.b))));
		};
		const step = () => {
			now.a += (goal.a - now.a) * ease;
			now.b += (goal.b - now.b) * ease;
			const done = Math.abs(goal.a - now.a) + Math.abs(goal.b - now.b) < 0.0008;
			if (done) Object.assign(now, goal);
			paint();
			frame = done ? 0 : requestAnimationFrame(step);
		};
		const go = () => {
			if (!frame) frame = requestAnimationFrame(step);
		};
		const follow = (e: PointerEvent) => {
			const r = el.getBoundingClientRect();
			const x = (e.clientX - r.left) / r.width;
			// Stretch a little past the ends so each drawing can fill the panel.
			const c = -HALF + x * (1 + HALF * 2);
			goal.a = window.innerWidth > 860 ? Math.max(FLOOR, c - HALF) : c - HALF;
			goal.b = Math.max(goal.a, c + HALF);
			ease = still ? 1 : 0.12;
			go();
		};
		const rest = () => {
			Object.assign(goal, REST);
			ease = still ? 1 : 0.055;
			go();
		};

		paint();
		const start = window.setTimeout(go, still ? 0 : 450);
		el.addEventListener('pointermove', follow);
		el.addEventListener('pointerdown', follow);
		el.addEventListener('pointerleave', rest);
		el.addEventListener('pointercancel', rest);
		return () => {
			window.clearTimeout(start);
			cancelAnimationFrame(frame);
			el.removeEventListener('pointermove', follow);
			el.removeEventListener('pointerdown', follow);
			el.removeEventListener('pointerleave', rest);
			el.removeEventListener('pointercancel', rest);
		};
	}, []);

	return (
		<div
			ref={ref}
			className="trip"
			role="img"
			aria-label="Blah, the studio mascot, drawn three ways at once: in ink, as a CAD drawing and as pixels on a screen"
		>
			<div className="trip-layer trip-ink" aria-hidden="true">
				<svg viewBox={VIEW}>
					<path className="wob wob-1" d={BLAH_FULL} fillRule="evenodd" />
					<path className="wob wob-2" d={BLAH_WOBBLE} fillRule="evenodd" />
				</svg>
				<span className="trip-tag">Ink</span>
			</div>

			<div className="trip-layer trip-cad" aria-hidden="true">
				<svg viewBox={VIEW}>
					<g className="cad-back" transform={`translate(${DEPTH} ${-DEPTH})`}>
						<path d={BLAH_FULL} />
					</g>
					<path
						className="cad-back"
						d={BLAH_EDGES.map(([x, y]) => `M${x} ${y}l${DEPTH} ${-DEPTH}`).join('')}
					/>
					<path className="cad-front" d={BLAH_FULL} fillRule="evenodd" />
					<g className="cad-marks">
						<path d="M249.5 -8V522M-4 257.5H503" strokeDasharray="16 4 3 4" />
						<path d="M223.4 92V188M174 139.7H273M304.2 97V173M276 135.2H332" strokeDasharray="8 3 2 3" />
					</g>
					<g className="cad-dims">
						<Dim x1={186} y1={86} x2={260.8} y2={86} label="14.1" />
						<Dim x1={287.4} y1={86} x2={321} y2={86} label="6.3" />
						<Dim x1={187} y1={366} x2={368} y2={366} label="34.2" />
						<Dim x1={384} y1={188.7} x2={384} y2={346} label="29.7" />
						<Dim x1={11} y1={440} x2={488} y2={440} shift={48} label="Ø 90.0" />
						<Dim x1={106} y1={22} x2={106} y2={104} label="15.4" />
					</g>
				</svg>
				<span className="trip-tag">CAD</span>
			</div>

			<div className="trip-layer trip-app" aria-hidden="true">
				<svg viewBox={VIEW}>
					<path d={pixelPath} fill="#f6f6f1" />
					{sparks.map((s, i) => (
						<path
							key={i}
							className="spark"
							d={square(s)}
							fill={LIGHTS[i % LIGHTS.length]}
							style={{ animationDelay: `${-((i * 1.37) % 6).toFixed(2)}s` }}
						/>
					))}
				</svg>
				<span className="trip-tag">App</span>
			</div>
		</div>
	);
}

/** Blah in solid ink, for anywhere else on the site. */
export function Blah({ className }: { className?: string }) {
	return (
		<svg viewBox={VIEW} className={className} role="img" aria-label="Blah, the studio mascot">
			<path className="wob wob-1" d={BLAH_FULL} fillRule="evenodd" />
			<path className="wob wob-2" d={BLAH_WOBBLE} fillRule="evenodd" />
		</svg>
	);
}

