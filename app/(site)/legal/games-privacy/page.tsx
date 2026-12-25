import type { Metadata } from 'next';

export const metadata: Metadata = {
	title: 'Games privacy policy',
	description:
		'What Chain Crew, Markword and Wordcrossing keep about you, why, and how to have it deleted.'
};

export default function GamesPrivacyPage() {
	return (
		<div className="wrap">
			<article className="article">
				<header className="page-head">
					<h1 className="display-2">Games privacy policy</h1>
					<p className="page-date">Chain Crew, Markword and Wordcrossing · December 25, 2026</p>
				</header>

				<div className="prose">
					<p>
						This covers Chain Crew, Markword and Wordcrossing, on the web and as apps. They&rsquo;re
						made by Blah Monster LLC. There are no ads in them, we don&rsquo;t sell anything about
						you, and we don&rsquo;t track you across other apps or websites. None of them asks for
						your email address, phone number, contacts or photos.
					</p>

					<h2>What all three games keep</h2>
					<ul>
						<li>
							<strong>A random ID</strong> made on your device. It isn&rsquo;t your device&rsquo;s
							own ID, and we can&rsquo;t tell from it who you are.
						</li>
						<li>
							<strong>How the games are played,</strong> filed under that random ID: things like
							opening a puzzle, finishing it, how long it took, and words that didn&rsquo;t count.
							We use this to fix puzzles that are too hard and to see what people enjoy.
						</li>
						<li>
							<strong>Your country,</strong> worked out from your connection when an event arrives.
							We don&rsquo;t store your IP address.
						</li>
						<li>
							<strong>Your daily results,</strong> so we can show how you did against everyone else.
							Other players see totals, never you.
						</li>
					</ul>
					<p>
						On the web, if your browser sends Do Not Track or Global Privacy Control, we don&rsquo;t
						record how you play. Your streaks and settings are saved on your own device.
					</p>

					<h2>What Chain Crew adds</h2>
					<p>
						You can play the daily chain without a profile. To join a crew you pick a name, which
						can be anything. We then keep that name, your crews and your results. People in your
						crews see your name and results. Crew names show on a public leaderboard. If you report
						a name, we keep the report until we&rsquo;ve looked at it.
					</p>

					<h2>Reminders</h2>
					<p>
						The daily reminder in the Markword and Wordcrossing apps is set on your phone. Nothing
						about it is sent to us.
					</p>

					<h2>Who else is involved</h2>
					<p>
						The games run on Cloudflare, which handles your connection, including your IP address,
						to deliver the game and keep bots out. Markword and Wordcrossing use its Turnstile
						check for that. The Markword and Wordcrossing pages load their lettering from Google
						Fonts, so Google sees your IP address when they do. If you got a game from the App
						Store, Apple may share crash reports and usage numbers with us when you&rsquo;ve agreed
						to that on your device.
					</p>

					<h2>Deleting it</h2>
					<p>
						In Chain Crew, open the settings gear and choose <strong>Delete my profile</strong>.
						Your name, results and crew places are removed from our database right away. Your name
						can stay on a crew&rsquo;s live board until a day after they last play live. The anonymous play
						records aren&rsquo;t connected to your profile. For anything else, write to us.
					</p>

					<h2>Children</h2>
					<p>
						The games are for a general audience and aren&rsquo;t aimed at children under 13. If you
						think a child has put personal details in a name, tell us and we&rsquo;ll remove it.
					</p>

					<h2>Changes and questions</h2>
					<p>
						If this changes, we&rsquo;ll update this page and its date. Questions, or anything you
						want deleted:{' '}
						<a href="mailto:hello@blahmonster.com?subject=Games%20privacy">hello@blahmonster.com</a>.
					</p>
				</div>
			</article>
		</div>
	);
}
