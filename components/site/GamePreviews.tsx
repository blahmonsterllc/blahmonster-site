import type { CSSProperties } from 'react';

// Tiny animated "screens" for each word game, drawn in HTML/CSS so they stay
// crisp, weigh nothing, and loop without JavaScript.

const v = (vars: Record<string, string | number>) => vars as CSSProperties;

const MARKWORD_ROWS = ['QAZPLUM', 'TRXHOEB', 'MONSTER', 'KJINKVW', 'DPAPERS'];

export function MarkwordPreview() {
	return (
		<div className="pv pv-markword" aria-hidden="true">
			<div className="pv-mw-margin" />
			<div className="pv-mw-grid">
				{MARKWORD_ROWS.map((row, r) => (
					<div key={r} className={`pv-mw-row${r === 2 ? ' is-hit' : ''}`}>
						{row.split('').map((ch, c) => (
							<span key={c} style={v({ '--i': c })}>
								{ch}
							</span>
						))}
						{r === 2 ? <i className="pv-mw-hl" /> : null}
					</div>
				))}
			</div>
			<div className="pv-mw-score">
				+<b>7</b> MONSTER
			</div>
		</div>
	);
}

// HEART / EMBER / ABUSE / RESIN / TREND reads the same across and down.
const WORDSQUARE = ['HEART', 'EMBER', 'ABUSE', 'RESIN', 'TREND'];

export function WordcrossingPreview() {
	return (
		<div className="pv pv-wordcrossing" aria-hidden="true">
			<div className="pv-wc-sign">
				<div className="pv-wc-grid">
					{WORDSQUARE.flatMap((row, r) =>
						row.split('').map((ch, c) => (
							<span key={`${r}-${c}`} style={v({ '--d': r + c })}>
								<b>{ch}</b>
							</span>
						))
					)}
				</div>
			</div>
			<div className="pv-wc-plate">
				WORDS
				<br />
				CROSSING
			</div>
		</div>
	);
}

const CHAIN = ['SUN', 'FLOWER', 'POT', 'HOLE', 'PUNCH'];

export function ChainCrewPreview() {
	return (
		<div className="pv pv-chaincrew" aria-hidden="true">
			{CHAIN.map((word, i) => (
				<div key={word} className="pv-cc-item" style={v({ '--i': i })}>
					{i > 0 ? (
						<span className="pv-cc-rings">
							<i />
							<i />
						</span>
					) : null}
					<span className={`pv-cc-link${i === 0 || i === CHAIN.length - 1 ? ' is-given' : ''}`}>
						{word}
					</span>
				</div>
			))}
		</div>
	);
}

// Cephy: a Mac in the middle, connections fanning out, trackers stopped
// halfway with a red mark.
const NODES = [
	{ x: 60, y: 46, label: 'icloud', ok: true },
	{ x: 344, y: 40, label: 'ads.tracker', ok: false },
	{ x: 30, y: 150, label: 'cdn', ok: true },
	{ x: 372, y: 150, label: 'telemetry', ok: false },
	{ x: 84, y: 236, label: 'updates', ok: true },
	{ x: 320, y: 238, label: 'analytics', ok: false }
];
const CX = 200;
const CY = 140;

export function CephyRadar() {
	return (
		<svg className="cephy-radar" viewBox="0 0 400 280" role="img" aria-label="Cephy watching a Mac's connections and blocking trackers">
			<defs>
				<radialGradient id="cr-glow" cx="50%" cy="50%" r="50%">
					<stop offset="0%" stopColor="#5ef2c2" stopOpacity="0.35" />
					<stop offset="100%" stopColor="#5ef2c2" stopOpacity="0" />
				</radialGradient>
				<linearGradient id="cr-sweep" x1="0" y1="0" x2="1" y2="0">
					<stop offset="0%" stopColor="#5ef2c2" stopOpacity="0" />
					<stop offset="100%" stopColor="#5ef2c2" stopOpacity="0.45" />
				</linearGradient>
			</defs>

			{[40, 80, 120].map((r) => (
				<circle key={r} cx={CX} cy={CY} r={r} className="cr-ring" />
			))}
			<g className="cr-sweep">
				<path d={`M${CX},${CY} L${CX + 130},${CY} A130,130 0 0,0 ${CX + 92},${CY - 92} Z`} fill="url(#cr-sweep)" />
			</g>
			<circle cx={CX} cy={CY} r="70" fill="url(#cr-glow)" />

			{NODES.map((n, i) => {
				const mx = CX + (n.x - CX) * 0.58;
				const my = CY + (n.y - CY) * 0.58;
				const end = n.ok ? { x: n.x, y: n.y } : { x: mx, y: my };
				const path = `M${CX},${CY} L${end.x},${end.y}`;
				return (
					<g key={n.label} className={n.ok ? 'cr-conn ok' : 'cr-conn blocked'}>
						<line x1={CX} y1={CY} x2={n.x} y2={n.y} className="cr-line" />
						<circle r="3.2" className="cr-packet">
							<animateMotion
								dur={`${1.6 + (i % 3) * 0.45}s`}
								begin={`${i * 0.37}s`}
								repeatCount="indefinite"
								path={path}
							/>
						</circle>
						{n.ok ? null : (
							<g className="cr-block" transform={`translate(${mx} ${my})`}>
								<circle r="9" />
								<path d="M-3.5,-3.5 L3.5,3.5 M3.5,-3.5 L-3.5,3.5" />
							</g>
						)}
						<circle cx={n.x} cy={n.y} r="5" className="cr-node" />
						<text
							x={n.x}
							y={n.y + (n.y > CY ? 20 : -12)}
							textAnchor="middle"
							className="cr-label"
						>
							{n.label}
						</text>
					</g>
				);
			})}

			<g className="cr-mac" transform={`translate(${CX - 26} ${CY - 20})`}>
				<rect width="52" height="34" rx="4" />
				<rect x="4" y="4" width="44" height="26" rx="1.5" className="cr-screen" />
				<path d="M14,40 L38,40 L34,34 L18,34 Z" />
			</g>
		</svg>
	);
}
