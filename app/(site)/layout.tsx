import Image from 'next/image';
import MotionRoot from '@/components/site/MotionRoot';
import { CHAINCREW_URL, MARKWORD_URL, WORDCROSSING_URL } from '@/lib/showcase';
import '@/components/site/previews.css';
import './site.css';

const nav = [
	{ href: '/#work', label: 'Work' },
	{ href: '/#cephy', label: 'Cephy' },
	{ href: '/#studio', label: 'Studio' },
	{ href: '/blog', label: 'Writing' }
];

export default function SiteLayout({ children }: { children: React.ReactNode }) {
	return (
		<div className="ed" id="top">
			{/* Hide reveal-on-scroll content only once we know JS will run. */}
			<script
				dangerouslySetInnerHTML={{
					__html: "document.documentElement.classList.add('js-motion')"
				}}
			/>
			<header className="nav">
				<div className="wrap nav-inner">
					<a href="/" className="brand" aria-label="Blah Monster, home">
						<Image src="/brand/blahmonster-logo.svg" alt="" width={34} height={34} priority />
						<span>Blah Monster</span>
					</a>
					<nav className="nav-links" aria-label="Main">
						{nav.map((n) => (
							<a key={n.href} href={n.href}>
								{n.label}
							</a>
						))}
					</nav>
					<a href="/#contact" className="pill pill-ink nav-cta">
						Start a project
					</a>
					<details className="nav-menu">
						<summary aria-label="Menu">
							<span />
							<span />
						</summary>
						<div className="nav-sheet">
							{nav.map((n) => (
								<a key={n.href} href={n.href}>
									{n.label}
								</a>
							))}
							<a href="/#contact">Contact</a>
						</div>
					</details>
				</div>
			</header>

			<main>{children}</main>

			<footer className="foot">
				<div className="wrap">
					<div className="foot-top">
						<div className="foot-brand">
							<Image src="/brand/blahmonster-logo.svg" alt="" width={44} height={44} />
							<p>
								A one-person art &amp; software studio on Long Island, NY. Shipping things since
								2023, drawing monsters for a lot longer.
							</p>
						</div>
						<div className="foot-cols">
							<div>
								<h4>Studio</h4>
								<a href="/#work">Work</a>
								<a href="/#cephy">Cephy</a>
								<a href="/portfolio">Archive</a>
								<a href="/blog">Writing</a>
							</div>
							<div>
								<h4>Play</h4>
								<a href={MARKWORD_URL}>Markword</a>
								<a href={WORDCROSSING_URL}>Wordcrossing</a>
								<a href={CHAINCREW_URL}>Chain Crew</a>
							</div>
							<div>
								<h4>Elsewhere</h4>
								<a href="mailto:hello@blahmonster.com">Email</a>
								<a href="https://instagram.com/blahmonster" target="_blank" rel="noopener noreferrer">
									Instagram
								</a>
								<a href="https://github.com/blahmonster" target="_blank" rel="noopener noreferrer">
									GitHub
								</a>
							</div>
						</div>
					</div>
					<div className="foot-bottom">
						<span>© 2026 Blah Monster LLC · Long Island, NY</span>
						<a href="#top">Back to top ↑</a>
					</div>
				</div>
			</footer>
			<MotionRoot />
		</div>
	);
}
