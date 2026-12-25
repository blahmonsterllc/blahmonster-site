'use client';

import { useRef, useState } from 'react';

// A small page of Markword that really plays: drag along a straight line, or
// press the first letter and then the last. WORDS is every word in the page
// that the full game's dictionary accepts, in any direction.

const ROWS = ['PSMDRUMRF', 'MSKOOKYOP', 'NBBENIBBI', 'POPRTSTOZ', 'WUIMGCTTZ', 'PENCILHEA', 'ACSTICKER', 'LSKEOYYSI', 'INKGKHORN'];
const WORDS = new Set(
	'ASK BIN BOW COG DOE DOER DRUM EBB ETCH FOB FOBS GET HORN HOT ICY IMP INK INS ION ITS KETCH KOOK KOOKS KOOKY LAP LIE MONSTER NIB NIP NOR PAL PEN PENCIL PIN PINS PIZZA POP PUN PUNT PUP RAZZ ROB ROBOT RUM SEE SEW SKETCH SNIP STICK STICKER TEE TEES TIC TICK TICKER UNTO YEA ZIP'.split(' ')
);
type Cell = { r: number; c: number };
type Mark = { from: Cell; to: Cell; word: string };

const N = ROWS.length;
// One word is already marked, to show how it goes.
const FIRST: Mark = { from: { r: 0, c: 2 }, to: { r: 6, c: 8 }, word: 'MONSTER' };
const INKS = ['#ffe14d', '#ff7ac0', '#6df08f', '#5fd0ff', '#ffab45'];

/** Snap a drag to the nearest straight line: across, down or diagonal. */
function snap(from: Cell, to: Cell): Cell {
	const dr = to.r - from.r;
	const dc = to.c - from.c;
	const len = Math.max(Math.abs(dr), Math.abs(dc));
	if (!len) return from;
	const turn = Math.round(Math.atan2(dr, dc) / (Math.PI / 4));
	const sr = Math.round(Math.sin((turn * Math.PI) / 4));
	const sc = Math.round(Math.cos((turn * Math.PI) / 4));
	let n = len;
	const inside = (v: number) => v >= 0 && v < N;
	while (n && !(inside(from.r + sr * n) && inside(from.c + sc * n))) n--;
	return { r: from.r + sr * n, c: from.c + sc * n };
}

function read(from: Cell, to: Cell): string {
	const len = Math.max(Math.abs(to.r - from.r), Math.abs(to.c - from.c));
	const sr = Math.sign(to.r - from.r);
	const sc = Math.sign(to.c - from.c);
	let word = '';
	for (let i = 0; i <= len; i++) word += ROWS[from.r + sr * i][from.c + sc * i];
	return word;
}

export default function MarkwordDemo() {
	const grid = useRef<HTMLDivElement>(null);
	const [from, setFrom] = useState<Cell | null>(null);
	const [to, setTo] = useState<Cell | null>(null);
	const [at, setAt] = useState<Cell>({ r: 0, c: 0 });
	const [found, setFound] = useState<Mark[]>([FIRST]);
	const [note, setNote] = useState('Drag across a word. Any real one counts, in any direction.');
	const dragging = useRef(false);

	const cellAt = (e: React.PointerEvent): Cell => {
		const box = grid.current!.getBoundingClientRect();
		const at = (v: number, size: number) => Math.min(N - 1, Math.max(0, Math.floor((v / size) * N)));
		return { r: at(e.clientY - box.top, box.height), c: at(e.clientX - box.left, box.width) };
	};

	const finish = (a: Cell, b: Cell) => {
		setFrom(null);
		setTo(null);
		const word = read(a, b);
		if (word.length < 3) return setNote('Three letters or more.');
		const back = [...word].reverse().join('');
		const hit = WORDS.has(word) ? word : WORDS.has(back) ? back : null;
		if (!hit) return setNote(`${word} isn’t a word. Try another line.`);
		if (found.some((f) => f.word === hit)) return setNote(`You already have ${hit}.`);
		setFound([...found, { from: a, to: b, word: hit }]);
		setNote(`${hit}! That’s ${found.length + 1} of ${WORDS.size}.`);
	};

	const onKey = (e: React.KeyboardEvent) => {
		const move: Record<string, [number, number]> = {
			ArrowUp: [-1, 0],
			ArrowDown: [1, 0],
			ArrowLeft: [0, -1],
			ArrowRight: [0, 1]
		};
		if (move[e.key]) {
			e.preventDefault();
			const clamp = (v: number) => Math.min(N - 1, Math.max(0, v));
			const next = { r: clamp(at.r + move[e.key][0]), c: clamp(at.c + move[e.key][1]) };
			setAt(next);
			if (from) setTo(snap(from, next));
			grid.current?.querySelector<HTMLElement>(`[data-i="${next.r * N + next.c}"]`)?.focus();
		} else if (e.key === 'Enter' || e.key === ' ') {
			e.preventDefault();
			if (from) finish(from, snap(from, at));
			else {
				setFrom(at);
				setTo(at);
			}
		} else if (e.key === 'Escape') {
			setFrom(null);
			setTo(null);
		}
	};

	const line = (a: Cell, b: Cell, color: string, key: string) => {
		// A very short line still needs some length for its square ends to show.
		const same = a.r === b.r && a.c === b.c;
		return (
			<line
				key={key}
				x1={a.c + 0.5 - (same ? 0.01 : 0)}
				y1={a.r + 0.5}
				x2={b.c + 0.5 + (same ? 0.01 : 0)}
				y2={b.r + 0.5}
				stroke={color}
			/>
		);
	};
	const ink = INKS[found.length % INKS.length];

	return (
		<div className="mw">
			<div
				ref={grid}
				className="mw-grid"
				role="grid"
				aria-label="A small Markword page. Use the arrow keys to move, and Enter on the first and last letter of a word."
				onKeyDown={onKey}
				onPointerDown={(e) => {
					dragging.current = true;
					e.currentTarget.setPointerCapture(e.pointerId);
					const c = cellAt(e);
					setFrom(c);
					setTo(c);
				}}
				onPointerMove={(e) => {
					if (dragging.current && from) setTo(snap(from, cellAt(e)));
				}}
				onPointerUp={(e) => {
					if (dragging.current && from) finish(from, snap(from, cellAt(e)));
					dragging.current = false;
				}}
				onPointerCancel={() => {
					dragging.current = false;
					setFrom(null);
					setTo(null);
				}}
			>
				<svg viewBox={`0 0 ${N} ${N}`} aria-hidden="true">
					{found.map((f, i) => line(f.from, f.to, INKS[i % INKS.length], f.word))}
					{from && to ? line(from, to, ink, 'now') : null}
				</svg>
				{ROWS.map((row, r) => (
					<div role="row" key={r}>
						{[...row].map((ch, c) => (
							<span
								key={c}
								role="gridcell"
								data-i={r * N + c}
								tabIndex={at.r === r && at.c === c ? 0 : -1}
							>
								{ch}
							</span>
						))}
					</div>
				))}
			</div>
			<p className="mw-note" aria-live="polite">
				{note}
			</p>
		</div>
	);
}
