import { getBlogBindings } from '@/lib/blog/cf';
import { getAllPosts } from '@/lib/blog/store';
import BlahTriptych, { Blah } from '@/components/site/BlahTriptych';
import ColorBlah from '@/components/site/ColorBlah';
import { WordcrossingSign } from '@/components/site/GamePreviews';
import MarkwordDemo from '@/components/site/MarkwordDemo';
import TempoDemo from '@/components/site/TempoDemo';
import { CEPHY_URL, CHAINCREW_URL, MARKWORD_URL, WORDCROSSING_URL } from '@/lib/showcase';

const TAPCLICK_URL = 'https://apps.apple.com/us/app/tapclick-metronome-watch/id6767588626';
const COLORING_URL = 'https://www.amazon.com/Amazing-Monster-Coloring-Book-1/dp/B0BZFD19CK';

const alsoMade = [
	{
		title: 'Hank',
		kind: 'Mac app',
		blurb: 'An AI agent for the Mac that helps you get things done.',
		href: '/portfolio/hank'
	},
	{
		title: 'Keepset',
		kind: 'Web app',
		blurb: 'Connecting people with mental-health professionals. Simple, secure, accessible.',
		href: '/portfolio/keepset'
	},
	{
		title: 'Editorial spots',
		kind: 'Illustration',
		blurb: 'Commissions in pen, ink and iPad. Mostly black and white.',
		href: '/portfolio/editorial-spots'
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
		desc: 'Marketing sites, landing pages and full-stack tools. React, Next.js, Swift, FastAPI, whatever the job needs.'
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
		name: 'CAD & hardware',
		desc: 'CAD design for parts and enclosures, plus PCB design and embedded firmware on STM32, for the right project.'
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
	{ q: 'Are you available?', a: 'Ask. Tell me what you have in mind and when you need it.' },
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
		href: `/blog/${p.slug}`
	}));

	return (
		<>
			{/* ---------- Hero: one monster, three ways ---------- */}
			<section className="hero">
				<div className="hero-copy">
					<h1 className="display-1">
						Apps, art <br />
						&amp; everything <br />
						in between.
					</h1>
					<p className="lede">
						I design and build applications, and make art, illustration and CAD drawings for
						projects and commissions.
					</p>
					<div className="btn-row">
						<a href="#contact" className="btn btn-ink">
							Start a project
						</a>
						<a href="#work" className="text-link">
							See the work
						</a>
					</div>
				</div>
				<BlahTriptych />
			</section>

			<div id="work">
				{/* ---------- Cephy ---------- */}
				<section id="cephy" className="room room-cephy">
					<div className="wrap">
						<div className="cephy-top">
							<h2 className="display-1">See who your Mac is talking to.</h2>
							<div>
								<p className="lede">
									Cephy is a network monitor for the Mac. It shows every connection each app makes,
									explains it in plain English, and quietly blocks the trackers.
								</p>
								<div className="btn-row">
									<a href={CEPHY_URL} target="_blank" rel="noopener noreferrer" className="btn btn-mint">
										Get Cephy
									</a>
									<a
										href={`${CEPHY_URL}/network-monitor-for-mac`}
										target="_blank"
										rel="noopener noreferrer"
										className="text-link"
									>
										How it works
									</a>
								</div>
							</div>
						</div>
						{/* eslint-disable-next-line @next/next/no-img-element */}
						<img
							className="cephy-shot"
							src="/portfolio/cephy-privacy-report.webp"
							alt="Cephy's Privacy Report for one week on a real Mac"
							width={1400}
							height={848}
							loading="lazy"
							decoding="async"
						/>
						<ul className="cephy-points">
							{cephyPoints.map((p) => (
								<li key={p.title}>
									<h3>{p.title}</h3>
									<p>{p.desc}</p>
								</li>
							))}
						</ul>
					</div>
				</section>

				{/* ---------- Games ---------- */}
				<section id="games" className="room room-markword">
					<div className="wrap split">
						<div className="room-copy">
							<h2 className="display-2">Markword</h2>
							<p className="lede">
								A word search you play like a highlighter on a notebook page. Go on, this one works.
							</p>
							<a href={MARKWORD_URL} target="_blank" rel="noopener noreferrer" className="btn btn-ink">
								Play today’s page
							</a>
						</div>
						<MarkwordDemo />
					</div>
				</section>

				<div className="pair">
					<section className="room room-chaincrew">
						<div className="room-copy">
							<h2 className="display-2">Chain Crew</h2>
							<p className="lede">
								A daily word chain you solve together, live. Sun, flower, pot, hole. On iPhone,
								Android and the web.
							</p>
							<a href={CHAINCREW_URL} target="_blank" rel="noopener noreferrer" className="btn btn-coral">
								Play today’s chain
							</a>
						</div>
						{/* eslint-disable-next-line @next/next/no-img-element */}
						<img
							className="phone"
							src="/portfolio/chaincrew-app.webp"
							alt="Today's Chain Crew puzzle on an iPhone, from FINGER down to CABINET"
							width={780}
							height={1328}
							loading="lazy"
							decoding="async"
						/>
					</section>
					<section className="room room-wordcrossing">
						<div className="room-copy">
							<h2 className="display-2">Word&shy;crossing</h2>
							<p className="lede">
								A daily crossword dressed as road signs. Same puzzle for everyone, timed and ranked.
							</p>
							<a
								href={WORDCROSSING_URL}
								target="_blank"
								rel="noopener noreferrer"
								className="btn btn-ink"
							>
								Play today’s crossword
							</a>
						</div>
						<WordcrossingSign />
					</section>
				</div>

				{/* ---------- TapClick ---------- */}
				<section className="room room-tapclick">
					<div className="wrap split">
						<TempoDemo />
						<div className="room-copy">
							<h2 className="display-2">TapClick</h2>
							<p className="lede">
								A metronome for iPhone and Apple Watch, built by a drummer. It taps the beat on your
								wrist.
							</p>
							<a href={TAPCLICK_URL} target="_blank" rel="noopener noreferrer" className="btn btn-paper">
								Get it on the App Store
							</a>
						</div>
					</div>
				</section>

				{/* ---------- Drawing ---------- */}
				<div className="pair">
					<section className="room room-coloring">
						<ColorBlah />
						<div className="room-copy">
							<h2 className="display-2">Amazing Monster Coloring Book</h2>
							<p className="lede">
								Color in Blah right here, then get the whole book of monsters. Vol. 1 is on Amazon.
							</p>
							<a href={COLORING_URL} target="_blank" rel="noopener noreferrer" className="btn btn-ink">
								Buy it on Amazon
							</a>
						</div>
					</section>
					<section className="room room-pizza">
						{/* eslint-disable-next-line @next/next/no-img-element */}
						<img
							src="/portfolio/le-pizza-pie-brand.png"
							alt="Le Pizza Pie's mark: a laughing Buddha holding up a pizza"
							width={560}
							height={690}
							loading="lazy"
							decoding="async"
						/>
						<div className="room-copy">
							<h2 className="display-2">Le Pizza Pie</h2>
							<p className="lede">
								A hand-drawn mascot for a friend’s pizza catering business in Huntington, New York.
							</p>
							<a href="/portfolio/lepizzapie" className="btn btn-ink">
								See the project
							</a>
						</div>
					</section>
				</div>

				<section className="wrap also">
					<ul className="rows">
						{alsoMade.map((w) => (
							<li key={w.title}>
								<a href={w.href}>
									<span className="row-title">{w.title}</span>
									<span className="row-text">{w.blurb}</span>
									<span className="row-side">{w.kind}</span>
								</a>
							</li>
						))}
					</ul>
					<a href="/portfolio" className="text-link">
						See all projects
					</a>
				</section>
			</div>

			{/* ---------- Studio ---------- */}
			<section id="studio" className="wrap section studio">
				<h2 className="display-2">One person, every part of the job</h2>
				<dl className="skills">
					{disciplines.map((d) => (
						<div key={d.name}>
							<dt>{d.name}</dt>
							<dd>{d.desc}</dd>
						</div>
					))}
				</dl>
			</section>

			{/* ---------- About ---------- */}
			<section id="about" className="room room-about">
				<div className="wrap about">
					<Blah className="about-blah" />
					<div>
						<blockquote className="display-3">
							I’ve been drawing monsters on walls, garbage cans and sticker paper since the early
							2000s. These days they ship as software too.
						</blockquote>
						<div className="faq">
							{faqs.map((f) => (
								<details key={f.q}>
									<summary>{f.q}</summary>
									<p>{f.a}</p>
								</details>
							))}
						</div>
					</div>
				</div>
			</section>

			{/* ---------- Writing ---------- */}
			<section id="writing" className="wrap section">
				<div className="sec-head">
					<h2 className="display-2">Notes from the workbench</h2>
					<a href="/blog" className="text-link">
						All writing
					</a>
				</div>
				<ul className="rows rows-posts">
					{posts.map((p) => (
						<li key={p.href}>
							<a href={p.href}>
								<span className="row-title">{p.name}</span>
								<span className="row-side">{p.date}</span>
							</a>
						</li>
					))}
				</ul>
			</section>

			{/* ---------- Contact ---------- */}
			<section id="contact" className="room room-contact">
				<div className="wrap">
					<h2 className="display-1">Have something in mind?</h2>
					<p className="lede">
						Tell me what you&apos;re building: rough scope, timeline, and budget if you have one. I
						reply within two business days.
					</p>
					<a href="mailto:hello@blahmonster.com" className="contact-email">
						hello@blahmonster.com
					</a>
				</div>
			</section>
		</>
	);
}
