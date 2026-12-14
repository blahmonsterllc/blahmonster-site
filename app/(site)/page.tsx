import { getBlogBindings } from '@/lib/blog/cf';
import { getAllPosts } from '@/lib/blog/store';
import type { CSSProperties } from 'react';
import { CephyRadar } from '@/components/site/GamePreviews';
import { SectionHead, WorkTile } from '@/components/site/Editorial';
import { projectMedia } from '@/components/site/projectMedia';
import { CEPHY_URL, CHAINCREW_URL, MARKWORD_URL, WORDCROSSING_URL } from '@/lib/showcase';

const cssVars = (vars: Record<string, string | number>) => vars as CSSProperties;

type Selected = {
	slug: string;
	title: string;
	kind: string;
	year: number;
	blurb: string;
	href: string;
	span?: 4 | 5 | 7;
	tall?: boolean;
	cta?: string;
};

// The homepage's showcase, in order. Pictures and colours come from projectMedia.
const selected: Selected[] = [
	{
		slug: 'cephy',
		title: 'Cephy',
		kind: 'Mac app',
		year: 2026,
		blurb: 'A network monitor for the Mac. See every connection each app makes, and block the trackers.',
		href: CEPHY_URL,
		span: 7,
		tall: true
	},
	{
		slug: 'chaincrew',
		title: 'Chain Crew',
		kind: 'Word game · iOS, Android & web',
		year: 2026,
		blurb: 'A daily word chain you solve together, live. Sun → flower → pot → hole.',
		href: CHAINCREW_URL,
		span: 5,
		tall: true,
		cta: 'Play today’s chain'
	},
	{
		slug: 'markword',
		title: 'Markword',
		kind: 'Word search · Web',
		year: 2026,
		blurb: 'Play it like a highlighter on a notebook page. Every real word counts.',
		href: MARKWORD_URL,
		cta: 'Play Markword'
	},
	{
		slug: 'wordcrossing',
		title: 'Wordcrossing',
		kind: 'Daily crossword · Web',
		year: 2026,
		blurb: 'A daily crossword dressed as road signs, timed and ranked.',
		href: WORDCROSSING_URL,
		cta: 'Play Wordcrossing'
	},
	{
		slug: 'tapclick',
		title: 'TapClick',
		kind: 'iOS & Apple Watch',
		year: 2026,
		blurb: 'A metronome built by a drummer, that taps on your wrist.',
		href: '/portfolio/tapclick'
	},
	{
		slug: 'hank',
		title: 'Hank',
		kind: 'Mac app',
		year: 2026,
		blurb: 'An AI agent for the Mac that helps you get things done.',
		href: '/portfolio/hank'
	},
	{
		slug: 'keepset',
		title: 'Keepset',
		kind: 'Web app',
		year: 2026,
		blurb: 'Connecting people with mental-health professionals. Simple, secure, accessible.',
		href: 'https://keepset.io'
	},
	{
		slug: 'lepizzapie',
		title: 'Le Pizza Pie',
		kind: 'Brand identity',
		year: 2024,
		blurb: 'A hand-drawn Buddha mascot for a friend’s pizza catering business.',
		href: '/portfolio/lepizzapie'
	}
];

const disciplines = [
	{
		name: 'Games',
		desc: 'Daily puzzles and word games for the web, iOS and Android, built from the dictionary up and tuned until they feel right in the hand.'
	},
	{
		name: 'Mac & iOS apps',
		desc: 'Native Swift and SwiftUI on Apple Silicon. On-device machine learning, local-first by default, and nothing sent where it doesn’t need to go.'
	},
	{
		name: 'Web apps',
		desc: 'Marketing sites, landing pages and full-stack tools. React, Next.js, Swift, FastAPI — whatever the job needs.'
	},
	{
		name: 'Illustration',
		desc: 'Editorial spots, character work, mascots and zines. Pen, ink and iPad, black and white preferred.'
	},
	{
		name: 'Brand & identity',
		desc: 'Logos, mascots and type systems, with opinions included free of charge.'
	},
	{
		name: 'Hardware, selectively',
		desc: 'PCB design and embedded firmware on STM32, for the right project.'
	}
];

const faqs = [
	{ q: 'Who are you?', a: 'Gordon: engineer, illustrator and proud CEO of a studio of one, on Long Island, NY.' },
	{
		q: 'What is Blah Monster?',
		a: "The studio's name, and the mascot's. I've been drawing monsters since the early 2000s. When I traveled, I'd draw them on walls and garbage cans and put stickers up wherever I went."
	},
	{ q: 'What do you charge?', a: "It depends on the project. Tell me what you're building." },
	{ q: 'Why solo?', a: 'By choice. Small means close to the work, less overhead and fewer meetings.' },
	{ q: 'Are you available?', a: 'Booking late 2026. Earlier slots open up sometimes, so ask.' },
	{
		q: 'Can you do just illustration, or just code?',
		a: 'Yes. Either one on its own, or both for the same project.'
	}
];

const cephyPoints = [
	{ title: 'A Privacy Report for every app', desc: 'Not just your browser: every app on your Mac, and who each one talks to.' },
	{ title: 'Blocks trackers everywhere', desc: 'Tracking companies are stopped in every app, not only in Safari.' },
	{ title: 'Plain English', desc: 'Each connection explained in words a person can read.' },
	{ title: 'Stays on your Mac', desc: 'Runs entirely on your machine. $25, once.' }
];

export const runtime = 'edge';
export const dynamic = 'force-dynamic';

export default async function HomePage() {
	const db = getBlogBindings()?.DB;
	const allPosts = await getAllPosts(db);
	const posts = allPosts.slice(0, 4).map((p) => ({
		date: new Date(`${p.date}T12:00:00Z`).toLocaleDateString('en-US', {
			month: 'short',
			day: 'numeric',
			year: 'numeric',
			timeZone: 'UTC'
		}),
		name: p.title,
		tag: p.tag ?? 'post',
		href: `/blog/${p.slug}`
	}));

	return (
		<>
			{/* ---------- Hero ---------- */}
			<section className="hero wrap">
				<div className="hero-grid">
					<div className="hero-copy">
						<div className="kicker hero-in" style={cssVars({ '--d': '0s' })}>
							<span className="status-dot" /> Booking late 2026 · Long Island, NY
						</div>
						<h1 className="display-1">
							<span className="line">
								<span className="hero-in" style={cssVars({ '--d': '0.05s' })}>
									Games, apps
								</span>
							</span>
							<span className="line">
								<span className="hero-in" style={cssVars({ '--d': '0.15s' })}>
									&amp; drawings,
								</span>
							</span>
							<span className="line">
								<span className="hero-in" style={cssVars({ '--d': '0.25s' })}>
									<em>made by hand.</em>
								</span>
							</span>
						</h1>
					</div>
					<div className="hero-side hero-in" style={cssVars({ '--d': '0.45s' })}>
						<p className="lede">
							Blah Monster is a one-person art and software studio. I design and build word
							games you can play right now, a privacy tool for the Mac, apps for the web and
							iPhone, and I&apos;ve been drawing monsters since the early 2000s.
						</p>
						<div className="btn-row">
							<a href="#work" className="pill pill-ink">
								See the work
							</a>
							<a href="#contact" className="pill pill-line">
								Start a project
							</a>
						</div>
					</div>
				</div>
				<div className="hero-strip hero-in" style={cssVars({ '--d': '0.6s' })}>
					<span>Word games</span>
					<span>Mac &amp; iOS apps</span>
					<span>Web apps</span>
					<span>Illustration</span>
					<span>Brand identity</span>
					<span>Hardware</span>
				</div>
			</section>

			{/* ---------- Selected work ---------- */}
			<section id="work" className="section wrap">
				<SectionHead
					index="01"
					label="Selected work"
					title={
						<>
							Things I&apos;ve shipped <em>lately</em>
						</>
					}
					aside={
						<a href="/portfolio" className="text-link">
							All projects →
						</a>
					}
				/>
				<div className="bento">
					{selected.map((w, i) => {
						const { media, tone } = projectMedia(w.slug, w.title);
						return (
							<WorkTile
								key={w.slug}
								href={w.href}
								title={w.title}
								kind={w.kind}
								year={w.year}
								blurb={w.blurb}
								cta={w.cta}
								span={w.span}
								tall={w.tall}
								tone={tone}
								media={media}
								stagger={w.span === 4 ? (i % 3) * 80 : i * 80}
							/>
						);
					})}
				</div>
			</section>

			{/* ---------- Cephy ---------- */}
			<section id="cephy" className="feature wrap">
				<div className="feature-panel" data-reveal>
					<div className="feature-grid">
						<div className="feature-copy">
							<div className="kicker kicker-light">
								{/* eslint-disable-next-line @next/next/no-img-element */}
								<img src="/portfolio/cephy-icon.png" alt="" width={36} height={36} />
								<span>02</span>
								<span>Featured · Mac app</span>
							</div>
							<h2 className="display-2">
								See who your Mac is <em>talking to.</em>
							</h2>
							<p className="lede">
								Cephy is a network monitor for the Mac. It shows every connection each app makes,
								explains it in plain English, and quietly blocks the trackers.
							</p>
							<div className="btn-row">
								<a href={CEPHY_URL} target="_blank" rel="noopener noreferrer" className="pill pill-mint">
									Get Cephy ↗
								</a>
								<a
									href={`${CEPHY_URL}/network-monitor-for-mac`}
									target="_blank"
									rel="noopener noreferrer"
									className="pill pill-ghost"
								>
									How it works
								</a>
							</div>
						</div>
						<div className="feature-visual">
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
					<ul className="feature-points">
						{cephyPoints.map((p, i) => (
							<li key={p.title} data-reveal style={cssVars({ '--stagger': `${i * 70}ms` })}>
								<h3>{p.title}</h3>
								<p>{p.desc}</p>
							</li>
						))}
					</ul>
				</div>
			</section>

			{/* ---------- Studio ---------- */}
			<section id="studio" className="section wrap">
				<SectionHead
					index="03"
					label="The studio"
					title={
						<>
							One person, <em>every</em> part of the job
						</>
					}
				/>
				<div className="studio-grid">
					{disciplines.map((d, i) => (
						<div key={d.name} className="discipline" data-reveal style={cssVars({ '--stagger': `${(i % 3) * 70}ms` })}>
							<span className="discipline-num">{String(i + 1).padStart(2, '0')}</span>
							<h3>{d.name}</h3>
							<p>{d.desc}</p>
						</div>
					))}
				</div>
				<dl className="numbers" data-reveal aria-label="By the numbers">
					<div>
						<dt>
							<span data-count="10">10</span>
						</dt>
						<dd>things shipped since 2023</dd>
					</div>
					<div>
						<dt>
							<span data-count="190000">190,000</span>
						</dt>
						<dd>words Markword knows</dd>
					</div>
					<div>
						<dt>
							<span data-count="24000">24,000</span>
						</dt>
						<dd>clued words behind Wordcrossing</dd>
					</div>
					<div>
						<dt>
							<span data-count="1">1</span>
						</dt>
						<dd>person doing all of it</dd>
					</div>
				</dl>
			</section>

			{/* ---------- About ---------- */}
			<section id="about" className="section wrap about">
				<figure className="about-art" data-reveal>
					{/* eslint-disable-next-line @next/next/no-img-element */}
					<img
						src="/brand/blahmonster-animated.gif"
						alt="Blah, the studio mascot"
						width={443}
						height={480}
						decoding="async"
						loading="lazy"
					/>
					<figcaption>Blah, studio mascot. Grumpy on purpose.</figcaption>
				</figure>
				<div className="about-copy">
					<div className="kicker" data-reveal>
						<span>04</span>
						<span>About</span>
					</div>
					<blockquote className="pull" data-reveal>
						“I&apos;ve been drawing monsters on walls, garbage cans and sticker paper since the
						early 2000s. These days they <em>ship as software</em> too.”
					</blockquote>
					<div className="faq" data-reveal>
						{faqs.map((f) => (
							<details key={f.q}>
								<summary>{f.q}</summary>
								<p>{f.a}</p>
							</details>
						))}
					</div>
				</div>
			</section>

			{/* ---------- Writing ---------- */}
			<section id="writing" className="section wrap">
				<SectionHead
					index="05"
					label="Writing"
					title={
						<>
							Notes from the <em>workbench</em>
						</>
					}
					aside={
						<a href="/blog" className="text-link">
							All writing →
						</a>
					}
				/>
				<ol className="posts">
					{posts.map((p, i) => (
						<li key={p.href} data-reveal style={cssVars({ '--stagger': `${i * 60}ms` })}>
							<a href={p.href}>
								<span className="post-date">{p.date}</span>
								<span className="post-title">{p.name}</span>
								<span className="post-tag">{p.tag}</span>
								<span className="post-arrow" aria-hidden="true">
									→
								</span>
							</a>
						</li>
					))}
				</ol>
			</section>

			{/* ---------- Contact ---------- */}
			<section id="contact" className="contact wrap">
				<div className="contact-panel" data-reveal>
					<div className="kicker">
						<span>06</span>
						<span>Contact</span>
					</div>
					<h2 className="display-1 contact-title">
						Have something <em>in mind?</em>
					</h2>
					<p className="lede">
						Tell me what you&apos;re building: rough scope, timeline, and budget if you have one. I
						reply within two business days.
					</p>
					<a href="mailto:hello@blahmonster.com" className="contact-email">
						hello@blahmonster.com <span aria-hidden="true">→</span>
					</a>
					<div className="contact-links">
						<a href="https://instagram.com/blahmonster" target="_blank" rel="noopener noreferrer">
							Instagram ↗
						</a>
						<a href="https://github.com/blahmonster" target="_blank" rel="noopener noreferrer">
							GitHub ↗
						</a>
						<span>Long Island, NY</span>
					</div>
				</div>
			</section>
		</>
	);
}
