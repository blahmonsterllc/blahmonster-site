import type { ReactNode } from 'react';

// Building blocks of the editorial site: section headings, project tiles and
// typographic covers for work that has no picture of its own.

export function SectionHead({
	index,
	label,
	title,
	aside
}: {
	index: string;
	label: string;
	title: ReactNode;
	aside?: ReactNode;
}) {
	return (
		<div className="sec-head" data-reveal>
			<div className="kicker">
				<span>{index}</span>
				<span>{label}</span>
			</div>
			<div className="sec-head-row">
				<h2 className="display-2">{title}</h2>
				{aside ? <div className="sec-aside">{aside}</div> : null}
			</div>
		</div>
	);
}

export type TileTone = 'paper' | 'dark' | 'navy' | 'sun' | 'sage' | 'blush' | 'sky';

export function WorkTile({
	href,
	title,
	kind,
	year,
	blurb,
	media,
	tone = 'paper',
	span = 4,
	tall = false,
	cta,
	stagger = 0
}: {
	href?: string;
	title: string;
	kind: string;
	year?: number | string;
	blurb?: string;
	media: ReactNode;
	tone?: TileTone;
	span?: 4 | 5 | 6 | 7 | 8 | 12;
	tall?: boolean;
	cta?: string;
	stagger?: number;
}) {
	const external = href ? /^https?:/.test(href) : false;
	const body = (
		<>
			<div className={`tile-media pv-host tone-${tone}${tall ? ' is-tall' : ''}`}>{media}</div>
			<div className="tile-body">
				<div className="tile-meta">
					<span>{kind}</span>
					{year ? <span>{year}</span> : null}
				</div>
				<h3 className="tile-title">
					{title}
					{href ? (
						<span className="tile-arrow" aria-hidden="true">
							{external ? '↗' : '→'}
						</span>
					) : null}
				</h3>
				{blurb ? <p className="tile-blurb">{blurb}</p> : null}
				{cta ? <span className="tile-cta">{cta}</span> : null}
			</div>
		</>
	);
	const className = `tile span-${span}`;
	const style = { '--stagger': `${stagger}ms` } as React.CSSProperties;
	return href ? (
		<a
			href={href}
			className={className}
			style={style}
			data-reveal
			target={external ? '_blank' : undefined}
			rel={external ? 'noopener noreferrer' : undefined}
		>
			{body}
		</a>
	) : (
		<div className={className} style={style} data-reveal>
			{body}
		</div>
	);
}

/** A cover made of type, for work without a picture: a big word and a small note. */
export function Cover({ word, note, italic = true }: { word: string; note: string; italic?: boolean }) {
	return (
		<div className="cover" aria-hidden="true">
			<span className={`cover-word${italic ? ' is-italic' : ''}`}>{word}</span>
			<span className="cover-note">{note}</span>
		</div>
	);
}

/** A picture centred on the tile's colour, for app icons and artwork. */
export function Picture({ src, alt, fit = 'icon' }: { src: string; alt: string; fit?: 'icon' | 'art' }) {
	return (
		<div className={`picture picture-${fit}`}>
			{/* eslint-disable-next-line @next/next/no-img-element -- static portfolio asset */}
			<img src={src} alt={alt} loading="lazy" decoding="async" />
		</div>
	);
}
