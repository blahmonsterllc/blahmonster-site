import type { Metadata } from 'next';
import { Dela_Gothic_One, JetBrains_Mono, Mona_Sans } from 'next/font/google';
import './globals.css';

const jetbrains = JetBrains_Mono({
	subsets: ['latin'],
	variable: '--font-jetbrains',
	display: 'swap',
	weight: ['400', '500', '700', '800']
});

// The site: a fat, inky display face cut like the mascot, and a plain sans for
// everything else. The mono is for the admin and code in posts.
const display = Dela_Gothic_One({
	subsets: ['latin'],
	variable: '--font-display',
	display: 'swap',
	weight: '400'
});

const sans = Mona_Sans({
	subsets: ['latin'],
	variable: '--font-sans',
	display: 'swap'
});

export const metadata: Metadata = {
	title: 'Blah Monster — Art & Software Studio, Long Island NY',
	description:
		'Blah Monster is a one-person art and software studio on Long Island, NY: word games, Mac and iOS apps, web apps, illustration and CAD.',
	icons: {
		icon: [
			{ url: '/favicon.ico', sizes: 'any' },
			{ url: '/favicon-32x32.png', type: 'image/png', sizes: '32x32' },
			{ url: '/favicon-16x16.png', type: 'image/png', sizes: '16x16' },
			{ url: '/favicon-48x48.png', type: 'image/png', sizes: '48x48' }
		],
		apple: [{ url: '/favicon-180x180.png', type: 'image/png', sizes: '180x180' }]
	},
	openGraph: {
		title: 'Blah Monster',
		description: 'Art & Software Studio. Long Island, NY. Est. 2023.',
		type: 'website'
	}
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
	return (
		<html lang="en" suppressHydrationWarning className={`${jetbrains.variable} ${sans.variable} ${display.variable}`}>
			<body>{children}</body>
		</html>
	);
}
