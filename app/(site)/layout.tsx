import Image from 'next/image';
import MotionRoot from '@/components/site/MotionRoot';
import './showcase.css';

const nav = [
	{ href: '/#play', label: 'Play' },
	{ href: '/#cephy', label: 'Cephy' },
	{ href: '/#work', label: 'Work' },
	{ href: '/blog', label: 'Writing' },
	{ href: '/#contact', label: 'Contact' }
];

export default function SiteLayout({ children }: { children: React.ReactNode }) {
	return (
		<>
			{/* Hide reveal-on-scroll content only once we know JS will run. */}
			<script
				dangerouslySetInnerHTML={{
					__html: "document.documentElement.classList.add('js-motion')"
				}}
			/>
			<div className="scroll-progress" aria-hidden="true" />
			<div className="frame">
				<header className="head">
					<div className="head-left">
						<a href="/">
							<span className="mark">
								<Image
									src="/brand/blahmonster-logo.svg"
									alt="Blah Monster mark"
									width={40}
									height={40}
									priority
								/>
							</span>
							<span className="domain domain-brand">Blahmonster.com</span>
						</a>
					</div>
					<div className="head-right">
						<div className="status">
							<span className="status-dot" /> Booking late 2026
						</div>
						<div>Long Island, NY / Est. 2023</div>
					</div>
				</header>

				<nav className="site-nav" aria-label="Main">
					{nav.map((n) => (
						<a key={n.href} href={n.href}>
							{n.label}
						</a>
					))}
				</nav>

				{children}

				<footer className="foot">
					<div>© 2026 Blah Monster LLC</div>
					<div>
						<a href="#">↑ Back to top</a>
					</div>
				</footer>
			</div>
			<MotionRoot />
		</>
	);
}
