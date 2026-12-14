import type { ReactNode } from 'react';
import { MarkwordPreview, WordcrossingPreview } from './GamePreviews';
import { Cover, Picture, type TileTone } from './Editorial';

// The picture and colour each project shows on its tile and its own page, so
// the homepage, the archive and the project pages always match.
export function projectMedia(slug: string, title: string): { media: ReactNode; tone: TileTone } {
	switch (slug) {
		case 'cephy':
			return {
				tone: 'dark',
				media: (
					<div className="shot-stage">
						{/* eslint-disable-next-line @next/next/no-img-element */}
						<img
							src="/portfolio/cephy-privacy-report.webp"
							alt="Cephy's Privacy Report for one week on a real Mac"
							width={1400}
							height={848}
							loading="lazy"
							decoding="async"
						/>
					</div>
				)
			};
		case 'chaincrew':
			return {
				tone: 'dark',
				media: (
					<div className="phone-stage">
						{/* eslint-disable-next-line @next/next/no-img-element */}
						<img
							src="/portfolio/chaincrew-app.webp"
							alt="Today's Chain Crew puzzle on an iPhone, from FINGER down to CABINET"
							width={780}
							height={1328}
							loading="lazy"
							decoding="async"
						/>
					</div>
				)
			};
		case 'markword':
			return { tone: 'paper', media: <MarkwordPreview /> };
		case 'wordcrossing':
			return { tone: 'dark', media: <WordcrossingPreview /> };
		case 'tapclick':
			return {
				tone: 'sky',
				media: <Picture src="/portfolio/tapclick-icon.png" alt="TapClick on iPhone and Apple Watch" fit="art" />
			};
		case 'lepizzapie':
			return {
				tone: 'blush',
				media: <Picture src="/portfolio/le-pizza-pie-brand.png" alt="Le Pizza Pie brand mascot" fit="art" />
			};
		case 'hank':
			return { tone: 'sun', media: <Cover word="Hank" note="Your agent, on your Mac" /> };
		case 'keepset':
			return { tone: 'sage', media: <Cover word="Keepset" note="Care, kept simple" /> };
		case 'editorial-spots':
			return { tone: 'paper', media: <Cover word="Ink." note="Pen, ink & iPad" /> };
		case 'coloring-book-vol-1':
			return { tone: 'blush', media: <Cover word="Monsters" note="A coloring book · Vol. 1" /> };
		default:
			return { tone: 'paper', media: <Cover word={title} note="Blah Monster" /> };
	}
}
