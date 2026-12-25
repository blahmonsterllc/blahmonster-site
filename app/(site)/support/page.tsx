import type { Metadata } from 'next';

export const metadata: Metadata = {
	title: 'Help with our apps and games',
	description: 'Help with Chain Crew, Markword, Wordcrossing and TapClick, and how to reach us.'
};

export default function SupportPage() {
	return (
		<div className="wrap">
			<article className="article">
				<header className="page-head">
					<h1 className="display-2">Help</h1>
					<p className="page-date">For our apps and games</p>
				</header>

				<div className="prose">
					<p>
						Write to <a href="mailto:hello@blahmonster.com?subject=Help">hello@blahmonster.com</a>{' '}
						and say which app you&rsquo;re using and what happened. A screenshot helps.
					</p>

					<h2>My streak or stats are gone</h2>
					<p>
						They&rsquo;re saved on the device you play on, so they don&rsquo;t follow you to a new
						phone or from the website to the app. Clearing your browser&rsquo;s data or deleting the
						app removes them.
					</p>

					<h2>The game says I&rsquo;m offline</h2>
					<p>
						Markword and Wordcrossing check your words online, so they need a connection. Once
						you&rsquo;re back online, tap <strong>Try again</strong>.
					</p>

					<h2>When does the new puzzle arrive?</h2>
					<p>
						Markword and Wordcrossing change over at midnight in New York. Chain Crew changes at
						midnight where you are.
					</p>

					<h2>Someone&rsquo;s name is offensive</h2>
					<p>
						In Chain Crew, tap their row on a leaderboard, then <strong>Report this name</strong>.
						It disappears from your device and we take a look.
					</p>

					<h2>Delete my Chain Crew profile</h2>
					<p>
						Open the settings gear on the daily screen and choose <strong>Delete my profile</strong>.
					</p>

					<h2>Privacy</h2>
					<p>
						<a href="/legal/games-privacy">Chain Crew, Markword and Wordcrossing</a> and{' '}
						<a href="/legal/tapclick-privacy">TapClick</a>.
					</p>
				</div>
			</article>
		</div>
	);
}
