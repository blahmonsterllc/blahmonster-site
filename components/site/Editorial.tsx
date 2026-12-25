import type { ReactNode } from 'react';

// Building blocks for the archive and project pages.

export type TileTone = 'paper' | 'dark' | 'navy' | 'sun' | 'sage' | 'coral' | 'blue' | 'tomato';

export function WorkTile({
	href,
	title,
	kind,
	year,
	blurb,
	media,
	tone = 'paper'
}: {
	href: string;
	title: string;
	kind: string;
	year?: number | string;
	blurb?: string;
	media: ReactNode;
	tone?: TileTone;
}) {
	return (
		<a href={href} className="tile">
			<div className={`tile-media tone-${tone}`}>{media}</div>
			<div className="tile-body">
				<h2>{title}</h2>
				<p className="tile-meta">
					{kind}
					{year ? `, ${year}` : null}
				</p>
				{blurb ? <p>{blurb}</p> : null}
			</div>
		</a>
	);
}

/** A cover made of type, for work without a picture: a big word and a small note. */
export function Cover({ word, note }: { word: string; note: string }) {
	return (
		<div className="cover" aria-hidden="true">
			<b>{word}</b>
			<span>{note}</span>
		</div>
	);
}

/** Artwork centred on the tile's colour. */
export function Picture({ src, alt }: { src: string; alt: string }) {
	return (
		<div className="picture">
			{/* eslint-disable-next-line @next/next/no-img-element -- static portfolio asset */}
			<img src={src} alt={alt} loading="lazy" decoding="async" />
		</div>
	);
}
