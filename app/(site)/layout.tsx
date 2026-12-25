import Image from 'next/image';
import { CEPHY_URL, CHAINCREW_URL, MARKWORD_URL, WORDCROSSING_URL } from '@/lib/showcase';
import './site.css';

const nav = [
	{ href: '/#work', label: 'Work' },
	{ href: '/#games', label: 'Games' },
	{ href: '/#studio', label: 'Studio' },
	{ href: '/blog', label: 'Writing' }
];

export default function SiteLayout({ children }: { children: React.ReactNode }) {
	return (
		<div className="ed" id="top">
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
					<a href="/#contact" className="btn btn-ink nav-cta">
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
				<div className="wrap foot-in">
					<p>
						Blah Monster is a one-person art and software studio on Long Island, NY. Shipping things
						since 2023, drawing monsters for a lot longer.
					</p>
					<nav aria-label="Footer">
						<a href={MARKWORD_URL}>Markword</a>
						<a href={WORDCROSSING_URL}>Wordcrossing</a>
						<a href={CHAINCREW_URL}>Chain Crew</a>
						<a href={CEPHY_URL}>Cephy</a>
					</nav>
					<nav aria-label="Elsewhere">
						<a href="mailto:hello@blahmonster.com">Email</a>
						<a href="https://instagram.com/blahmonster" target="_blank" rel="noopener noreferrer">
							Instagram
						</a>
						<a href="https://github.com/blahmonster" target="_blank" rel="noopener noreferrer">
							GitHub
						</a>
						<a href="/portfolio">All projects</a>
					</nav>
					<small>© 2026 Blah Monster LLC</small>
				</div>
			</footer>
		</div>
	);
}
