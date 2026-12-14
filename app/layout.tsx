import type { Metadata } from 'next';
import { Instrument_Serif, Inter, Inter_Tight, JetBrains_Mono } from 'next/font/google';
import './globals.css';

const jetbrains = JetBrains_Mono({
	subsets: ['latin'],
	variable: '--font-jetbrains',
	display: 'swap',
	weight: ['400', '500', '700', '800']
});

// The site's editorial look: a serif for headlines, a clean sans for reading, and
// the mono for small labels (and the admin).
const serif = Instrument_Serif({
	subsets: ['latin'],
	variable: '--font-serif',
	display: 'swap',
	weight: '400',
	style: ['normal', 'italic']
});

const sans = Inter({
	subsets: ['latin'],
	variable: '--font-sans',
	display: 'swap'
});

const display = Inter_Tight({
	subsets: ['latin'],
	variable: '--font-display',
	display: 'swap',
	weight: ['500', '600']
});

export const metadata: Metadata = {
	title: 'Blah Monster — Art & Software Studio, Long Island NY',
	description:
		'Blah Monster is a one-person art and software studio on Long Island, NY: word games, Mac and iOS apps, web apps and illustration.',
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
		<html lang="en" suppressHydrationWarning className={`${jetbrains.variable} ${serif.variable} ${sans.variable} ${display.variable}`}>
			<body>{children}</body>
		</html>
	);
}
