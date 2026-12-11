import { getBlogBindings } from '@/lib/blog/cf';
import { getAllPosts } from '@/lib/blog/store';
import type { CSSProperties } from 'react';
import {
	ChainCrewPreview,
	CephyRadar,
	MarkwordPreview,
	WordcrossingPreview
} from '@/components/site/GamePreviews';
import { CEPHY_URL, CHAINCREW_URL, MARKWORD_URL, WORDCROSSING_URL, games, ticker } from '@/lib/showcase';

type Work = {
	num: string;
	name: string;
	tag: string;
	href?: string;
	external?: boolean;
};

const work: Work[] = [
	{ num: '001', name: 'Hank', tag: 'Mac App · 2026', href: '/portfolio/hank' },
	{ num: '002', name: 'Keepset ↗', tag: 'Web · 2026', href: 'https://keepset.io', external: true },
	{ num: '003', name: 'TapClick', tag: 'iOS & Watch · 2026', href: '/portfolio/tapclick' },
	{ num: '004', name: 'Markword ↗', tag: 'Web Game · 2026', href: MARKWORD_URL, external: true },
	{ num: '005', name: 'Wordcrossing ↗', tag: 'Web Game · 2026', href: WORDCROSSING_URL, external: true },
	{ num: '006', name: 'Cephy ↗', tag: 'Mac App · 2026', href: CEPHY_URL, external: true },
	{ num: '007', name: 'Chain Crew ↗', tag: 'Game · iOS, Android & Web · 2026', href: CHAINCREW_URL, external: true },
	{ num: '008', name: 'Editorial Spots', tag: 'Illustration · 2024' },
	{ num: '009', name: 'Brand Identity', tag: 'Branding · 2024', href: '/portfolio/lepizzapie' },
	{
		num: '010',
		name: 'Amazing Monster Coloring Book Vol 1 ↗',
		tag: 'Print · Amazon · 2023',
		href: 'https://www.amazon.com/Amazing-Monster-Coloring-Book-1/dp/B0BZFD19CK',
		external: true
	}
];

const previews = {
	markword: MarkwordPreview,
	wordcrossing: WordcrossingPreview,
	chaincrew: ChainCrewPreview
};

const cssVars = (vars: Record<string, string | number>) => vars as CSSProperties;

function Letters({ text, offset = 0 }: { text: string; offset?: number }) {
	return (
		<>
			{text.split('').map((ch, i) => (
				<span key={i} className="hl" style={cssVars({ '--i': i + offset })}>
					{ch}
				</span>
			))}
		</>
	);
}

const disciplines = [
	{
		name: 'Illustration',
		desc: 'Editorial spots, character work, mascots, zines. Pen, ink, iPad. B&W preferred.'
	},
	{
		name: 'Web Apps',
		desc: 'Marketing sites, landing pages, full-stack tools. React, Swift, FastAPI — whatever the job needs.'
	},
	{
		name: 'iOS & Mac Apps',
		desc: 'Native Swift, SwiftUI, Apple Silicon, on-device ML. Local-first by default.'
	},
	{
		name: 'Brand & Identity',
		desc: 'Logos, mascots, type systems. Opinions included, free of charge.'
	},
	{
		name: 'Hardware (Selectively)',
		desc: 'PCB design, embedded firmware, STM32. For the right project.'
	}
];

const faqs = [
	{ q: 'Who are you?', a: 'Gordon. Solo studio. Long Island, NY.' },
	{
		q: 'What is Blah Monster?',
		a: "The studio name. Also the mascot's name. I've been drawing monsters since the early 2000s. When I traveled, I'd draw monsters on walls and garbage cans and put stickers up wherever I went."
	},
	{ q: 'What do you charge?', a: "Depends on the project. Tell me what you're building." },
	{
		q: 'Why solo?',
		a: 'By choice. Small means close to the work, less overhead, fewer meetings.'
	},
	{
		q: 'Are you available?',
		a: 'Currently booking late 2026. Earlier slots open up sometimes — ask.'
	},
	{
		q: 'Can you do just illustration / just code?',
		a: 'Yes. Happy to do either alone, or both for the same project.'
	}
];

export const runtime = 'edge';
export const dynamic = 'force-dynamic';

export default async function HomePage() {
	const db = getBlogBindings()?.DB;
	const allPosts = await getAllPosts(db);
	const posts = allPosts.slice(0, 5).map((p) => ({
		date: p.date.replace(/-/g, '.'),
		name: p.title,
		tag: p.tag ?? 'post',
		href: `/blog/${p.slug}`
	}));
	const lastUpdated = allPosts[0]?.date.replace(/-/g, '.') ?? '2026.05.07';

	return (
		<>
			<section className="hero">
				<div className="hero-tag">
					<span className="hero-pill">
						<span className="status-dot" /> Now shipping
					</span>
					Art &amp; Software Studio
				</div>
				<h1 className="hero-title" aria-label="Blah Monster">
					<span aria-hidden="true">
						<Letters text="Blah" />
						<br />
						<Letters text="Monster" offset={4} />
						<span className="cursor" />
					</span>
				</h1>
				<p className="hero-body hero-rise" style={cssVars({ '--d': '0.55s' })}>
					One-person studio on Long Island, NY. I make <strong>illustration</strong>,{' '}
					<strong>web apps</strong>, <strong>iOS &amp; Mac software</strong>, and the
					occasional piece of hardware. Lately: <strong>three word games</strong> you can play
					right now, and <strong>Cephy</strong>, a network monitor for the Mac.
				</p>
				<p className="hero-body hero-rise" style={cssVars({ '--d': '0.7s' })}>
					Run by Gordon. Solo engineer, illustrator, and proud CEO.
				</p>
				<div className="cta-row hero-rise" style={cssVars({ '--d': '0.85s' })}>
					<a href="#play" className="cta solid">
						Play the games →
					</a>
					<a href="#cephy" className="cta">
						Meet Cephy
					</a>
					<a href="#contact" className="cta">
						Start a project
					</a>
				</div>
				<div className="hero-meta hero-rise" style={cssVars({ '--d': '1s' })}>
					Last updated: {lastUpdated}
				</div>
			</section>

			<div className="ticker" aria-label="What's been built lately">
				<div className="ticker-track">
					{[0, 1].map((copy) => (
						<ul key={copy} aria-hidden={copy === 1 ? true : undefined}>
							{ticker.map((t) => (
								<li key={t}>{t}</li>
							))}
						</ul>
					))}
				</div>
			</div>

			<section id="play" className="play">
				<div data-reveal>
					<div className="sec-num">/ 01</div>
					<h2 className="sec-title">
						Play <span className="meta">3 word games · free in your browser</span>
					</h2>
					<p className="sec-lede">
						Three word games, each built from the dictionary up. They run on any phone, with
						nothing to install.
					</p>
				</div>
				<div className="game-grid">
					{games.map((g, i) => {
						const Preview = previews[g.id];
						return (
							<a
								key={g.id}
								href={g.url}
								target="_blank"
								rel="noopener noreferrer"
								className={`game-card game-card--${g.id}`}
								data-reveal
								data-tilt="5"
								style={cssVars({ '--stagger': `${i * 110}ms` })}
							>
								<div className="game-screen">
									<Preview />
								</div>
								<div className="game-body">
									<div className="game-meta">
										<span>{g.num}</span>
										<span>{g.kind}</span>
									</div>
									<h3 className="game-name">{g.name}</h3>
									<p className="game-blurb">{g.blurb}</p>
									<ul className="game-facts">
										{g.facts.map((f) => (
											<li key={f}>{f}</li>
										))}
									</ul>
									<span className="game-cta">
										{g.cta} <span className="arrow">↗</span>
									</span>
								</div>
								<span className="game-spot" aria-hidden="true" />
							</a>
						);
					})}
				</div>
			</section>

			<section id="cephy" className="cephy" data-reveal>
				<div className="cephy-inner">
					<div className="cephy-copy">
						<div className="cephy-kicker">
							{/* eslint-disable-next-line @next/next/no-img-element */}
							<img src="/portfolio/cephy-icon.png" alt="" width={44} height={44} />
							<span>/ 02 · Mac App</span>
						</div>
						<h2 className="cephy-title">
							Cephy<span className="cephy-dot">.</span>
						</h2>
						<p className="cephy-lede">
							A network monitor for the Mac. See every connection each app makes, and who
							it&apos;s talking to. Block the trackers. Blend in.
						</p>
						<ul className="cephy-points">
							<li>A Privacy Report for every app, not just your browser</li>
							<li>Blocks tracking companies in every app</li>
							<li>Explains each connection in plain English</li>
							<li>Safari extension that strips tracking tags</li>
							<li>Runs entirely on your Mac. $25 once.</li>
						</ul>
						<div className="cta-row">
							<a href={CEPHY_URL} target="_blank" rel="noopener noreferrer" className="cta cta-cephy">
								Get Cephy ↗
							</a>
							<a
								href={`${CEPHY_URL}/network-monitor-for-mac`}
								target="_blank"
								rel="noopener noreferrer"
								className="cta cta-ghost"
							>
								How it works
							</a>
						</div>
					</div>
					<div className="cephy-visual">
						<CephyRadar />
						<div className="cephy-legend">
							<span>
								<i className="ok" /> allowed
							</span>
							<span>
								<i className="no" /> tracker blocked
							</span>
						</div>
					</div>
				</div>
				<figure className="cephy-shot" data-reveal>
					{/* eslint-disable-next-line @next/next/no-img-element */}
					<img
						src="/portfolio/cephy-privacy-report.webp"
						alt="Cephy's Privacy Report: 9 apps made 6,907 connections to 8 companies in 7 days; 583 tracker connections blocked"
						width={1400}
						height={848}
						loading="lazy"
						decoding="async"
					/>
					<figcaption>FIG.&nbsp;2 — Cephy&apos;s Privacy Report, one week on a real Mac.</figcaption>
				</figure>
			</section>

			<section className="stats" data-reveal aria-label="By the numbers">
				<div className="stat">
					<b data-count="10">10</b>
					<span>things shipped since 2023</span>
				</div>
				<div className="stat">
					<b data-count="190000">190,000</b>
					<span>words Markword knows</span>
				</div>
				<div className="stat">
					<b data-count="24000">24,000</b>
					<span>clued words behind Wordcrossing</span>
				</div>
				<div className="stat">
					<b data-count="1">1</b>
					<span>person doing all of it</span>
				</div>
			</section>

			<section id="work" data-reveal>
				<div className="sec-num">/ 03</div>
				<h2 className="sec-title">
					Recent Work <span className="meta">2023—2026</span>
				</h2>
				<ol className="work-list">
					{work.map((w, i) => (
						<li key={w.num} className="work-row" style={cssVars({ '--stagger': `${i * 45}ms` })}>
							<span className="work-num">{w.num}</span>
							<span className="work-name">
								{w.href ? (
									<a
										href={w.href}
										target={w.external ? '_blank' : undefined}
										rel={w.external ? 'noopener noreferrer' : undefined}
									>
										{w.name}
									</a>
								) : (
									w.name
								)}
							</span>
							<span className="work-tag">{w.tag}</span>
						</li>
					))}
				</ol>
				<a href="/portfolio" className="more-link">
					→ See archive
				</a>
			</section>

			<hr />

			<section id="writing" data-reveal>
				<div className="sec-num">/ 04</div>
				<h2 className="sec-title">
					Writing <span className="meta">recent posts</span>
				</h2>
				<ol className="post-list" style={{ listStyle: 'none' }}>
					{posts.map((p) => (
						<li key={p.href}>
							<a href={p.href} className="post-row">
								<span className="post-date">{p.date}</span>
								<span className="post-name">{p.name}</span>
								<span className="post-tag">{p.tag}</span>
							</a>
						</li>
					))}
				</ol>
				<a href="/blog" className="more-link">
					→ Archive · RSS
				</a>
			</section>

			<hr />

			<section data-reveal>
				<div className="sec-num">/ 05</div>
				<h2 className="sec-title">What I Do</h2>
				{disciplines.map((d) => (
					<div key={d.name} className="disc">
						<div className="disc-name">{d.name}</div>
						<div className="disc-desc">{d.desc}</div>
					</div>
				))}
			</section>

			<div className="monster-block" data-reveal>
				{/* eslint-disable-next-line @next/next/no-img-element */}
				<img
					src="/brand/blahmonster-animated.gif"
					alt="Blah Monster animated mark"
					width={443}
					height={480}
					className="monster-mark"
					decoding="async"
				/>
				<div className="monster-caption">
					FIG.&nbsp;1 — <span className="name">Blah</span>, studio mascot. Grumpy on purpose.
				</div>
			</div>

			<section data-reveal>
				<div className="sec-num">/ 06</div>
				<h2 className="sec-title">About</h2>
				{faqs.map((f) => (
					<div key={f.q} className="qa">
						<div className="q">{f.q}</div>
						<div className="a">{f.a}</div>
					</div>
				))}
			</section>

			<hr />

			<section id="contact" data-reveal>
				<div className="sec-num">/ 07</div>
				<h2 className="sec-title">Contact</h2>
				<p
					style={{
						marginBottom: 20,
						maxWidth: '60ch',
						lineHeight: 1.65
					}}
				>
					Tell me what you&apos;re building. Include rough scope, timeline, budget if you have
					one. I reply within 2 business days.
				</p>
				<dl className="contact-grid">
					<dt>Email</dt>
					<dd>
						<a href="mailto:hello@blahmonster.com">hello@blahmonster.com</a>
					</dd>
					<dt>Instagram</dt>
					<dd>
						<a href="https://instagram.com/blahmonster" target="_blank" rel="noopener noreferrer">
							@blahmonster
						</a>
					</dd>
					<dt>GitHub</dt>
					<dd>
						<a href="https://github.com/blahmonster" target="_blank" rel="noopener noreferrer">
							github.com/blahmonster
						</a>
					</dd>
					<dt>Location</dt>
					<dd>Long Island, NY</dd>
				</dl>
			</section>
		</>
	);
}
