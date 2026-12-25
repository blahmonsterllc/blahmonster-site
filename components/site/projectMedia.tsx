import type { ReactNode } from 'react';
import { MarkwordPreview, TempoPreview, WordcrossingSign } from './GamePreviews';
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
			return { tone: 'sun', media: <WordcrossingSign /> };
		case 'tapclick':
			return {
				tone: 'navy',
				media: <TempoPreview />
			};
		case 'lepizzapie':
			return {
				tone: 'tomato',
				media: <Picture src="/portfolio/le-pizza-pie-brand.png" alt="Le Pizza Pie brand mascot" />
			};
		case 'hank':
			return { tone: 'blue', media: <Cover word="Hank" note="Your agent, on your Mac" /> };
		case 'keepset':
			return { tone: 'sage', media: <Cover word="Keepset" note="Care, kept simple" /> };
		case 'editorial-spots':
			return { tone: 'paper', media: <Cover word="Ink." note="Pen, ink & iPad" /> };
		case 'coloring-book-vol-1':
			return { tone: 'coral', media: <Cover word="Monsters" note="A coloring book, Vol. 1" /> };
		default:
			return { tone: 'paper', media: <Cover word={title} note="Blah Monster" /> };
	}
}
