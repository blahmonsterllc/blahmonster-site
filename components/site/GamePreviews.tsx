import type { CSSProperties } from 'react';

// Small pictures of the projects that have no screenshot, drawn in HTML and CSS.

const MARKWORD_ROWS = ['QAZPLUM', 'TRXHOEB', 'MONSTER', 'KJINKVW', 'DPAPERS'];

export function MarkwordPreview() {
	return (
		<div className="pv pv-markword" aria-hidden="true">
			<div>
				{MARKWORD_ROWS.map((row, r) => (
					<p key={r} className={r === 2 ? 'is-hit' : undefined}>
						{[...row].map((ch, c) => (
							<span key={c}>{ch}</span>
						))}
					</p>
				))}
			</div>
		</div>
	);
}

// HEART / EMBER / ABUSE / RESIN / TREND reads the same across and down.
const WORDSQUARE = ['HEART', 'EMBER', 'ABUSE', 'RESIN', 'TREND'];

/** The crossword as a road sign. The letters turn over in a slow diagonal wave. */
export function WordcrossingSign() {
	return (
		<div className="sign" aria-hidden="true">
			{WORDSQUARE.flatMap((row, r) =>
				[...row].map((ch, c) => (
					<span key={`${r}-${c}`} style={{ '--d': r + c } as CSSProperties}>
						{ch}
					</span>
				))
			)}
		</div>
	);
}

/** A pendulum, for TapClick. */
export function TempoPreview() {
	return (
		<div className="pv pv-tempo" aria-hidden="true">
			<b>92</b>
			<i />
		</div>
	);
}
